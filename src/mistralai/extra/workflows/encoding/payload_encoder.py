from __future__ import annotations

import base64
import functools
import hashlib
import hmac
import json
import logging
import os
import re
from types import ModuleType
import urllib.parse
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union, cast

from pydantic import BaseModel, ValidationError

if TYPE_CHECKING:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    _HAS_CRYPTO = True
except ImportError:
    _HAS_CRYPTO = False
from pydantic_core import from_json, to_json

from mistralai.extra.workflows.encoding.config import (
    AlgorithmConfig,
    PayloadEncryptionConfig,
    PayloadEncryptionMode,
    PayloadOffloadingConfig,
    WorkflowEncodingConfig,
)
from mistralai.extra.workflows.encoding.payload_compressor import (
    Compressor,
    build_compressor,
    compressor_from_config,
)
from .storage.blob_storage import get_blob_storage, BlobNotFoundError
from mistralai.extra.workflows.encoding.models import (
    EncodedPayloadOptions,
    EncryptableFieldTypes,
    NetworkEncodedInput,
    NetworkEncodedResult,
    WorkflowContext,
)
from mistralai.client.models.jsonpatchpayloadresponse import JSONPatchPayloadResponse
from mistralai.extra.exceptions import (
    WorkflowPayloadCompressionException,
    WorkflowPayloadEncryptionException,
    WorkflowPayloadOffloadingException,
)

logger = logging.getLogger(__name__)

_ENCRYPTED_FIELD_MARKERS = tuple(
    field_type.value.encode() for field_type in EncryptableFieldTypes
)
# JSON can spell a character of a marker as a \u escape. Standard encoders never
# do, so a payload that does is parsed rather than trusted to hold no marker.
_ESCAPED_MARKER_CHARACTER = re.compile(
    b"|".join(
        re.escape(f"\\u{ord(character):04x}".encode())
        for character in sorted(
            set("".join(field_type.value for field_type in EncryptableFieldTypes))
        )
    ),
    re.IGNORECASE,
)


class OffloadedPayloadData(BaseModel):
    key: str


try:
    import msgpack as _msgpack_mod

    _msgpack: ModuleType | None = _msgpack_mod
except ImportError:
    _msgpack = None


def _require_msgpack() -> ModuleType:
    if _msgpack is None:
        raise WorkflowPayloadCompressionException(
            "Payload compression requires installing mistralai[workflow_payload_compression]"
        )
    return _msgpack


class CompressedPayloadData(BaseModel):
    compression: AlgorithmConfig
    payload: bytes

    @classmethod
    def from_payload(
        cls, payload: bytes, compression: AlgorithmConfig
    ) -> "CompressedPayloadData":
        return cls(compression=compression, payload=payload)

    @classmethod
    def from_msgpack(cls, data: bytes) -> "CompressedPayloadData":
        msgpack = _require_msgpack()
        try:
            unpacked = msgpack.unpackb(data, raw=False)
        except Exception as exc:
            raise WorkflowPayloadCompressionException(
                "Invalid compressed payload data"
            ) from exc
        try:
            return cls.model_validate(unpacked)
        except ValidationError as exc:
            raise WorkflowPayloadCompressionException(
                "Invalid compressed payload metadata"
            ) from exc

    def to_msgpack(self) -> bytes:
        msgpack = _require_msgpack()
        return cast(
            bytes,
            msgpack.packb(
                {
                    "compression": self.compression.model_dump(mode="json"),
                    "payload": self.payload,
                },
                use_bin_type=True,
            ),
        )

    def get_payload(self) -> bytes:
        return self.payload


class PayloadEncoder:
    """This class is in charge of payload encoding/decoding operations such as:
    - Field-level or full-payload encryption
    - Compression
    - Blob storage offloading
    """

    BLOB_STORAGE_KEY_PREFIX = "temporal-payload"
    _NONCE_SIZE = 12
    _TAG_SIZE = 16
    _ENCRYPTED_OVERHEAD = _NONCE_SIZE + _TAG_SIZE
    # Conservative margin covering random AES-GCM ciphertext compression variance
    # when PARTIAL encryption substitutes deterministic placeholder bytes before
    # compression: scales with encrypted field count, added to inline upper-bound
    # estimates and subtracted from the offloading cutoff.
    _PARTIAL_COMPRESSED_VARIANCE_MARGIN = 4096
    _PARTIAL_COMPRESSED_PER_FIELD_MARGIN = 4
    # Domain separation for the blob-name key derived from the encryption key.
    # The TS client must use the exact same value.
    _BLOB_KEY_HKDF_INFO = b"mistralai-workflows/blob-key/v1"

    offloading_config: Optional[PayloadOffloadingConfig]
    encryption_config: Optional[PayloadEncryptionConfig]

    encryptor_main: Optional[AESGCM] = None
    encryptor_secondary: Optional[AESGCM] = None
    _blob_key_hmac_key: Optional[bytes] = None

    def __init__(
        self,
        encoding_config: WorkflowEncodingConfig,
    ) -> None:
        self.offloading_config = encoding_config.payload_offloading
        if (
            self.offloading_config is not None
            and not self.offloading_config.storage_config
        ):
            raise WorkflowPayloadOffloadingException(
                "Blob storage config is not set for workflow payload encoding"
            )

        self.compression_config = encoding_config.payload_compression
        self.compressor = build_compressor(self.compression_config)
        self.encryption_config = encoding_config.payload_encryption
        if self.encryption_config is not None:
            if not _HAS_CRYPTO:
                raise ImportError(
                    "Encryption support requires cryptography. "
                    "Install it with: pip install 'mistralai[workflow_payload_encryption]'"
                )
            main_key = (
                self.encryption_config.main_key.get_secret_value()
                if self.encryption_config.main_key
                else None
            )
            if not main_key:
                raise WorkflowPayloadEncryptionException(
                    "You must configure payload encryption key"
                )
            main_key_bytes = bytes.fromhex(main_key)
            self.encryptor_main = AESGCM(main_key_bytes)
            # Never use the encryption key itself to name blobs: derive a
            # separate key for it.
            self._blob_key_hmac_key = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=self._BLOB_KEY_HKDF_INFO,
            ).derive(main_key_bytes)
            secondary_key_secret = self.encryption_config.secondary_key
            secondary_key = (
                secondary_key_secret.get_secret_value()
                if secondary_key_secret
                else None
            )
            if secondary_key:
                self.encryptor_secondary = AESGCM(bytes.fromhex(secondary_key))

    @staticmethod
    def blob_storage_key_prefix(context: WorkflowContext) -> str:
        quote = functools.partial(urllib.parse.quote, safe="")
        return "/".join(
            [
                PayloadEncoder.BLOB_STORAGE_KEY_PREFIX,
                quote(context.namespace),
                quote(context.execution_id),
            ]
        )

    def _encrypt(self, data: bytes) -> bytes:
        if self.encryptor_main is None:
            raise WorkflowPayloadEncryptionException(
                "You must configure payload encryption"
            )
        nonce = os.urandom(self._NONCE_SIZE)
        return nonce + self.encryptor_main.encrypt(nonce, data, None)

    def _blob_key_hmac(self, data: bytes) -> str:
        if self._blob_key_hmac_key is None:
            raise WorkflowPayloadEncryptionException(
                "You must configure payload encryption"
            )
        return hmac.new(self._blob_key_hmac_key, data, hashlib.sha256).hexdigest()

    def _decrypt(self, data: bytes) -> bytes:
        if self.encryptor_main is None:
            raise WorkflowPayloadEncryptionException(
                "You must configure payload encryption"
            )
        try:
            return self.encryptor_main.decrypt(
                data[: self._NONCE_SIZE], data[self._NONCE_SIZE :], None
            )
        except InvalidTag as main_exc:
            if self.encryptor_secondary:
                logger.warning(
                    "Failed to decrypt payload with main key, trying secondary key"
                )
                try:
                    return self.encryptor_secondary.decrypt(
                        data[: self._NONCE_SIZE], data[self._NONCE_SIZE :], None
                    )
                except InvalidTag:
                    pass
            logger.error("Could not decrypt payload", exc_info=main_exc)
            raise WorkflowPayloadEncryptionException(
                "Failed to decrypt payload"
            ) from main_exc

    async def _handle_offloading(
        self,
        data: bytes,
        context: Optional[WorkflowContext],
        force: bool = False,
        blob_name_source: Optional[bytes] = None,
    ) -> tuple[bytes, bool]:
        """Upload `data` to the blob storage and return the blob reference.

        The blob is named after a digest of `blob_name_source`, or of `data` when
        it is not given. When `data` is encrypted, pass the bytes it was encrypted
        from: its ciphertext changes on every call (random nonce), so naming the
        blob after it would re-upload the same payload each time it is encoded,
        e.g. on every workflow replay.
        """
        if (
            self.offloading_config is None
            or self.offloading_config.storage_config is None
        ):
            raise WorkflowPayloadOffloadingException(
                "You must configure payload offloading storage"
            )

        if not force and len(data) < self.offloading_config.min_size_bytes:
            return data, False

        if not context:
            logger.error(
                "Payload offloading required but no context was provided. Cannot proceed with offloading..."
            )
            return data, False

        if blob_name_source is None:
            # Hash the content to have a unique, idempotent key for this payload
            blob_key = f"sha256:{hashlib.sha256(data).hexdigest()}"
        else:
            # Keyed, so that the blob name does not fingerprint the plaintext
            # for whoever can list the bucket. Encoding the same plaintext again
            # gives the same name, and the existence check below skips the upload.
            blob_key = f"hmac-sha256:{self._blob_key_hmac(blob_name_source)}"
        payload_key = f"{self.blob_storage_key_prefix(context)}/{blob_key}"
        async with get_blob_storage(
            self.offloading_config.storage_config
        ) as blob_storage:
            blob = None
            try:
                blob = await blob_storage.get_blob_properties(payload_key)
            except BlobNotFoundError:
                pass

            if not blob:
                logger.debug("Offloading payload")
                await blob_storage.upload_blob(key=payload_key, content=data)
            else:
                logger.debug("Offloaded payload exists already")

            data = OffloadedPayloadData(key=payload_key).model_dump_json().encode()
            return data, True

    @staticmethod
    def _extract_encrypted_fields(data: Any = None) -> list[dict[str, Any]]:
        encrypted_fields = []
        if isinstance(data, dict):
            if data.get("field_type") == EncryptableFieldTypes.STRING:
                return [data]
            for _, field_data in data.items():
                if isinstance(field_data, (dict, list)):
                    encrypted_fields.extend(
                        PayloadEncoder._extract_encrypted_fields(field_data)
                    )
        elif isinstance(data, list):
            for item in data:
                encrypted_fields.extend(PayloadEncoder._extract_encrypted_fields(item))
        return encrypted_fields

    @staticmethod
    def _may_hold_encrypted_fields(data: bytes) -> bool:
        # json.loads reads some bytes as UTF-16 or UTF-32, where the markers have
        # other bytes.
        return (
            json.detect_encoding(data) not in ("utf-8", "utf-8-sig")
            or any(marker in data for marker in _ENCRYPTED_FIELD_MARKERS)
            or _ESCAPED_MARKER_CHARACTER.search(data) is not None
        )

    async def _partially_encrypt_fields(self, data: bytes) -> tuple[bytes, bool]:
        if not self._may_hold_encrypted_fields(data):
            return data, False
        try:
            obj = json.loads(data)
        except json.decoder.JSONDecodeError:
            return data, False

        encrypted_fields = self._extract_encrypted_fields(obj)
        for encrypted_field in encrypted_fields:
            encrypted_data = self._encrypt(encrypted_field["data"].encode())
            encrypted_field["data"] = base64.b64encode(encrypted_data).decode()

        serialized = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        return serialized.encode("utf-8", "backslashreplace"), len(encrypted_fields) > 0

    async def _partially_decrypt_fields(self, data: bytes) -> tuple[bytes, bool]:
        try:
            obj = json.loads(data)
        except json.decoder.JSONDecodeError:
            return data, False

        encrypted_fields = self._extract_encrypted_fields(obj)
        for encrypted_field in encrypted_fields:
            encrypted_data = base64.b64decode(encrypted_field["data"])
            encrypted_field["data"] = self._decrypt(encrypted_data).decode()

        return json.dumps(obj).encode(), len(encrypted_fields) > 0

    def _simulate_partially_encrypt_fields(self, data: bytes) -> tuple[bytes, int]:
        if not self._may_hold_encrypted_fields(data):
            return data, 0
        try:
            obj = json.loads(data)
        except json.decoder.JSONDecodeError:
            return data, 0

        payload_seed = hashlib.blake2b(data, digest_size=16).digest()
        encrypted_fields = self._extract_encrypted_fields(obj)
        for index, encrypted_field in enumerate(encrypted_fields):
            cipher_len = (
                len(encrypted_field["data"].encode()) + self._ENCRYPTED_OVERHEAD
            )
            placeholder = hashlib.shake_128(
                payload_seed + index.to_bytes(8, "big")
            ).digest(cipher_len)
            encrypted_field["data"] = base64.b64encode(placeholder).decode()

        serialized = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        return serialized.encode("utf-8", "backslashreplace"), len(encrypted_fields)

    def _compress_with(self, data: bytes, compressor: Compressor) -> tuple[bytes, bool]:
        compressed = compressor.compress(data)
        if len(compressed) >= len(data):
            return data, False
        compressed_payload = CompressedPayloadData.from_payload(
            compressed, compressor.algorithm_config
        )
        return compressed_payload.to_msgpack(), True

    def _compress(self, data: bytes) -> tuple[bytes, bool]:
        if (
            self.compression_config is None
            or len(data) < self.compression_config.min_size_bytes
        ):
            return data, False
        assert self.compressor is not None, (
            "This should never be reached: compression is enabled in config "
            "but PayloadEncoder.__init__ did not build a compressor"
        )
        return self._compress_with(data, self.compressor)

    def estimate_encoded_payload_size(
        self,
        data: Union[bytes, str],
        context: Optional[WorkflowContext] = None,
        *,
        allow_offloading: bool = True,
        force_offload: bool = False,
    ) -> tuple[int, list[EncodedPayloadOptions]]:
        """Deterministically estimate the encoded byte size and options without I/O.

        Returns an exact byte count when no encryption is configured, for FULL
        encryption, for PARTIAL payloads below the compression threshold, and
        for offloaded payloads. When PARTIAL encryption seals at least one field
        and compression is attempted, applies an empirical conservative variance
        margin (returning ``max(inline_bound, offloaded_size)`` near the offload
        cutoff) and reports ``EncodedPayloadOptions.OFFLOADED`` only once the
        estimated size clears the cutoff beyond that margin;
        ``EncodedPayloadOptions.COMPRESSED`` is provisional right at the
        compression benefit cutoff. Uses no random nonces, never mutates
        ``self.compressor``, performs no lazy imports or I/O, and is safe inside
        deterministic workflow replay code. Replay stability of compressed sizes
        assumes a pinned ``zstandard``/``libzstd`` version and compression
        config.

        Runs synchronously and performs a full JSON serialization (when PARTIAL
        encryption is active) and compression pass at the configured compression
        level when compression applies. Callers should avoid estimating large
        payloads under high compression levels (e.g. zstd level >= 19) in
        latency-sensitive or deadlock-guarded workflow code.
        """
        if isinstance(data, str):
            data = data.encode()

        encoding_options: list[EncodedPayloadOptions] = []
        full_encryption = (
            self.encryption_config is not None
            and self.encryption_config.mode == PayloadEncryptionMode.FULL
        )

        encrypted_field_count = 0
        if (
            self.encryption_config is not None
            and self.encryption_config.mode == PayloadEncryptionMode.PARTIAL
        ):
            data, encrypted_field_count = self._simulate_partially_encrypt_fields(data)
            if encrypted_field_count > 0:
                encoding_options.append(EncodedPayloadOptions.PARTIALLY_ENCRYPTED)

        pre_compression_size = len(data)
        compression_config = self.compression_config
        compression_attempted = False
        if (
            compression_config is not None
            and pre_compression_size >= compression_config.min_size_bytes
        ):
            compression_attempted = True
            fresh_compressor = compressor_from_config(
                compression_config.algorithm_config
            )
            data, compressed = self._compress_with(data, fresh_compressor)
            if compressed:
                encoding_options.append(EncodedPayloadOptions.COMPRESSED)

        variance_margin = (
            self._PARTIAL_COMPRESSED_VARIANCE_MARGIN
            + self._PARTIAL_COMPRESSED_PER_FIELD_MARGIN * encrypted_field_count
            if encrypted_field_count > 0 and compression_attempted
            else 0
        )
        measured_size = len(data)
        if full_encryption:
            measured_size += self._ENCRYPTED_OVERHEAD
            encoding_options.append(EncodedPayloadOptions.ENCRYPTED)

        inline_bound = measured_size + variance_margin
        if (
            allow_offloading
            and self.offloading_config is not None
            and self.offloading_config.storage_config is not None
            and context is not None
            and (force_offload or inline_bound >= self.offloading_config.min_size_bytes)
        ):
            digest_prefix = "hmac-sha256:" if full_encryption else "sha256:"
            placeholder_key = (
                f"{self.blob_storage_key_prefix(context)}/{digest_prefix}{'0' * 64}"
            )
            offloaded_size = len(
                OffloadedPayloadData(key=placeholder_key).model_dump_json().encode()
            )
            if full_encryption:
                offloaded_size += self._ENCRYPTED_OVERHEAD
            if (
                force_offload
                or measured_size - variance_margin
                >= self.offloading_config.min_size_bytes
            ):
                encoding_options.append(EncodedPayloadOptions.OFFLOADED)
                if full_encryption:
                    encoding_options.append(EncodedPayloadOptions.ENCRYPTED)
                return offloaded_size, encoding_options
            return max(inline_bound, offloaded_size), encoding_options

        return inline_bound, encoding_options

    def _decompress(self, data: bytes) -> bytes:
        compressed_payload = CompressedPayloadData.from_msgpack(data)
        return compressor_from_config(compressed_payload.compression).decompress(
            compressed_payload.get_payload()
        )

    async def encode_payload_content(
        self,
        data: Union[bytes, str],
        context: Optional[WorkflowContext] = None,
        *,
        allow_offloading: bool = True,
        force_offload: bool = False,
    ) -> tuple[bytes, list[EncodedPayloadOptions]]:
        """Handle payload encoding.

        Encoding options are appended in the exact order in which transforms are
        applied; decode_payload_content reverses that list to restore the data.
        """
        if isinstance(data, str):
            data = data.encode()

        encoding_options: list[EncodedPayloadOptions] = []
        full_encryption = (
            self.encryption_config is not None
            and self.encryption_config.mode == PayloadEncryptionMode.FULL
        )

        # Partial encryption needs the original JSON fields. It must run before
        # compression or offloading, which make field-level markers unavailable.
        if (
            self.encryption_config is not None
            and self.encryption_config.mode == PayloadEncryptionMode.PARTIAL
        ):
            data, partially_encrypted = await self._partially_encrypt_fields(data)
            if partially_encrypted:
                encoding_options.append(EncodedPayloadOptions.PARTIALLY_ENCRYPTED)

        # Compress before offloading so the offloading threshold applies to the
        # bytes that would otherwise cross the network, not to the raw JSON size.
        data, compressed = self._compress(data)
        if compressed:
            encoding_options.append(EncodedPayloadOptions.COMPRESSED)

        # Full encryption runs before offloading so the blob storage only ever
        # holds encrypted bytes. The blob is named after an HMAC of what was
        # encrypted, not of the ciphertext: that keeps the name stable across
        # encodings (Temporal encodes again on replay) without fingerprinting
        # the plaintext.
        blob_name_source = data if full_encryption else None
        if full_encryption:
            data = self._encrypt(data)
            encoding_options.append(EncodedPayloadOptions.ENCRYPTED)

        if allow_offloading and self.offloading_config is not None:
            data, offloaded = await self._handle_offloading(
                data,
                context,
                force=force_offload,
                blob_name_source=blob_name_source,
            )
            if offloaded:
                encoding_options.append(EncodedPayloadOptions.OFFLOADED)
                # Encrypt the blob reference as well, so a fully encrypted
                # payload stays opaque to the control plane and to Temporal.
                if full_encryption:
                    data = self._encrypt(data)
                    encoding_options.append(EncodedPayloadOptions.ENCRYPTED)

        return data, encoding_options

    async def encode_event_payload_content(
        self, data: Union[bytes, str]
    ) -> tuple[bytes, list[EncodedPayloadOptions]]:
        """Encode event payload content without offloading."""
        return await self.encode_payload_content(data, allow_offloading=False)

    async def decode_payload_content(
        self,
        data: bytes,
        encoding_options: List[EncodedPayloadOptions],
    ) -> bytes:
        # Decode in the exact reverse order of the encoding_options wire list.
        for option in reversed(encoding_options):
            if option == EncodedPayloadOptions.ENCRYPTED:
                data = self._decrypt(data)
            elif option == EncodedPayloadOptions.PARTIALLY_ENCRYPTED:
                data, _ = await self._partially_decrypt_fields(data)
            elif option == EncodedPayloadOptions.COMPRESSED:
                data = self._decompress(data)
            elif option == EncodedPayloadOptions.OFFLOADED:
                if (
                    self.offloading_config is None
                    or not self.offloading_config.storage_config
                ):
                    raise WorkflowPayloadOffloadingException(
                        "Payload offloading is not enabled but an offloaded payload was received"
                    )
                async with get_blob_storage(
                    self.offloading_config.storage_config
                ) as blob_storage:
                    offloaded_payload_data = OffloadedPayloadData.model_validate_json(
                        data
                    )
                    data = await blob_storage.get_blob(offloaded_payload_data.key)
            else:
                raise WorkflowPayloadOffloadingException(
                    f"Unknown decoding option: {option}"
                )

        return data

    async def decode_event_payload(
        self, payload_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Decrypt an event payload's value if it has encoding_options.

        Args:
            payload_data: Dict with 'type', 'value', and 'encoding_options' fields

        Returns:
            Dict with decrypted 'value' and empty 'encoding_options'
        """
        encoding_options_strs = payload_data.get("encoding_options", [])
        if not encoding_options_strs:
            return payload_data

        encoding_options = [EncodedPayloadOptions(opt) for opt in encoding_options_strs]

        # Handle selective encryption for json_patch payloads
        if EncodedPayloadOptions.PARTIALLY_ENCRYPTED in encoding_options:
            try:
                payload = JSONPatchPayloadResponse.model_validate(payload_data)
                if isinstance(payload.value, list):
                    decrypted_patches = self._decrypt_json_patch_selective(
                        [p.model_dump() for p in payload.value]
                    )
                    return {
                        "type": payload.type,
                        "value": decrypted_patches,
                        "encoding_options": [],
                    }
            except ValidationError:
                pass  # Not a json_patch payload, fall through to full decryption

        # Standard full encryption (base64 string value)
        encrypted_bytes = base64.b64decode(payload_data["value"])
        decrypted_bytes = await self.decode_payload_content(
            encrypted_bytes,
            encoding_options,
        )
        decrypted_value = json.loads(decrypted_bytes)

        return {
            "type": payload_data["type"],
            "value": decrypted_value,
            "encoding_options": [],
        }

    _ENCRYPTED_PATCH_TYPE = "__encrypted__"

    def _decrypt_json_patch_selective(
        self, patches: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Decrypt patches with EncryptedPatchValue wrapper: {type: "__encrypted__", value: "base64..."}."""
        decrypted = []
        for patch in patches:
            patch_value = patch.get("value")

            # EncryptedPatchValue format: {"type": "__encrypted__", "value": "base64-encrypted-data"}
            if (
                isinstance(patch_value, dict)
                and patch_value.get("type") == self._ENCRYPTED_PATCH_TYPE
            ):
                encrypted_b64 = patch_value.get("value", "")
                encrypted_data = base64.b64decode(encrypted_b64)
                decrypted_bytes = self._decrypt(encrypted_data)
                decrypted.append(
                    {
                        **patch,
                        "value": json.loads(decrypted_bytes),
                    }
                )
            else:
                decrypted.append(patch)
        return decrypted

    async def encode_network_input(
        self, data: Optional[Dict[str, Any]], context: WorkflowContext
    ) -> NetworkEncodedInput:
        """This method MUST be called to format every payload send to Mistral Workflows control plane
        to ensure a proper encoding of the payload.
        """
        encoded_data, encoding_options = await self.encode_payload_content(
            to_json(data), context
        )
        network_input = NetworkEncodedInput.from_data(encoded_data, encoding_options)
        return network_input

    async def decode_network_result(self, data: Any) -> Any:
        """This method MUST be called to format every response payload from the Mistral Workflows control plane
        otherwise the payload will not be decoded, hence not usable.
        """
        try:
            network_encoded_payload = NetworkEncodedResult.model_validate(data)
        except ValueError:
            logger.warning("Network result is not a NetworkEncodedResult")
            return data

        byte_results = await self.decode_payload_content(
            network_encoded_payload.get_payload(),
            network_encoded_payload.encoding_options,
        )
        try:
            return from_json(byte_results)
        except ValueError:
            logger.warning("Payload is not a valid json.")
            return byte_results  # Return as-is if JSON conversion fails

    def check_is_payload_encoded(self, data: Any) -> bool:
        """Check if the payload is encoded (offloaded or encrypted)"""
        try:
            NetworkEncodedResult.model_validate(data)
            return True
        except ValueError:
            return False
