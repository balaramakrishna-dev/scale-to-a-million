from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "scale-to-a-million"
    environment: str = "local"

    database_url: str = "postgresql://app:app@localhost:5432/app"
    db_pool_min_size: int = 2
    db_pool_max_size: int = 10
    db_command_timeout: float = 5.0

    # Signs access tokens. Anyone who knows it can create valid tokens,
    # so set a long random value outside local development.
    jwt_secret: str = "local-dev-secret-change-me-at-least-32-bytes"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 15
    refresh_token_days: int = 7


@lru_cache
def get_settings() -> Settings:
    """Return one cached Settings object for the whole app."""
    return Settings()
