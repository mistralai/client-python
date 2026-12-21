"""Run a *custom* LiveKit worker authenticated with only a Mistral API key."""

from __future__ import annotations

import asyncio
import importlib
import logging
import os
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
from typing import Any, Callable
from urllib.parse import urljoin, urlparse

import httpx2 as httpx

logger = logging.getLogger(__name__)

# livekit-agents versions this override has been verified against. Other versions
# still run — the smoke test is the real guard — but log a warning so an
# unverified bump is visible.
_VERIFIED_LIVEKIT_AGENTS_VERSIONS = frozenset({"1.5.17", "1.6.4", "1.8.9", "1.9.0"})

_REGISTRATION_TOKEN_PATH = "/v1/audio/workers/registration-token"

TokenProvider = Callable[[], str]


def _is_loopback_host(host: str | None) -> bool:
    """True for ``localhost`` or any loopback IP (127.0.0.0/8, ::1)."""
    if not host:
        return False
    if host.lower() == "localhost":
        return True
    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False


def _require_secure_url(url: str, *, secure: str, insecure: str, what: str) -> str:
    """Return ``url`` if it is safe to carry a credential, else raise.

    ``base_url`` carries the Mistral API key and the server-returned ``ws_url``
    carries the minted ``agent=True`` registration token, so both must be
    encrypted: a config typo must not send either over cleartext or to an
    unintended scheme/host. The ``insecure`` scheme (``http``/``ws``) is tolerated
    only for a loopback host, for local dev against a gateway on localhost. This
    mirrors the repo's https-unless-loopback idiom (editorial ``resolve_base_url``,
    vibe ``_is_loopback_host``).
    """
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.hostname:
        raise ValueError(f"{what} must be an absolute {secure}:// URL, got: {url!r}")
    if parsed.scheme == secure:
        return url
    if parsed.scheme == insecure and _is_loopback_host(parsed.hostname):
        return url
    raise ValueError(
        f"refusing insecure {what} (use {secure}://): {url} — "
        f"{insecure}:// is only allowed for localhost."
    )


@dataclass(frozen=True)
class WorkerToken:
    ws_url: str
    agent_name: str
    token: str
    expires_at: datetime | None = None


class WorkerTokenClient:
    """Fetches worker registration tokens from the control plane.

    Auth is the Mistral API key only — the LiveKit secret never reaches the
    client. ``ws_url`` and ``agent_name`` are stable for a client, so callers
    typically fetch once for setup and then call :meth:`fetch_token` per connect.
    """

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        worker_name: str | None = None,
        timeout: float = 10.0,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required (set MISTRAL_API_KEY)")
        if not base_url:
            raise ValueError("base_url is required (the audio control-plane URL)")
        self._api_key = api_key
        self._base_url = _require_secure_url(
            base_url.rstrip("/"), secure="https", insecure="http", what="base_url"
        )
        self._worker_name = worker_name
        self._timeout = timeout

    def fetch(self) -> WorkerToken:
        """Fetch a fresh registration token plus ws_url / agent_name."""
        body: dict[str, Any] = {}
        if self._worker_name is not None:
            body["worker_name"] = self._worker_name
        resp = httpx.post(
            f"{self._base_url}{_REGISTRATION_TOKEN_PATH}",
            json=body,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=self._timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        expires_at = None
        if data.get("expires_at"):
            expires_at = datetime.fromisoformat(
                data["expires_at"].replace("Z", "+00:00")
            )
        ws_url = _require_secure_url(
            data["ws_url"], secure="wss", insecure="ws", what="ws_url"
        )
        return WorkerToken(
            ws_url=ws_url,
            agent_name=data["agent_name"],
            token=data["token"],
            expires_at=expires_at,
        )

    def fetch_token(self) -> str:
        """Fetch just the registration token (used as the per-connect provider)."""
        return self.fetch().token


def _agent_registration_url_key(ws_url: str) -> tuple[str, str, str] | None:
    """Normalized ``(scheme, netloc, path)`` for LiveKit's worker ``/agent`` URL."""
    parsed = urlparse(ws_url)
    if not parsed.scheme or not parsed.netloc:
        return None
    scheme = parsed.scheme.lower()
    if scheme.startswith("http"):
        scheme = scheme.replace("http", "ws", 1)
    # Mirror livekit-agents' urljoin normalization so dot/double-slash paths match.
    base = f"{scheme}://{parsed.netloc}{parsed.path}".rstrip("/") + "/"
    agent_parsed = urlparse(urljoin(base, "agent"))
    return (agent_parsed.scheme.lower(), agent_parsed.netloc.lower(), agent_parsed.path)


def _is_agent_registration_url(
    url: Any, expected_key: tuple[str, str, str]
) -> bool:
    candidate = urlparse(str(url))
    return (
        candidate.scheme.lower(),
        candidate.netloc.lower(),
        candidate.path,
    ) == expected_key


def _build_managed_server(
    *,
    ws_url: str,
    token_provider: TokenProvider,
    api_key: str = "managed",
    # >= 32 bytes so PyJWT does not emit InsecureKeyLengthWarning when
    # livekit-agents locally signs the placeholder JWT we replace on ws_connect.
    api_secret: str = "managed-placeholder-secret-unused",
    **server_kwargs: Any,
) -> Any:
    """Construct an AgentServer subclass whose registration token comes from
    ``token_provider``. ``api_key``/``api_secret`` are non-secret placeholders
    only to satisfy construction — they are never used to mint a real token."""
    AgentServer = importlib.import_module("livekit.agents").AgentServer
    CIMultiDict = importlib.import_module("multidict").CIMultiDict
    expected_agent_url = _agent_registration_url_key(ws_url)
    if expected_agent_url is None:
        raise ValueError(f"ws_url must be an absolute URL, got: {ws_url!r}")
    pinned_agent_url: tuple[str, str, str] = expected_agent_url

    class _ManagedAgentServer(AgentServer):  # type: ignore[misc, valid-type]
        async def _connection_task(self) -> None:
            # Pin registration to the validated control-plane ws_url so CLI
            # overrides (LIVEKIT_URL / --url) cannot redirect the token or fall
            # through with the placeholder JWT.
            if _agent_registration_url_key(self._ws_url) != pinned_agent_url:
                raise ValueError(
                    f"ws_url was overridden to {self._ws_url!r}, expected {ws_url!r}"
                )

            http_session = self._http_session
            assert http_session is not None

            session_dict = getattr(http_session, "__dict__", None)
            is_instance_attr = session_dict is None or "ws_connect" in session_dict
            original_ws_connect = http_session.ws_connect

            async def _connect_agent(url: Any, *args: Any, **kwargs: Any) -> Any:
                # Fetch in a worker thread on every (re)connect inside
                # super()._connection_task()'s retry loop so reconnects never
                # reuse an expired JWT and transient token errors back off.
                token = await asyncio.to_thread(token_provider)
                headers = CIMultiDict(kwargs.get("headers") or ())
                headers["Authorization"] = f"Bearer {token}"
                updated_kwargs = {**kwargs, "headers": headers}
                return await original_ws_connect(url, *args, **updated_kwargs)

            def _ws_connect(url: Any, *args: Any, **kwargs: Any) -> Any:
                # Keep non-/agent calls synchronous so callers using
                # `async with session.ws_connect(...)` keep working untouched.
                if not _is_agent_registration_url(url, pinned_agent_url):
                    return original_ws_connect(url, *args, **kwargs)
                return _connect_agent(url, *args, **kwargs)

            http_session.ws_connect = _ws_connect
            try:
                await super()._connection_task()
            finally:
                if is_instance_attr:
                    http_session.ws_connect = original_ws_connect
                else:
                    delattr(http_session, "ws_connect")

    return _ManagedAgentServer(
        ws_url=ws_url,
        api_key=api_key,
        api_secret=api_secret,
        **server_kwargs,
    )


def _warn_on_unverified_version() -> None:
    try:
        lk_version = importlib.import_module("livekit.agents").__version__
    except Exception:  # pragma: no cover - defensive
        return
    if lk_version not in _VERIFIED_LIVEKIT_AGENTS_VERSIONS:
        logger.warning(
            "Unverified livekit-agents version %s (verified: %s); the "
            "registration-token override is version-sensitive — run the worker "
            "smoke test after upgrading.",
            lk_version,
            sorted(_VERIFIED_LIVEKIT_AGENTS_VERSIONS),
        )


def run_worker(
    entrypoint: Callable[..., Any],
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    worker_name: str | None = None,
    setup_fnc: Callable[..., Any] | None = None,
    **server_kwargs: Any,
) -> None:
    """Run a custom LiveKit worker authenticated with only a Mistral API key.

    ``entrypoint`` is a standard ``livekit.agents`` job entrypoint owned by the
    engineer. ``api_key`` defaults to ``MISTRAL_API_KEY``; ``base_url`` to
    ``MISTRAL_AUDIO_BASE_URL`` and then to ``https://api.mistral.ai``. ``base_url``
    must be ``https`` (``http`` only for localhost) since it carries the API key.
    ``worker_name`` registers a named worker that sessions select with the same
    ``worker_name``; without it the worker is the workspace's default custom worker.
    """
    cli = importlib.import_module("livekit.agents").cli

    _warn_on_unverified_version()

    resolved_api_key = api_key or os.environ.get("MISTRAL_API_KEY")
    if not resolved_api_key:
        raise ValueError("api_key or MISTRAL_API_KEY is required")
    base_url = (
        base_url
        or os.environ.get("MISTRAL_AUDIO_BASE_URL", "")
        or "https://api.mistral.ai"
    )
    client = WorkerTokenClient(
        api_key=resolved_api_key, base_url=base_url, worker_name=worker_name
    )

    # Initial fetch resolves ws_url + agent_name (stable); token is re-fetched
    # per connect via the provider so a short TTL never blocks reconnection.
    initial = client.fetch()
    logger.info(
        "Starting custom worker: ws_url=%s agent_name=%s",
        initial.ws_url,
        initial.agent_name,
    )

    server = _build_managed_server(
        ws_url=initial.ws_url,
        token_provider=client.fetch_token,
        **server_kwargs,
    )
    if setup_fnc is not None:
        server.setup_fnc = setup_fnc
    server.rtc_session(agent_name=initial.agent_name)(entrypoint)

    cli.run_app(server)
