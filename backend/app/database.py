
from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings


def build_database_url() -> str | URL:
    """
    Build the database connection URL.

    DATABASE_URL takes priority.

    If DATABASE_URL is not supplied, PostgreSQL connection
    details are assembled from the DB_* environment variables.

    SQLite is used as a local development fallback when no
    PostgreSQL password or DATABASE_URL is configured.
    """

    if settings.database_url:
        url = settings.database_url.strip()

        # Normalize common PostgreSQL URL formats for psycopg 3.
        if url.startswith("postgres://"):
            url = url.replace(
                "postgres://",
                "postgresql+psycopg://",
                1,
            )

        elif url.startswith("postgresql://"):
            url = url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1,
            )

        return url

    if settings.db_password:
        return URL.create(
            drivername="postgresql+psycopg",
            username=settings.db_user,
            password=settings.db_password,
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
        )

    if settings.environment == "development":
        return "sqlite:///./ecommerce_ai.db"

    raise RuntimeError(
        "Database configuration is missing. "
        "Set DATABASE_URL or configure DB_USER, "
        "DB_PASSWORD, DB_HOST, DB_PORT and DB_NAME."
    )


database_url = build_database_url()

is_sqlite = (
    str(database_url).startswith("sqlite:")
)

engine_options = {
    "pool_pre_ping": True,
}

if is_sqlite:
    engine_options["connect_args"] = {
        "check_same_thread": False,
    }

    # SQLite does not support the same connection pooling
    # configuration as PostgreSQL.
    if str(database_url) == "sqlite://":
        engine_options["poolclass"] = None

engine = create_engine(
    database_url,
    **engine_options,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)

Base = declarative_base()


def get_db():
    """
    Provide a database session to application dependencies.

    The session is always closed after the request.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
