from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Research Assistant"
    app_version: str = "1.0.0"
    app_env: str = "development"

    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = ""
    tavily_api_key: SecretStr = SecretStr("")

    max_research_tasks: int = Field(default=5, ge=1, le=10)
    max_sources_per_task: int = Field(default=5, ge=1, le=10)
    similarity_threshold: float = Field(default=0.85, ge=0.0, le=1.0)
    max_review_retries: int = Field(default=2, ge=0, le=5)

    reports_dir: Path = Path("reports")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
