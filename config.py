"""Application configuration loaded from environment variables."""

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration for the OpenLLM Shield gateway."""

    # ── Upstream LLM provider ──────────────────────────────────────────
    upstream_llm_url: str = Field(
        default="https://api.openai.com",
        description="Base URL of the upstream LLM API to proxy to.",
    )
    upstream_api_key: str = Field(
        default="",
        description="API key forwarded to the upstream LLM provider.",
    )

    # ── Risk thresholds ────────────────────────────────────────────────
    risk_block_threshold: int = Field(
        default=60,
        description="Risk score at or above which a request is blocked (high).",
    )
    risk_warn_threshold: int = Field(
        default=30,
        description="Risk score at or above which a warning header is added (medium).",
    )

    # ── Redis (placeholder for rate-limiting) ──────────────────────────
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL for future rate-limiting.",
    )

    # ── Server ─────────────────────────────────────────────────────────
    host: str = Field(default="0.0.0.0", description="Bind host.")  # noqa: S104
    port: int = Field(default=8000, description="Bind port.")
    log_level: str = Field(default="INFO", description="Logging level.")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


# Singleton – import this everywhere
settings = Settings()
