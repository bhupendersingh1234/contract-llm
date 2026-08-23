"""Typed, validated application configuration."""
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        extra="ignore",
    )

    openai_api_key: SecretStr
    default_model: str = "gpt-4o-mini"
    max_retries: int = Field(2, ge=0, le=5)
    max_concurrency: int = Field(4, ge=1, le=64)
    log_level: Literal["debug", "info", "warning", "error"] = "info"
    debug: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
