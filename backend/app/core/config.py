"""Application configuration via environment variables with production validation."""

import json
from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_SECRET = "learnforge-dev-secret-change-in-production-min-32-chars"


class Settings(BaseSettings):
    """Centralized configuration for LearnForge backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "LearnForge"
    environment: str = "development"
    debug: bool = True
    secret_key: str = DEFAULT_DEV_SECRET
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days dev default; set shorter (e.g. 60) in prod
    refresh_token_expire_minutes: int = 60 * 24 * 30  # 30 days

    frontend_url: str = "http://localhost:3000"
    backend_cors_origins: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    database_url: str = "sqlite:///./learnforge.db"
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_recycle: int = 300
    db_pool_timeout: int = 30
    db_sslmode: str = ""

    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = ""
    celery_result_backend: str = ""

    github_client_id: str = ""
    github_client_secret: str = ""
    github_redirect_uri: str = "http://localhost:3000/settings/github/callback"
    github_webhook_secret: str = ""
    github_token_encryption_key: str = ""

    rate_limit_enabled: bool = True
    rate_limit_auth_per_minute: int = 20
    rate_limit_api_per_minute: int = 240
    cron_secret: str = ""
    auto_seed_on_user_init: bool = True

    ai_provider_api_url: str = ""
    ai_provider_api_key: str = ""
    ai_provider_model: str = "gpt-4o-mini"

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> List[str]:
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return []
            if value.startswith("["):
                return [str(v).strip().rstrip("/") for v in json.loads(value) if str(v).strip()]
            return [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return [str(v).strip().rstrip("/") for v in value if str(v).strip()]
        return ["http://localhost:3000"]

    @property
    def is_production(self) -> bool:
        return self.environment.strip().lower() == "production"

    @property
    def normalized_database_url(self) -> str:
        """Normalize Neon/Render postgres URLs to SQLAlchemy psycopg3 driver scheme."""
        url = self.database_url.strip()
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url[len("postgres://") :]
        if url.startswith("postgresql://") and "+psycopg" not in url.split("://", 1)[0]:
            return "postgresql+psycopg://" + url[len("postgresql://") :]
        return url

    @property
    def effective_cors_origins(self) -> List[str]:
        """Combine explicit CORS origins with frontend_url cleanly."""
        origins = list(dict.fromkeys(self.backend_cors_origins))
        fe = self.frontend_url.strip().rstrip("/")
        if fe and fe not in origins:
            origins.append(fe)
        return origins

    @property
    def effective_celery_broker_url(self) -> str:
        """Default Celery broker to redis_url (Upstash-safe single DB) when unset."""
        return (self.celery_broker_url or self.redis_url).strip()

    @property
    def effective_celery_result_backend(self) -> str:
        """Default Celery result backend to redis_url (Upstash-safe single DB) when unset."""
        return (self.celery_result_backend or self.redis_url).strip()

    def validate_production_config(self) -> List[str]:
        """Enforce hard security invariants in production and return non-fatal warnings."""
        warnings: List[str] = []
        if not self.is_production:
            return warnings

        if (
            not self.secret_key
            or self.secret_key == DEFAULT_DEV_SECRET
            or "change-this" in self.secret_key
            or len(self.secret_key) < 32
        ):
            raise RuntimeError(
                "SECRET_KEY must be set to a cryptographically strong secret (>= 32 chars) in production."
            )

        if self.normalized_database_url.startswith("sqlite"):
            raise RuntimeError(
                "SQLite is not permitted in production. Configure DATABASE_URL for PostgreSQL (Neon)."
            )

        if any("localhost" in origin or "127.0.0.1" in origin for origin in self.effective_cors_origins):
            warnings.append("BACKEND_CORS_ORIGINS still includes localhost in production.")
        if not self.github_webhook_secret:
            warnings.append("GITHUB_WEBHOOK_SECRET is unset; incoming webhooks will be rejected.")
        if not self.cron_secret:
            warnings.append("CRON_SECRET is unset; /api/internal/cron/tick endpoint is disabled.")
        if self.debug:
            warnings.append("DEBUG=true is enabled in production.")
        return warnings


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
