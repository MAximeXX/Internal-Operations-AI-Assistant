from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    app_env: Literal["development", "test", "production"] = "development"
    demo_mode: Literal["off", "success", "timeout"] = "off"
    llm_provider: Literal["local", "openai"] = "local"
    openai_api_key: str | None = Field(default=None, repr=False)
    openai_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"
    leave_api_url: str = "https://reqres.in/api/users"
    leave_api_key: str | None = Field(
        default=None,
        repr=False,
        validation_alias=AliasChoices("REQRES_API_KEY", "LEAVE_API_KEY"),
    )
    request_timeout_seconds: float = Field(default=10.0, gt=0, le=60)
    policy_path: Path = Path("data/hr_policy.md")
    timezone: str = "Australia/Sydney"
    log_level: str = "INFO"

    @model_validator(mode="after")
    def validate_provider_credentials(self) -> "Settings":
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
