from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Agent Platform API"
    app_version: str = "0.1.0"
    environment: str = "development"
    jwt_secret: str = "development-only-change-this-jwt-secret-32chars"
    api_key_pepper: str = "development-only-change-this-api-key-pepper"
    internal_service_secret: str = "development-internal-secret-change-me"
    access_token_minutes: int = 30
    database_url: str = (
        "postgresql+asyncpg://agent_platform:agent_platform_dev@localhost:5432/agent_platform"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
