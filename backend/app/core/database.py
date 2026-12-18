"""SQLAlchemy 2.0 database engine, session factory, connection pooling, and health probe."""

import time
from typing import Generator, Tuple

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for all LearnForge models."""


def _build_engine():
    settings = get_settings()
    url = settings.normalized_database_url
    is_sqlite = url.startswith("sqlite")
    connect_args = {}
    engine_kwargs: dict = {
        "pool_pre_ping": True,
        "future": True,
    }

    if is_sqlite:
        connect_args["check_same_thread"] = False
    else:
        # Neon PostgreSQL / Render pooled connections
        engine_kwargs.update(
            {
                "pool_size": settings.db_pool_size,
                "max_overflow": settings.db_max_overflow,
                "pool_recycle": settings.db_pool_recycle,
                "pool_timeout": settings.db_pool_timeout,
            }
        )
        if settings.db_sslmode:
            connect_args["sslmode"] = settings.db_sslmode
        elif "neon.tech" in url and "sslmode=" not in url:
            connect_args["sslmode"] = "require"

    engine = create_engine(url, connect_args=connect_args, **engine_kwargs)

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = _build_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database_connection() -> Tuple[bool, float]:
    """Execute a lightweight SELECT 1 probe without leaking connection details."""
    start = time.perf_counter()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, round((time.perf_counter() - start) * 1000, 2)
    except Exception:
        return False, round((time.perf_counter() - start) * 1000, 2)
