from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings


def build_database_url() -> str | URL:
    """Build the SQLAlchemy URL; hosted deployments must configure PostgreSQL."""
    if settings.database_url:
        url = settings.database_url.strip()
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+psycopg://", 1)
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+psycopg://", 1)
        return url

    if settings.db_password:
        return URL.create(
            drivername="postgresql+psycopg",
            username=settings.db_user,
            password=settings.db_password,
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
            query={"sslmode": "require"},
        )

    if settings.environment in {"development", "test", "testing"}:
        return "sqlite:///./ecommerce_ai.db"

    raise RuntimeError(
        "Database configuration is missing. Set DATABASE_URL to your "
        "Supabase PostgreSQL connection string before deploying."
    )


database_url = build_database_url()
is_sqlite = str(database_url).startswith("sqlite:")

engine_options: dict = {"pool_pre_ping": True}
if is_sqlite:
    engine_options["connect_args"] = {"check_same_thread": False}
else:
    engine_options.update({"pool_recycle": 1800, "pool_size": 5, "max_overflow": 10})

engine = create_engine(database_url, **engine_options)

if is_sqlite:
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)

Base = declarative_base()


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
