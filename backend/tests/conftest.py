"""Pytest fixtures using an isolated SQLite database per test session."""

import os
import tempfile
from typing import AsyncGenerator, Generator

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.main import app


@pytest.fixture(scope="session")
def test_db_engine():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    url = f"sqlite:///{path}"
    engine = create_engine(url, connect_args={"check_same_thread": False}, future=True)

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture()
def db_session(test_db_engine) -> Generator[Session, None, None]:
    TestingSessionLocal = sessionmaker(
        bind=test_db_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest_asyncio.fixture()
async def client(db_session: Session) -> AsyncGenerator[httpx.AsyncClient, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    from app.core.config import get_settings
    from app.core.redis_client import cache

    settings = get_settings()
    prev_rl = settings.rate_limit_enabled
    settings.rate_limit_enabled = False
    cache._counters.clear()

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    settings.rate_limit_enabled = prev_rl
    app.dependency_overrides.clear()
