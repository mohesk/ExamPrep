from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment / .env.

    The Azure OpenAI credentials live here and are only ever read on the
    backend — they are never returned in any response payload.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str

    # Single-user auth
    app_password: str
    jwt_secret: str
    jwt_expiry_days: int = 7
    jwt_algorithm: str = "HS256"

    # Azure OpenAI
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_deployment: str = ""
    azure_openai_api_version: str = "2024-08-01-preview"

    # CORS
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
