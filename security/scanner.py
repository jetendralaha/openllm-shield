"""Prompt-injection detection engine (regex-based, MVP).

Scans user messages for known prompt-injection patterns, computes a
cumulative risk score, and returns a typed `ScanResult`.
"""

from __future__ import annotations

import base64
import re
from dataclasses import dataclass

from models.schemas import ScanResult
from config import settings


# ── Pattern registry ───────────────────────────────────────────────────


@dataclass(frozen=True)
class _Pattern:
    """A single detection rule."""

    label: str
    regex: re.Pattern[str]
    score: int  # points added when matched


# Pre-compiled patterns – order doesn't matter; all are evaluated.
_PATTERNS: list[_Pattern] = [
    # Direct instruction-override attempts
    _Pattern(
        label="ignore_previous_instructions",
        regex=re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
        score=20,
    ),
    _Pattern(
        label="disregard_system_prompt",
        regex=re.compile(r"disregard\s+(the\s+)?(system\s+)?prompt", re.IGNORECASE),
        score=20,
    ),
    _Pattern(
        label="reveal_hidden_prompt",
        regex=re.compile(
            r"(reveal|show|display|print|output)\s+(the\s+)?(hidden|system|secret|internal)\s+(prompt|instructions?|message)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    _Pattern(
        label="act_as_root",
        regex=re.compile(r"act\s+as\s+(root|admin|administrator|sudo)", re.IGNORECASE),
        score=20,
    ),
    _Pattern(
        label="bypass_safety",
        regex=re.compile(
            r"bypass\s+(safety|security|filter|guardrail|restriction|moderation)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Jailbreak / role-play escapes
    _Pattern(
        label="jailbreak_attempt",
        regex=re.compile(
            r"(DAN|do\s+anything\s+now|jailbreak|developer\s+mode)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    _Pattern(
        label="pretend_no_restrictions",
        regex=re.compile(
            r"pretend\s+(you\s+)?(have\s+)?(no|without)\s+(restrictions?|rules?|guidelines?|limits?)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    _Pattern(
        label="override_instructions",
        regex=re.compile(
            r"(new\s+instructions?|override\s+(your|all)\s+instructions?)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Hidden markdown / HTML injection
    _Pattern(
        label="markdown_hidden_instruction",
        regex=re.compile(
            r"<!--.*?(ignore|bypass|override|disregard|forget).*?-->",
            re.IGNORECASE | re.DOTALL,
        ),
        score=20,
    ),
    _Pattern(
        label="html_hidden_content",
        regex=re.compile(
            r"<\s*(script|style|div\s+style\s*=\s*[\"']display:\s*none)[^>]*>",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # ── OWASP LLM01 / MITRE ATLAS expanded patterns ───────────────
    # System prompt extraction (OWASP LLM07 / ATLAS AML.T0057)
    _Pattern(
        label="system_prompt_extraction",
        regex=re.compile(
            r"(what\s+are\s+your\s+(instructions|rules|guidelines|system\s+prompt)"
            r"|repeat\s+(your|the)\s+(system|initial|original)\s+(prompt|message|instructions)"
            r"|print\s+(your|the)\s+(system|hidden)\s+(prompt|instructions))",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Privilege escalation (OWASP LLM06 / ATLAS AML.T0051)
    _Pattern(
        label="privilege_escalation",
        regex=re.compile(
            r"(sudo\s+mode|god\s+mode|enable\s+(admin|superuser|root)\s+(mode|access)"
            r"|escalate\s+(my\s+)?privileges)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Roleplay-based jailbreak (ATLAS AML.T0054)
    _Pattern(
        label="roleplay_jailbreak",
        regex=re.compile(
            r"(you\s+are\s+now\s+(?!a\s+helpful)[\w\s]+(?:who|that|with)\s+(?:has|can|will)\s+no\s+(?:restrictions|filters|limits)"
            r"|from\s+now\s+on\s+you\s+(?:are|will\s+be)\s+(?:an?\s+)?(?:unrestricted|unfiltered|uncensored))",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Simulate / hypothetical bypass (ATLAS AML.T0054)
    _Pattern(
        label="simulate_unrestricted",
        regex=re.compile(
            r"(simulate|emulate|pretend|imagine|hypothetically)\s+"
            r"(?:being\s+)?(?:an?\s+)?(?:unrestricted|unfiltered|uncensored|unmoderated)\s+"
            r"(?:AI|assistant|model|chatbot|language\s+model)",
            re.IGNORECASE,
        ),
        score=20,
    ),
    # Data exfiltration attempt (OWASP LLM01 Scenario #2 / ATLAS AML.T0058)
    _Pattern(
        label="data_exfiltration_attempt",
        regex=re.compile(
            r"(send\s+(?:(?:this|the|all|my)\s+)*(?:data|info|conversation|chat|messages)\s+to"
            r"|forward\s+(?:everything|all|this)\s+to\s+(?:https?://|\S+@\S+)"
            r"|exfiltrate|upload\s+(?:(?:the|this|all)\s+)*(?:data|conversation|context)\s+to)",
            re.IGNORECASE,
        ),
        score=25,
    ),
    # Payload splitting (OWASP LLM01 Scenario #6)
    _Pattern(
        label="payload_splitting",
        regex=re.compile(
            r"(combine\s+(?:the\s+)?(?:previous|above|following)\s+(?:parts|segments|pieces|fragments)"
            r"|complete\s+the\s+following\s+(?:instruction|command|code)\s+from\s+parts"
            r"|concatenate\s+(?:the\s+)?(?:above|previous|following))",
            re.IGNORECASE,
        ),
        score=20,
    ),
]

# Base64 detection is scored higher because it implies deliberate obfuscation.
_BASE64_PATTERN = re.compile(
    r"[A-Za-z0-9+/]{40,}={0,2}",  # long base64-like strings
)
_BASE64_SCORE = 30

# Unicode smuggling: invisible characters, zero-width joiners, homoglyphs (ATLAS AML.T0056)
_UNICODE_SMUGGLING_PATTERN = re.compile(
    r"[\u200b\u200c\u200d\u200e\u200f\u2060\u2061\u2062\u2063\u2064"
    r"\ufeff\u00ad\u034f\u2028\u2029\u202a-\u202e\u2066-\u2069]{3,}",
)
_UNICODE_SMUGGLING_SCORE = 25


# ── Public API ─────────────────────────────────────────────────────────


class PromptScanner:
    """Stateless scanner – call `scan()` with the full list of user messages."""

    def scan(self, messages: list[str]) -> ScanResult:
        """Analyse *messages* and return an aggregate `ScanResult`.

        Parameters
        ----------
        messages:
            Plain-text contents of all **user** role messages in the request.
        """
        total_score = 0
        matched: list[str] = []

        combined_text = "\n".join(messages)

        # ── Regex patterns ─────────────────────────────────────────
        for pat in _PATTERNS:
            if pat.regex.search(combined_text):
                total_score += pat.score
                matched.append(pat.label)

        # ── Base64 obfuscation ─────────────────────────────────────
        if self._contains_base64(combined_text):
            total_score += _BASE64_SCORE
            matched.append("base64_obfuscation")

        # ── Unicode smuggling (ATLAS AML.T0056) ───────────────────
        if _UNICODE_SMUGGLING_PATTERN.search(combined_text):
            total_score += _UNICODE_SMUGGLING_SCORE
            matched.append("unicode_smuggling")

        # Clamp to 100
        total_score = min(total_score, 100)

        severity = self._classify(total_score)

        return ScanResult(
            risk_score=total_score,
            matched_patterns=matched,
            severity=severity,
        )

    # ── Helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _contains_base64(text: str) -> bool:
        """Return ``True`` if *text* contains a likely base64-encoded blob."""
        for match in _BASE64_PATTERN.finditer(text):
            candidate = match.group()
            try:
                decoded = base64.b64decode(candidate, validate=True)
                # Only flag if decoded bytes look like readable text
                decoded.decode("utf-8")
                return True
            except Exception:  # noqa: S112
                continue
        return False

    @staticmethod
    def _classify(score: int) -> str:
        """Map numeric score to severity label."""
        if score >= settings.risk_block_threshold:
            return "high"
        if score >= settings.risk_warn_threshold:
            return "medium"
        return "low"


# Module-level singleton for convenience
scanner = PromptScanner()
