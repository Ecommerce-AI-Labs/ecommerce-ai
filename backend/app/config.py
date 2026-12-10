import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Environment-backed application settings. Secrets are never logged."""

    def __init__(self) -> None:
        self.app_name = os.getenv("APP_NAME", "E-commerce AI API")
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.api_prefix = os.getenv("API_PREFIX", "/api/v1")
        self.database_url = os.getenv("DATABASE_URL")
        self.db_password = os.getenv("DB_PASSWORD")
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_port = int(os.getenv("DB_PORT", "5432"))
        self.db_name = os.getenv("DB_NAME", "ecommerce_ai")
        self.supabase_url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.supabase_jwt_secret = os.getenv("SUPABASE_JWT_SECRET")
        self.supabase_jwks_url = os.getenv("SUPABASE_JWKS_URL") or (
            f"{self.supabase_url}/auth/v1/.well-known/jwks.json"
            if self.supabase_url else None
        )
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        self.stripe_secret_key = os.getenv("STRIPE_SECRET_KEY")
        self.stripe_webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        self.encryption_key = os.getenv("APP_ENCRYPTION_KEY")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
