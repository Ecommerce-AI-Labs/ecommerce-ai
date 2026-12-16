from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


def _csv(value: str | None, default: list[str]) -> list[str]:
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    """Environment-backed settings for local and hosted deployments."""

    def __init__(self) -> None:
        self.app_name = os.getenv("APP_NAME", "AgencyGrid API")
        self.environment = os.getenv("ENVIRONMENT", "development").lower()
        self.api_prefix = os.getenv("API_PREFIX", "/api/v1").rstrip("/")

        # Use the Supabase PostgreSQL connection string in DATABASE_URL.
        # SUPABASE_DB_URL is accepted as an alternative to make setup clearer.
        self.database_url = (
            os.getenv("DATABASE_URL")
            or os.getenv("SUPABASE_DB_URL")
        )
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_password = os.getenv("DB_PASSWORD")
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_name = os.getenv("DB_NAME", "agencygrid")
        try:
            self.db_port = int(os.getenv("DB_PORT", "5432"))
        except ValueError as exc:
            raise ValueError("DB_PORT must be a valid integer") from exc

        self.supabase_url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.supabase_jwt_secret = os.getenv("SUPABASE_JWT_SECRET")
        self.supabase_jwks_url = (
            os.getenv("SUPABASE_JWKS_URL")
            or (
                f"{self.supabase_url}/auth/v1/.well-known/jwks.json"
                if self.supabase_url else None
            )
        )

        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.ai_provider = os.getenv("AI_PROVIDER", "openai").lower()
        try:
            self.openai_timeout_seconds = float(
                os.getenv("OPENAI_TIMEOUT_SECONDS", "25")
            )
        except ValueError as exc:
            raise ValueError("OPENAI_TIMEOUT_SECONDS must be numeric") from exc

        self.frontend_url = os.getenv(
            "FRONTEND_URL", "http://localhost:3000"
        ).rstrip("/")
        self.cors_origins = _csv(
            os.getenv("CORS_ORIGINS"),
            [self.frontend_url, "http://127.0.0.1:3000"],
        )

        self.stripe_secret_key = os.getenv("STRIPE_SECRET_KEY")
        self.stripe_webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        self.encryption_key = os.getenv("APP_ENCRYPTION_KEY")
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        self.shopify_api_version = os.getenv(
            "SHOPIFY_API_VERSION", "2026-10"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
