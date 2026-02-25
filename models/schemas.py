"""Pydantic models for request / response payloads."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


# ── Incoming chat-completion request (OpenAI-compatible) ───────────────


class ChatMessage(BaseModel):
    """A single message in the conversation."""

    role: Literal["system", "assistant", "user"] = Field(
        ..., description="The role of the message author."
    )
    content: str = Field(..., description="The text content of the message.")


class ChatCompletionRequest(BaseModel):
    """Mirrors the OpenAI chat-completion request body."""

    model: str = Field(..., description="Model identifier, e.g. 'gpt-4'.")
    messages: list[ChatMessage] = Field(
        ..., description="Ordered list of conversation messages."
    )
    temperature: float | None = Field(default=None)
    max_tokens: int | None = Field(default=None)
    stream: bool = Field(default=False)

    # Allow any extra fields the caller sends so they are forwarded as-is.
    model_config = {"extra": "allow"}


# ── Scanner result ─────────────────────────────────────────────────────


class ScanResult(BaseModel):
    """Output of the prompt-injection scanner."""

    risk_score: int = Field(
        ..., ge=0, le=100, description="Aggregate risk score (0-100)."
    )
    matched_patterns: list[str] = Field(
        default_factory=list,
        description="Human-readable labels of matched patterns.",
    )
    severity: Literal["low", "medium", "high"] = Field(
        ..., description="Overall severity classification."
    )


# ── Blocked response ──────────────────────────────────────────────────


class BlockedResponse(BaseModel):
    """Returned when a request is blocked due to high injection risk."""

    error: str = Field(
        default="Prompt blocked due to injection risk",
        description="Error description.",
    )
    risk_score: int = Field(..., description="The computed risk score.")
    matched_patterns: list[str] = Field(
        default_factory=list,
        description="Patterns that triggered the block.",
    )
