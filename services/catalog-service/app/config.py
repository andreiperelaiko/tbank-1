from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "catalog-service"
    app_env: str = "local"
    log_level: str = "INFO"

    database_url: str = (
        "postgresql+asyncpg://catalog:catalog@localhost:5432/catalog"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 5

    auto_create_schema: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
