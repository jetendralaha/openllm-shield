"""Async reverse-proxy: forwards validated requests to the upstream LLM API."""

from __future__ import annotations

import httpx
from fastapi import Request
from fastapi.responses import StreamingResponse, JSONResponse

from config import settings

# Persistent async client – reused across requests for connection pooling.
_client: httpx.AsyncClient | None = None


async def get_client() -> httpx.AsyncClient:
    """Lazy-initialise and return the shared ``httpx.AsyncClient``."""
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(
            base_url=settings.upstream_llm_url,
            timeout=httpx.Timeout(60.0, connect=10.0),
        )
    return _client


async def close_client() -> None:
    """Gracefully close the HTTP client (call on app shutdown)."""
    global _client
    if _client is not None and not _client.is_closed:
        await _client.aclose()
        _client = None


async def forward_request(
    payload: dict,
    extra_headers: dict[str, str] | None = None,
) -> JSONResponse | StreamingResponse:
    """Forward *payload* to the upstream LLM and return the response.

    Parameters
    ----------
    payload:
        The full JSON body to send upstream (already validated).
    extra_headers:
        Optional headers to include on the **response** back to the caller
        (e.g. ``x-llm-risk-score``).
    """
    client = await get_client()

    # Build outgoing headers
    upstream_headers: dict[str, str] = {
        "Content-Type": "application/json",
    }
    if settings.upstream_api_key:
        upstream_headers["Authorization"] = f"Bearer {settings.upstream_api_key}"

    is_stream = payload.get("stream", False)

    if is_stream:
        # ── Streaming (SSE) pass-through ───────────────────────────
        upstream_req = client.build_request(
            method="POST",
            url="/v1/chat/completions",
            json=payload,
            headers=upstream_headers,
        )
        upstream_resp = await client.send(upstream_req, stream=True)

        async def _iter_content():
            try:
                async for chunk in upstream_resp.aiter_bytes():
                    yield chunk
            finally:
                await upstream_resp.aclose()

        response_headers = dict(upstream_resp.headers)
        if extra_headers:
            response_headers.update(extra_headers)

        return StreamingResponse(
            content=_iter_content(),
            status_code=upstream_resp.status_code,
            headers=response_headers,
            media_type=upstream_resp.headers.get(
                "content-type", "text/event-stream"
            ),
        )
    else:
        # ── Standard JSON response ─────────────────────────────────
        upstream_resp = await client.post(
            "/v1/chat/completions",
            json=payload,
            headers=upstream_headers,
        )

        response_headers: dict[str, str] = {}
        if extra_headers:
            response_headers.update(extra_headers)

        return JSONResponse(
            content=upstream_resp.json(),
            status_code=upstream_resp.status_code,
            headers=response_headers,
        )
