"""Application configuration.

All settings are read from environment variables (or a local ``.env`` file)
using ``pydantic-settings``. This removes the hardcoded database credentials
that the original scripts shipped with and gives a single, validated source of
truth for configuration.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings loaded from the environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Royal Cable Connection Center"
    environment: str = "development"
    debug: bool = True

    # Signs session cookies and CSRF tokens. Override in production.
    secret_key: str = "change-me-to-a-long-random-string"

    # SQLAlchemy database URL. Defaults to a local, zero-config SQLite file.
    database_url: str = "sqlite:///./cable.db"

    # Session cookie hardening.
    session_https_only: bool = False
    session_max_age: int = 60 * 60 * 24 * 14  # 14 days

    host: str = "127.0.0.1"
    port: int = 8000

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""
    return Settings()


settings = get_settings()
