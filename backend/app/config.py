
from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central environment-based application configuration."""

    def __init__(self) -> None:
        self.app_name = os.getenv(
            "APP_NAME",
            "E-commerce AI API",
        )

        self.environment = os.getenv(
            "ENVIRONMENT",
            "development",
        ).lower()

        self.api_prefix = os.getenv(
            "API_PREFIX",
            "/api/v1",
        ).rstrip("/")

        # Database
        self.database_url = os.getenv("DATABASE_URL")
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_password = os.getenv("DB_PASSWORD")
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_name = os.getenv("DB_NAME", "ecommerce_ai")

        try:
            self.db_port = int(os.getenv("DB_PORT", "5432"))
        except ValueError as exc:
            raise ValueError("DB_PORT must be a valid integer") from exc

        # Supabase authentication
        self.supabase_url = os.getenv(
            "SUPABASE_URL",
            "",
        ).rstrip("/")

        self.supabase_jwt_secret = os.getenv(
            "SUPABASE_JWT_SECRET"
        )

        self.supabase_jwks_url = (
            os.getenv("SUPABASE_JWKS_URL")
            or (
                f"{self.supabase_url}/auth/v1/.well-known/jwks.json"
                if self.supabase_url
                else None
            )
        )

        # OpenAI
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

        self.openai_model = os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini",
        )

        # Frontend
        self.frontend_url = os.getenv(
            "FRONTEND_URL",
            "http://localhost:3000",
        ).rstrip("/")
        configured_frontends = os.getenv("FRONTEND_URLS", "")
        frontend_origins = [self.frontend_url, *configured_frontends.split(",")]
        if self.environment == "development":
            frontend_origins.append("http://127.0.0.1:3000")
        self.frontend_origins = tuple(dict.fromkeys(
            origin.strip().rstrip("/")
            for origin in frontend_origins
            if origin.strip()
        ))

        try:
            self.max_request_body_bytes = int(
                os.getenv("MAX_REQUEST_BODY_BYTES", str(25 * 1024 * 1024))
            )
        except ValueError as exc:
            raise ValueError("MAX_REQUEST_BODY_BYTES must be an integer") from exc
        if self.max_request_body_bytes < 1024:
            raise ValueError("MAX_REQUEST_BODY_BYTES must be at least 1024")

        try:
            self.api_rate_limit_per_minute = int(os.getenv("API_RATE_LIMIT_PER_MINUTE", "300"))
            self.auth_rate_limit_per_minute = int(os.getenv("AUTH_RATE_LIMIT_PER_MINUTE", "10"))
        except ValueError as exc:
            raise ValueError("API and authentication rate limits must be integers") from exc
        if self.api_rate_limit_per_minute < 1 or self.auth_rate_limit_per_minute < 1:
            raise ValueError("API and authentication rate limits must be positive")

        # Stripe
        self.stripe_secret_key = os.getenv(
            "STRIPE_SECRET_KEY"
        )

        self.stripe_webhook_secret = os.getenv(
            "STRIPE_WEBHOOK_SECRET"
        )

        # Integration credential encryption
        self.encryption_key = os.getenv(
            "APP_ENCRYPTION_KEY"
        )

        # Scheduled job runner (called by an external cron)
        self.job_runner_token = os.getenv("JOB_RUNNER_TOKEN")

        # Inbound Shopify webhooks are signed with the app's client secret.
        self.shopify_webhook_secret = (
            os.getenv("SHOPIFY_WEBHOOK_SECRET")
            or os.getenv("SHOPIFY_CLIENT_SECRET")
        )

        # Team invitations
        try:
            self.invite_ttl_days = int(os.getenv("INVITE_TTL_DAYS", "7"))
        except ValueError as exc:
            raise ValueError("INVITE_TTL_DAYS must be a valid integer") from exc

        # Application logging
        self.log_level = os.getenv(
            "LOG_LEVEL",
            "INFO",
        ).upper()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()


settings = get_settings()
