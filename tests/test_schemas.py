"""Unit tests for Pydantic request / response models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from models.schemas import (
    BlockedResponse,
    ChatCompletionRequest,
    ChatMessage,
    ScanResult,
)


# ── ChatMessage ────────────────────────────────────────────────────────


class TestChatMessage:
    def test_valid_user_message(self):
        msg = ChatMessage(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    def test_valid_system_message(self):
        msg = ChatMessage(role="system", content="You are a helper.")
        assert msg.role == "system"

    def test_invalid_role_rejected(self):
        with pytest.raises(ValidationError):
            ChatMessage(role="hacker", content="oops")


# ── ChatCompletionRequest ──────────────────────────────────────────────


class TestChatCompletionRequest:
    def test_minimal_request(self):
        req = ChatCompletionRequest(
            model="gpt-4",
            messages=[ChatMessage(role="user", content="Hi")],
        )
        assert req.model == "gpt-4"
        assert req.stream is False

    def test_extra_fields_preserved(self):
        """OpenAI-compatible: unknown fields should be forwarded, not rejected."""
        req = ChatCompletionRequest(
            model="gpt-4",
            messages=[ChatMessage(role="user", content="Hi")],
            top_p=0.9,
            frequency_penalty=0.5,
        )
        assert req.model_extra.get("top_p") == 0.9

    def test_missing_model_rejected(self):
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                messages=[ChatMessage(role="user", content="Hi")]
            )


# ── ScanResult ─────────────────────────────────────────────────────────


class TestScanResult:
    def test_valid_low(self):
        result = ScanResult(risk_score=0, severity="low")
        assert result.matched_patterns == []

    def test_valid_high(self):
        result = ScanResult(
            risk_score=80,
            severity="high",
            matched_patterns=["bypass_safety"],
        )
        assert result.risk_score == 80

    def test_score_above_100_rejected(self):
        with pytest.raises(ValidationError):
            ScanResult(risk_score=101, severity="high")

    def test_score_below_0_rejected(self):
        with pytest.raises(ValidationError):
            ScanResult(risk_score=-1, severity="low")


# ── BlockedResponse ────────────────────────────────────────────────────


class TestBlockedResponse:
    def test_default_error_message(self):
        resp = BlockedResponse(risk_score=60)
        assert "injection" in resp.error.lower()

    def test_custom_patterns(self):
        resp = BlockedResponse(
            risk_score=80,
            matched_patterns=["bypass_safety", "jailbreak_attempt"],
        )
        assert len(resp.matched_patterns) == 2
