"""Requests sent by run_async / run_stream_async with local tools (offline, MockTransport)."""

import datetime
import json

import httpx2 as httpx
import pytest

from mistralai.client import Mistral
from mistralai.extra.run.context import RunContext
from mistralai.extra.run.result import RunResult

AGENT = {
    "object": "agent",
    "id": "ag_1",
    "name": "a",
    "model": "mistral-medium-latest",
    "version": 1,
    "versions": [1],
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-01T00:00:00Z",
    "deployment_chat": False,
    "source": "api",
}
RESPONSE = {
    "object": "conversation.response",
    "conversation_id": "conv_1",
    "usage": {},
    "outputs": [
        {
            "object": "entry",
            "type": "message.output",
            "role": "assistant",
            "content": "ok",
        }
    ],
}


def get_weather(city: str) -> str:
    """Get the weather.

    Args:
        city: The city.
    """
    return "sunny"


def _stream_handler(seen: list[httpx.Request]):
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        events: list[dict[str, object]]
        if request.url.path == "/v1/conversations":  # first turn: a tool call
            events = [
                {"type": "conversation.response.started", "conversation_id": "conv_1"},
                {
                    "type": "function.call.delta",
                    "id": "fc_1",
                    "tool_call_id": "call_1",
                    "name": "get_weather",
                    "arguments": '{"city": "Paris"}',
                },
            ]
        else:  # second turn, after the tool result is appended
            events = [
                {"type": "message.output.delta", "id": "msg_1", "content": "sunny"}
            ]
        events.append({"type": "conversation.response.done", "usage": {}})
        sse = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
        return httpx.Response(
            200, headers={"content-type": "text/event-stream"}, text=sse
        )

    return handler


@pytest.mark.asyncio
async def test_run_stream_async_sends_http_headers_on_append() -> None:
    seen: list[httpx.Request] = []
    client = Mistral(
        api_key="test",
        async_client=httpx.AsyncClient(
            transport=httpx.MockTransport(_stream_handler(seen))
        ),
    )
    async with RunContext(model="mistral-medium-latest") as ctx:
        ctx.register_func(get_weather)
        events = await client.beta.conversations.run_stream_async(
            run_ctx=ctx, inputs="hi", http_headers={"x-request-tag": "abc"}
        )
        async for _ in events:
            pass

    assert [(r.url.path, r.headers.get("x-request-tag")) for r in seen] == [
        ("/v1/conversations", "abc"),
        ("/v1/conversations/conv_1", "abc"),
    ]


@pytest.mark.asyncio
async def test_run_stream_async_function_result_created_at_is_event_time() -> None:
    seen: list[httpx.Request] = []
    client = Mistral(
        api_key="test",
        async_client=httpx.AsyncClient(
            transport=httpx.MockTransport(_stream_handler(seen))
        ),
    )
    before = datetime.datetime.now(tz=datetime.timezone.utc)
    created: list[datetime.datetime | None] = []
    async with RunContext(model="mistral-medium-latest") as ctx:
        ctx.register_func(get_weather)
        events = await client.beta.conversations.run_stream_async(
            run_ctx=ctx, inputs="hi"
        )
        async for event in events:
            if not isinstance(event, RunResult) and event.event == "function.result":
                created.append(event.data.created_at)

    assert len(created) == 1
    assert created[0] is not None and created[0] >= before


@pytest.mark.asyncio
async def test_run_async_with_agent_updates_agent_on_async_client() -> None:
    calls: list[tuple[str, str, str]] = []

    def transport(name: str) -> httpx.MockTransport:
        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((name, request.method, request.url.path))
            body = AGENT if "/agents/" in request.url.path else RESPONSE
            return httpx.Response(200, json=body)

        return httpx.MockTransport(handler)

    client = Mistral(
        api_key="test",
        client=httpx.Client(transport=transport("sync")),
        async_client=httpx.AsyncClient(transport=transport("async")),
    )
    async with RunContext(agent_id="ag_1") as ctx:
        await client.beta.conversations.run_async(run_ctx=ctx, inputs="Hello")

    assert calls == [
        ("async", "GET", "/v1/agents/ag_1"),
        ("async", "PATCH", "/v1/agents/ag_1"),
        ("async", "POST", "/v1/conversations"),
    ]
