import asyncio
import importlib
import threading
from importlib.util import find_spec
from typing import Any
from unittest import SkipTest
from unittest.mock import AsyncMock, MagicMock, patch

import httpx2 as httpx
import pytest

# The worker wrapper needs an explicit livekit-agents install. Skip cleanly
# when it isn't installed (client-only environments).
if find_spec("livekit.agents") is None:
    raise SkipTest("Custom worker tests require livekit-agents")

from multidict import CIMultiDict  # noqa: E402
from yarl import URL  # noqa: E402

from mistralai.extra.voice_agents.worker import (  # noqa: E402
    WorkerTokenClient,
    _agent_registration_url_key,
    _build_managed_server,
    _is_agent_registration_url,
)

BASE_URL = "https://audio.example.com"
API_KEY = "sk-mistral-test"


def _fake_response(payload: dict) -> MagicMock:
    resp = MagicMock()
    resp.raise_for_status = MagicMock()
    resp.json = MagicMock(return_value=payload)
    return resp


class TestWorkerTokenClient:
    def test_fetch_parses_response_and_sends_auth(self):
        payload = {
            "ws_url": "wss://livekit.example.com",
            "agent_name": "ws-123",
            "token": "reg-token-abc",
            "expires_at": "2026-07-07T10:10:00+00:00",
        }
        mock_post = MagicMock(return_value=_fake_response(payload))

        with patch.object(httpx, "post", mock_post):
            client = WorkerTokenClient(api_key=API_KEY, base_url=BASE_URL)
            token = client.fetch()

        assert token.ws_url == "wss://livekit.example.com"
        assert token.agent_name == "ws-123"
        assert token.token == "reg-token-abc"
        assert token.expires_at is not None

        call = mock_post.call_args
        assert call.args[0] == f"{BASE_URL}/v1/audio/workers/registration-token"
        assert call.kwargs["headers"] == {"Authorization": f"Bearer {API_KEY}"}
        assert call.kwargs["json"] == {}

    @pytest.mark.parametrize("worker_name", ["bot", ""])
    def test_fetch_includes_worker_name(self, worker_name):
        payload = {"ws_url": "wss://x", "agent_name": "ws-123_bot", "token": "t"}
        mock_post = MagicMock(return_value=_fake_response(payload))
        with patch.object(httpx, "post", mock_post):
            client = WorkerTokenClient(
                api_key=API_KEY, base_url=BASE_URL, worker_name=worker_name
            )
            client.fetch_token()
        assert mock_post.call_args.kwargs["json"] == {"worker_name": worker_name}

    def test_requires_api_key_and_base_url(self):
        with pytest.raises(ValueError):
            WorkerTokenClient(api_key="", base_url=BASE_URL)
        with pytest.raises(ValueError):
            WorkerTokenClient(api_key=API_KEY, base_url="")


class TestBaseUrlValidation:
    """base_url carries the API key, so it must be https (http only for loopback)."""

    def test_rejects_plaintext_http_for_remote_host(self):
        with pytest.raises(ValueError, match="refusing insecure base_url"):
            WorkerTokenClient(api_key=API_KEY, base_url="http://audio.example.com")

    def test_rejects_non_http_scheme(self):
        # wss is the SFU scheme, not a valid POST target for the token endpoint.
        with pytest.raises(ValueError):
            WorkerTokenClient(api_key=API_KEY, base_url="wss://audio.example.com")

    def test_allows_http_loopback_for_local_dev(self):
        # Constructs without raising against a localhost gateway.
        WorkerTokenClient(api_key=API_KEY, base_url="http://localhost:8886")
        WorkerTokenClient(api_key=API_KEY, base_url="http://127.0.0.1:8886")


class TestWsUrlValidation:
    """The returned ws_url carries the minted registration token, so it must be
    wss (ws only for loopback)."""

    def _post_returning_ws_url(self, ws_url: str) -> MagicMock:
        payload = {"ws_url": ws_url, "agent_name": "ws-123", "token": "t"}
        return MagicMock(return_value=_fake_response(payload))

    def test_rejects_plaintext_ws_url_from_server(self):
        mock_post = self._post_returning_ws_url("ws://livekit.example.com")
        with patch.object(httpx, "post", mock_post):
            client = WorkerTokenClient(api_key=API_KEY, base_url=BASE_URL)
            with pytest.raises(ValueError, match="refusing insecure ws_url"):
                client.fetch()

    def test_allows_ws_loopback_ws_url(self):
        mock_post = self._post_returning_ws_url("ws://localhost:7880")
        with patch.object(httpx, "post", mock_post):
            client = WorkerTokenClient(api_key=API_KEY, base_url=BASE_URL)
            token = client.fetch()
        assert token.ws_url == "ws://localhost:7880"


class TestAgentRegistrationUrl:
    @pytest.mark.parametrize(
        ("url", "ws_url", "is_expected"),
        [
            ("wss://livekit.example.com/sfu/agent", "wss://livekit.example.com/sfu/", True),
            ("wss://livekit.example.com/sfu/edge/agent", "wss://livekit.example.com/sfu/./edge", True),
            ("wss://livekit.example.com/a/b/agent", "wss://livekit.example.com/a//b", True),
            ("wss://livekit.example.com/agent", "https://livekit.example.com", True),
            (
                URL("wss://livekit.example.com/agent?worker_token=abc"),
                "wss://livekit.example.com",
                True,
            ),
            ("wss://livekit.example.com/rtc", "wss://livekit.example.com", False),
            ("wss://other.example.com/agent", "wss://livekit.example.com", False),
            ("ws://livekit.example.com/agent", "wss://livekit.example.com", False),
        ],
    )
    def test_is_agent_registration_url(
        self, url: Any, ws_url: str, is_expected: bool
    ):
        expected_key = _agent_registration_url_key(ws_url)
        assert expected_key is not None
        assert _is_agent_registration_url(url, expected_key) is is_expected

    def test_rejects_empty_ws_url(self):
        assert _agent_registration_url_key("") is None


class TestBuildManagedServer:
    @pytest.mark.asyncio
    async def test_connection_task_refreshes_token_on_reconnect(self):
        """Every reconnect inside AgentServer._connection_task must fetch a fresh
        token off the event-loop thread and restore ws_connect on exit."""
        loop_thread_id = threading.get_ident()
        token_thread_ids: list[int] = []
        issued_tokens = iter(["tok-1", "tok-2"])

        def provider() -> str:
            token_thread_ids.append(threading.get_ident())
            return next(issued_tokens)

        server = _build_managed_server(
            ws_url="wss://livekit.example.com",
            token_provider=provider,
        )

        captured_auth: list[str] = []

        class _FakeHttpSession:
            async def ws_connect(self, url: Any, **kwargs: Any) -> Any:
                captured_auth.append(kwargs["headers"]["Authorization"])
                fake_ws = MagicMock()
                fake_ws.send_bytes = AsyncMock()
                fake_ws.close = AsyncMock()
                if len(captured_auth) == 1:
                    fake_ws.receive_bytes = AsyncMock(
                        side_effect=ConnectionResetError("sfu dropped")
                    )
                else:
                    server._closed = True
                    fake_ws.receive_bytes = AsyncMock(
                        side_effect=ConnectionResetError("shutdown")
                    )
                return fake_ws

        http_session = _FakeHttpSession()
        server._http_session = http_session
        server._closed = False

        with patch.object(asyncio, "sleep", AsyncMock()):
            await server._connection_task()

        assert captured_auth == ["Bearer tok-1", "Bearer tok-2"]
        assert len(token_thread_ids) == 2
        assert all(tid != loop_thread_id for tid in token_thread_ids)
        assert "ws_connect" not in vars(http_session)

    @pytest.mark.asyncio
    async def test_connection_task_retries_transient_token_provider_failure(self):
        """A transient token_provider failure must retry inside livekit-agents'
        backoff loop instead of crashing _connection_task."""
        attempts = 0

        def provider() -> str:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise httpx.ConnectError("transient network error")
            return "tok-recovered"

        server = _build_managed_server(
            ws_url="wss://livekit.example.com",
            token_provider=provider,
        )

        captured_auth: list[str] = []

        class _FakeHttpSession:
            async def ws_connect(self, url: Any, **kwargs: Any) -> Any:
                captured_auth.append(kwargs["headers"]["Authorization"])
                server._closed = True
                raise ConnectionResetError("done")

        http_session = _FakeHttpSession()
        server._http_session = http_session
        server._closed = False

        with patch.object(asyncio, "sleep", AsyncMock()):
            await server._connection_task()

        assert attempts == 2
        assert captured_auth == ["Bearer tok-recovered"]
        assert "ws_connect" not in vars(http_session)

    @pytest.mark.asyncio
    async def test_connection_task_rejects_ws_url_override(self):
        """CLI overrides (LIVEKIT_URL / --url) must not redirect the token or
        silently fall through with the placeholder JWT."""
        provider = MagicMock(return_value="SHOULD_NOT_BE_USED")
        server = _build_managed_server(
            ws_url="wss://livekit.example.com",
            token_provider=provider,
        )
        server._ws_url = "wss://other.example.com"
        server._http_session = MagicMock()

        with pytest.raises(ValueError, match="ws_url was overridden"):
            await server._connection_task()

        provider.assert_not_called()

    @pytest.mark.asyncio
    async def test_ws_connect_wrapper_replaces_auth_and_ignores_non_agent_urls(self):
        """/agent replaces Authorization case-insensitively without mutating caller
        headers; non-/agent calls bypass token_provider and keep sync async-with."""
        AgentServer = importlib.import_module("livekit.agents").AgentServer
        provider = MagicMock(return_value="fresh-tok")

        server = _build_managed_server(
            ws_url="wss://livekit.example.com",
            token_provider=provider,
        )

        seen_calls: list[tuple[Any, Any]] = []
        fake_cm = MagicMock()
        fake_cm.__aenter__ = AsyncMock(return_value="ok")
        fake_cm.__aexit__ = AsyncMock(return_value=None)

        class _FakeHttpSession:
            def ws_connect(self, url: Any, **kwargs: Any) -> Any:
                seen_calls.append((url, kwargs.get("headers")))
                if str(url).endswith("/rtc"):
                    return fake_cm
                return AsyncMock(return_value="agent-ws")()

        http_session = _FakeHttpSession()
        server._http_session = http_session

        original_agent_headers = CIMultiDict(
            [("authorization", "Bearer old"), ("X-Multi", "a"), ("X-Multi", "b")]
        )

        async def _fake_super_connection_task(self: Any) -> None:
            async with self._http_session.ws_connect(
                "wss://livekit.example.com/rtc",
                headers={"Authorization": "Bearer caller-token"},
            ) as result:
                assert result == "ok"

            ws = await self._http_session.ws_connect(
                "wss://livekit.example.com/agent",
                headers=original_agent_headers,
            )
            assert ws == "agent-ws"

        with patch.object(AgentServer, "_connection_task", _fake_super_connection_task):
            await server._connection_task()

        provider.assert_called_once()
        assert seen_calls[0] == (
            "wss://livekit.example.com/rtc",
            {"Authorization": "Bearer caller-token"},
        )
        assert seen_calls[1][0] == "wss://livekit.example.com/agent"
        assert seen_calls[1][1].getall("Authorization") == ["Bearer fresh-tok"]
        assert seen_calls[1][1].getall("X-Multi") == ["a", "b"]
        assert original_agent_headers.getall("Authorization") == ["Bearer old"]
        assert "ws_connect" not in vars(http_session)
