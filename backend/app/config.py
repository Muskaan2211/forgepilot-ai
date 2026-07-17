from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ForgePilot AI"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"
    demo_mode: bool = True

    database_url: str = "sqlite+aiosqlite:///./forgepilot.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "change-me-before-production-use-32-plus-characters"
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 720

    github_client_id: str = ""
    github_client_secret: str = ""
    github_oauth_scope: str = "read:user user:email"

    llm_provider: str = "demo"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    otel_service_name: str = "forgepilot-api"
    otel_exporter_otlp_endpoint: str = ""
    ragas_enabled: bool = False
    repository_root: str = str(Path(__file__).resolve().parents[2] / "sample-repo")

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
