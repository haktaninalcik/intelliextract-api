"""Deployment configuration loaded from environment variables or .env."""

from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app import __version__

DEFAULT_MODELS = {"openai": "gpt-4o-mini", "anthropic": "claude-haiku-5-5"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True
    )

    ai_provider: Literal["openai", "anthropic"] = "openai"
    ai_model: str = Field(default="", max_length=200)
    openai_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")
    ai_timeout_seconds: float = Field(default=30, gt=0, le=120)
    ai_max_output_tokens: int = Field(default=2048, ge=128, le=8192)
    max_ai_text_chars: int = Field(default=24_000, ge=1000, le=100_000)

    api_keys: SecretStr = SecretStr("")
    app_name: str = "IntelliExtract API"
    app_version: str = __version__
    debug: bool = False
    rate_limit_authenticated: int = Field(default=100, ge=1)
    max_file_size_mb: int = Field(default=10, ge=1, le=32)
    max_pdf_pages: int = Field(default=50, ge=1, le=100)
    cors_origins: str = ""

    @field_validator("ai_model")
    @classmethod
    def strip_model(cls, model: str) -> str:
        return model.strip()

    @property
    def model(self) -> str:
        return self.ai_model or DEFAULT_MODELS[self.ai_provider]

    @property
    def provider_key(self) -> str:
        key = self.openai_api_key if self.ai_provider == "openai" else self.anthropic_api_key
        return key.get_secret_value().strip()

    @property
    def api_keys_list(self) -> list[str]:
        insecure_defaults = {"demo-key-1", "demo-key-2", "demo-key-3"}
        return [
            key.strip()
            for key in self.api_keys.get_secret_value().split(",")
            if key.strip() and key.strip() not in insecure_defaults
        ]

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


settings = Settings()
