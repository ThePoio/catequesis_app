from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    secret_key: str = "change_this_for_production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 180
    database_url: str = "postgresql+psycopg://catequesis_user:changeme@db:5432/catequesis"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
