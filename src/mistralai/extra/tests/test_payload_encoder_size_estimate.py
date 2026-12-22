"""Behavioral parity tests for PayloadEncoder.estimate_encoded_payload_size."""

from __future__ import annotations

import base64
import builtins
import hashlib
import importlib
import json
import os
import sys
from collections.abc import Mapping, Sequence

import pytest
from pydantic import SecretStr

from mistralai.extra.tests.fixtures.workflow_encoding import InMemoryBlobStorage
from mistralai.extra.workflows.encoding.config import (
    BlobStorageConfig,
    PayloadCompressionConfig,
    PayloadEncryptionConfig,
    PayloadEncryptionMode,
    PayloadOffloadingConfig,
    StorageProvider,
    WorkflowEncodingConfig,
)
from mistralai.extra.workflows.encoding.models import (
    EncodedPayloadOptions,
    EncryptedStrField,
    WorkflowContext,
)
from mistralai.extra.workflows.encoding.payload_encoder import PayloadEncoder

_KEY = SecretStr("a" * 64)
_STORAGE = BlobStorageConfig(
    storage_provider=StorageProvider.S3, bucket_name="test-bucket"
)
_CONTEXT = WorkflowContext(namespace="default", execution_id="exec-123")
_PARTIAL = PayloadEncryptionMode.PARTIAL
_FULL = PayloadEncryptionMode.FULL


def _incompressible_b64(raw_bytes: int, seed: bytes = b"seed") -> str:
    return base64.b64encode(hashlib.shake_128(seed).digest(raw_bytes)).decode()


def _encoder(
    *,
    mode: PayloadEncryptionMode | None = None,
    compression_min: int | None = None,
    offload_min: int | None = None,
) -> PayloadEncoder:
    return PayloadEncoder(
        WorkflowEncodingConfig(
            payload_encryption=PayloadEncryptionConfig(mode=mode, main_key=_KEY)
            if mode
            else None,
            payload_compression=PayloadCompressionConfig(min_size_bytes=compression_min)
            if compression_min is not None
            else None,
            payload_offloading=PayloadOffloadingConfig(
                storage_config=_STORAGE, min_size_bytes=offload_min
            )
            if offload_min is not None
            else None,
        )
    )


_NESTED_PARTIAL = json.dumps(
    {
        "outer": EncryptedStrField(data="secret-a").model_dump(),
        "items": [
            {"inner": EncryptedStrField(data="secret-b 🚀").model_dump()},
            EncryptedStrField(data="secret-c").model_dump(),
        ],
        "plain": "visible 🎉",
    },
    ensure_ascii=False,
).encode()

_EXACT_CASES = [
    ("none_plain", None, None, None, b'{"msg":"hello"}', None),
    ("none_zstd", None, 1024, None, json.dumps({"t": "repeat " * 4000}).encode(), None),
    (
        "none_zstd_below_cutoff",
        None,
        65536,
        None,
        json.dumps({"t": "repeat " * 100}).encode(),
        None,
    ),
    (
        "none_zstd_incompressible",
        None,
        1024,
        None,
        hashlib.shake_128(b"raw").digest(8192),
        None,
    ),
    ("full_plain", _FULL, None, None, json.dumps({"msg": "secret 🎉"}).encode(), None),
    (
        "full_zstd",
        _FULL,
        1024,
        None,
        json.dumps({"t": "secret " * 4000}).encode(),
        None,
    ),
    (
        "partial_plain_emoji",
        _PARTIAL,
        None,
        None,
        json.dumps({"t": "🎉🚀" * 1000}, ensure_ascii=False).encode(),
        None,
    ),
    (
        "partial_false_marker",
        _PARTIAL,
        None,
        None,
        b'{"note":"mentions __encrypted_str__ only"}',
        None,
    ),
    (
        "partial_invalid_json",
        _PARTIAL,
        None,
        None,
        b"{not-json __encrypted_str__",
        None,
    ),
    (
        "partial_top_level_emoji",
        _PARTIAL,
        None,
        None,
        EncryptedStrField(data="payload 🎉 " * 200).model_dump_json().encode(),
        None,
    ),
    ("partial_nested_encrypted_fields", _PARTIAL, None, None, _NESTED_PARTIAL, None),
    ("offload_plain_with_context", None, None, 1024, b"x" * 4096, _CONTEXT),
    ("offload_plain_missing_context", None, None, 1024, b"x" * 4096, None),
    ("offload_plain_below_threshold", None, None, 8192, b"x" * 4096, _CONTEXT),
    (
        "offload_full_with_zstd",
        _FULL,
        1024,
        2048,
        hashlib.shake_128(b"full").digest(8192),
        _CONTEXT,
    ),
    (
        "offload_full_zstd_inline",
        _FULL,
        1024,
        4096,
        json.dumps({"t": "repeat " * 4000}).encode(),
        _CONTEXT,
    ),
]


@pytest.mark.asyncio
async def test_compressible_full_zstd_offload_matches_four_option_sequence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = InMemoryBlobStorage()
    monkeypatch.setattr(
        "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
        lambda _: storage,
    )
    payload = json.dumps(
        {
            "pad": "repeat " * 500,
            "ids": [hashlib.sha256(f"{i}".encode()).hexdigest() for i in range(40)],
        }
    ).encode()
    encoder = _encoder(mode=_FULL, compression_min=1024, offload_min=1024)

    estimated_size, estimated_options = encoder.estimate_encoded_payload_size(
        payload, _CONTEXT
    )
    assert storage.blobs == {}
    encoded_bytes, encoded_options = await encoder.encode_payload_content(
        payload, _CONTEXT
    )
    assert (
        estimated_options
        == encoded_options
        == [
            EncodedPayloadOptions.COMPRESSED,
            EncodedPayloadOptions.ENCRYPTED,
            EncodedPayloadOptions.OFFLOADED,
            EncodedPayloadOptions.ENCRYPTED,
        ]
    )
    assert estimated_size == len(encoded_bytes)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("mode", "compression_min", "offload_min", "payload", "context"),
    [case[1:] for case in _EXACT_CASES],
    ids=[case[0] for case in _EXACT_CASES],
)
async def test_matches_encode_payload_content_exactly_across_modes(
    monkeypatch: pytest.MonkeyPatch,
    mode: PayloadEncryptionMode | None,
    compression_min: int | None,
    offload_min: int | None,
    payload: bytes,
    context: WorkflowContext | None,
) -> None:
    storage = InMemoryBlobStorage()
    monkeypatch.setattr(
        "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
        lambda _: storage,
    )
    encoder = _encoder(
        mode=mode, compression_min=compression_min, offload_min=offload_min
    )

    estimated_size, estimated_options = encoder.estimate_encoded_payload_size(
        payload, context
    )
    assert storage.blobs == {}

    encoded_bytes, encoded_options = await encoder.encode_payload_content(
        payload, context
    )
    assert estimated_options == encoded_options
    assert estimated_size == len(encoded_bytes)


def _hundred_fields_with_decoys() -> bytes:
    secret = _incompressible_b64(1024, seed=b"same")
    cipher_len = len(secret.encode()) + 28
    decoys = [
        base64.b64encode(
            hashlib.shake_128(i.to_bytes(8, "big")).digest(cipher_len)
        ).decode()
        for i in range(100)
    ]
    return json.dumps(
        {
            "encrypted": [
                EncryptedStrField(data=secret).model_dump() for _ in range(100)
            ],
            "decoys": decoys,
            "plain": "compressible " * 5000,
        }
    ).encode()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("payload", "trials"),
    [
        (_hundred_fields_with_decoys(), 5),
        (
            EncryptedStrField(data=_incompressible_b64(1_450_000, seed=b"2mib"))
            .model_dump_json()
            .encode(),
            8,
        ),
    ],
    ids=["100_fields_with_placeholder_decoys", "single_sealed_string_near_2mib"],
)
async def test_partial_zstd_estimate_is_tight_upper_bound(
    payload: bytes, trials: int
) -> None:
    encoder = _encoder(mode=_PARTIAL, compression_min=1024)
    estimated_size, estimated_options = encoder.estimate_encoded_payload_size(payload)
    assert estimated_options == [
        EncodedPayloadOptions.PARTIALLY_ENCRYPTED,
        EncodedPayloadOptions.COMPRESSED,
    ]
    for _ in range(trials):
        encoded_bytes, encoded_options = await encoder.encode_payload_content(payload)
        assert encoded_options == estimated_options
        assert len(encoded_bytes) <= estimated_size
        assert estimated_size - len(encoded_bytes) < 8192


@pytest.mark.asyncio
async def test_respects_exact_compression_cutoff_for_partial_encryption() -> None:
    payload = (
        EncryptedStrField(data=_incompressible_b64(3000)).model_dump_json().encode()
    )
    partial_bytes, _ = await _encoder(mode=_PARTIAL).encode_payload_content(payload)
    exact_len = len(partial_bytes)

    at_cutoff = _encoder(mode=_PARTIAL, compression_min=exact_len)
    above_cutoff = _encoder(mode=_PARTIAL, compression_min=exact_len + 1)

    _, est_at = at_cutoff.estimate_encoded_payload_size(payload)
    _, real_at = await at_cutoff.encode_payload_content(payload)
    assert est_at == real_at

    est_above_size, est_above = above_cutoff.estimate_encoded_payload_size(payload)
    real_above_bytes, real_above = await above_cutoff.encode_payload_content(payload)
    assert est_above == real_above == [EncodedPayloadOptions.PARTIALLY_ENCRYPTED]
    assert est_above_size == len(real_above_bytes)


@pytest.mark.asyncio
async def test_partial_zstd_offloading_zones_match_contract_against_real_encode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = InMemoryBlobStorage()
    monkeypatch.setattr(
        "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
        lambda _: storage,
    )
    payload = (
        EncryptedStrField(data=_incompressible_b64(120_000)).model_dump_json().encode()
    )
    real_inline_bytes, _ = await _encoder(
        mode=_PARTIAL, compression_min=1024
    ).encode_payload_content(payload)
    real_inline = len(real_inline_bytes)

    # Zone 1: below cutoff -> both inline; Zone 2: margin band -> estimate stays inline; Zone 3: clear -> both offload.
    below = _encoder(
        mode=_PARTIAL, compression_min=1024, offload_min=real_inline + 8192
    )
    below_size, below_opts = below.estimate_encoded_payload_size(payload, _CONTEXT)
    real_below, real_below_opts = await below.encode_payload_content(payload, _CONTEXT)
    assert (
        EncodedPayloadOptions.OFFLOADED not in below_opts
        and below_opts == real_below_opts
    )
    assert len(real_below) <= below_size

    band = _encoder(mode=_PARTIAL, compression_min=1024, offload_min=real_inline - 100)
    band_size, band_opts = band.estimate_encoded_payload_size(payload, _CONTEXT)
    real_band, _ = await band.encode_payload_content(payload, _CONTEXT)
    assert EncodedPayloadOptions.OFFLOADED not in band_opts
    assert band_size >= real_inline and len(real_band) <= band_size

    # Uncertain band with an unusually long execution_id still upper-bounds the offloaded ref.
    long_ctx = WorkflowContext(
        namespace="default", execution_id="e" * (real_inline + 8192)
    )
    long_size, long_opts = band.estimate_encoded_payload_size(payload, long_ctx)
    real_long, real_long_opts = await band.encode_payload_content(payload, long_ctx)
    assert EncodedPayloadOptions.OFFLOADED not in long_opts
    assert EncodedPayloadOptions.OFFLOADED in real_long_opts
    assert len(real_long) <= long_size

    clear = _encoder(
        mode=_PARTIAL, compression_min=1024, offload_min=real_inline - 8192
    )
    clear_size, clear_opts = clear.estimate_encoded_payload_size(payload, _CONTEXT)
    real_clear, real_clear_opts = await clear.encode_payload_content(payload, _CONTEXT)
    assert (
        EncodedPayloadOptions.OFFLOADED in clear_opts and clear_opts == real_clear_opts
    )
    assert clear_size == len(real_clear)


@pytest.mark.asyncio
async def test_partial_zstd_offload_margin_scales_for_many_sealed_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = InMemoryBlobStorage()
    monkeypatch.setattr(
        "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
        lambda _: storage,
    )
    payload = json.dumps(
        [EncryptedStrField(data="x" * 80).model_dump() for _ in range(20_000)]
    ).encode()
    real_inline, _ = await _encoder(
        mode=_PARTIAL, compression_min=1024
    ).encode_payload_content(payload)

    # Just above real inline size -> neither estimate nor real offloads.
    near = _encoder(
        mode=_PARTIAL, compression_min=1024, offload_min=len(real_inline) + 1_000
    )
    near_est, near_opts = near.estimate_encoded_payload_size(payload, _CONTEXT)
    near_real, near_real_opts = await near.encode_payload_content(payload, _CONTEXT)
    assert EncodedPayloadOptions.OFFLOADED not in near_real_opts
    assert EncodedPayloadOptions.OFFLOADED not in near_opts
    assert len(near_real) <= near_est

    # >4 KiB below measured size yet inside scaled per-field margin -> stays conservative inline.
    scaled = _encoder(
        mode=_PARTIAL, compression_min=1024, offload_min=len(real_inline) - 20_000
    )
    scaled_est, scaled_opts = scaled.estimate_encoded_payload_size(payload, _CONTEXT)
    scaled_real, _ = await scaled.encode_payload_content(payload, _CONTEXT)
    assert EncodedPayloadOptions.OFFLOADED not in scaled_opts
    assert len(scaled_real) <= scaled_est

    # Beyond scaled margin -> both estimate and real encode offload.
    clear = _encoder(
        mode=_PARTIAL, compression_min=1024, offload_min=len(real_inline) - 100_000
    )
    clear_est, clear_opts = clear.estimate_encoded_payload_size(payload, _CONTEXT)
    clear_real, clear_real_opts = await clear.encode_payload_content(payload, _CONTEXT)
    assert (
        EncodedPayloadOptions.OFFLOADED in clear_opts and clear_opts == clear_real_opts
    )
    assert clear_est == len(clear_real)


def test_is_deterministic_with_zero_io_lazy_imports_or_env_reads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _forbid(*args: object, **kwargs: object) -> object:
        raise AssertionError(f"Forbidden runtime side effect: {args}")

    real_import = builtins.__import__
    loaded_before = set(sys.modules)

    def _forbid_new_import(
        name: str,
        globals: Mapping[str, object] | None = None,
        locals: Mapping[str, object] | None = None,
        fromlist: Sequence[str] = (),
        level: int = 0,
    ) -> object:
        if level != 0 or name not in loaded_before:
            raise AssertionError(f"Forbidden new import: {name!r}")
        mod = real_import(name, globals, locals, fromlist, level)
        new_modules = set(sys.modules) - loaded_before
        if new_modules:
            raise AssertionError(f"Forbidden new imports: {sorted(new_modules)}")
        return mod

    class _ForbiddenEnv(Mapping[str, str]):
        __getitem__ = __iter__ = __len__ = _forbid  # type: ignore[assignment]

    encoder = _encoder(mode=_PARTIAL, compression_min=1024, offload_min=10_000_000)
    encoder.compressor = None
    offload_encoder = _encoder(mode=_FULL, compression_min=1024, offload_min=64)
    offload_encoder.compressor = None
    payload = EncryptedStrField(data="hello " * 2000).model_dump_json().encode()

    with monkeypatch.context() as mp:
        mp.setattr(
            "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
            _forbid,
        )
        mp.setattr(importlib, "import_module", _forbid)
        mp.setattr(os, "environ", _ForbiddenEnv())
        mp.setattr(builtins, "__import__", _forbid_new_import)

        first = encoder.estimate_encoded_payload_size(payload, _CONTEXT)
        second = encoder.estimate_encoded_payload_size(payload, _CONTEXT)
        offload_first = offload_encoder.estimate_encoded_payload_size(payload, _CONTEXT)
        offload_second = offload_encoder.estimate_encoded_payload_size(
            payload, _CONTEXT
        )
    assert first == second
    assert offload_first == offload_second
    assert EncodedPayloadOptions.OFFLOADED in offload_first[1]
    assert encoder.compressor is None
    assert offload_encoder.compressor is None


def test_treats_missing_storage_config_or_disallowed_offloading_as_inline() -> None:
    payload = b"x" * 4096
    encoder = _encoder(offload_min=1024)
    assert encoder.estimate_encoded_payload_size(
        payload, _CONTEXT, allow_offloading=False
    ) == (len(payload), [])
    encoder.offloading_config = PayloadOffloadingConfig(
        storage_config=None, min_size_bytes=1024
    )
    assert encoder.estimate_encoded_payload_size(payload, _CONTEXT) == (
        len(payload),
        [],
    )


@pytest.mark.asyncio
async def test_force_offload_and_str_input_match_real_encode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = InMemoryBlobStorage()
    monkeypatch.setattr(
        "mistralai.extra.workflows.encoding.payload_encoder.get_blob_storage",
        lambda _: storage,
    )
    payload = "small string below threshold"
    encoder = _encoder(mode=_FULL, offload_min=10_000_000)

    for ctx in (_CONTEXT, None):
        est_size, est_opts = encoder.estimate_encoded_payload_size(
            payload, ctx, force_offload=True
        )
        real_bytes, real_opts = await encoder.encode_payload_content(
            payload, ctx, force_offload=True
        )
        assert est_opts == real_opts
        assert est_size == len(real_bytes)
        assert (EncodedPayloadOptions.OFFLOADED in est_opts) is (ctx is not None)
