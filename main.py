"""OpenLLM Shield – FastAPI application entry-point.

Exposes ``POST /v1/chat/completions`` as a security-scanning reverse proxy
in front of an upstream LLM API.
"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from config import settings
from gateway.proxy import close_client, forward_request
from models.schemas import BlockedResponse, ChatCompletionRequest, ScanResult
from security.scanner import scanner

# ── Logging ────────────────────────────────────────────────────────────

logging.basicConfig(
    level=settings.log_level.upper(),
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("openllmshield")


# ── Application lifecycle ─────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    logger.info(
        "OpenLLM Shield starting – upstream=%s", settings.upstream_llm_url
    )
    yield
    await close_client()
    logger.info("OpenLLM Shield shut down.")


app = FastAPI(
    title="OpenLLM Shield",
    description="LLM Security Gateway – detects prompt injection attacks.",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Health check ───────────────────────────────────────────────────────


@app.get("/health")
async def health():
    """Lightweight liveness probe."""
    return {"status": "ok"}


# ── Main endpoint ─────────────────────────────────────────────────────


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    """Scan → Decide → Forward (or Block) pipeline."""

    start = time.monotonic()

    # 1. Parse body
    body = await request.json()
    chat_request = ChatCompletionRequest(**body)

    # 2. Extract user messages for scanning
    user_texts: list[str] = [
        msg.content for msg in chat_request.messages if msg.role == "user"
    ]

    # 3. Scan
    result: ScanResult = scanner.scan(user_texts)

    # 4. Resolve caller IP
    client_ip = request.client.host if request.client else "unknown"

    # 5. Decision
    decision: str

    if result.severity == "high":
        decision = "blocked"
        _log_event(client_ip, result, decision, time.monotonic() - start)

        blocked = BlockedResponse(
            risk_score=result.risk_score,
            matched_patterns=result.matched_patterns,
        )
        return JSONResponse(status_code=403, content=blocked.model_dump())

    extra_headers: dict[str, str] = {}
    if result.severity == "medium":
        decision = "warn"
        extra_headers["x-llm-risk-score"] = str(result.risk_score)
    else:
        decision = "allow"

    _log_event(client_ip, result, decision, time.monotonic() - start)

    # 6. Forward to upstream
    # Re-serialise via the original body dict so extra fields are preserved.
    return await forward_request(body, extra_headers=extra_headers or None)


# ── Logging helper ─────────────────────────────────────────────────────


def _log_event(
    client_ip: str,
    result: ScanResult,
    decision: str,
    latency_s: float,
) -> None:
    """Emit a structured log line for every request."""
    logger.info(
        "ip=%s risk_score=%d severity=%s decision=%s patterns=%s latency=%.3fs",
        client_ip,
        result.risk_score,
        result.severity,
        decision,
        result.matched_patterns,
        latency_s,
    )


# ── Dev entry-point ───────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level=settings.log_level.lower(),
    )
