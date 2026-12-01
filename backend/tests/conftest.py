from __future__ import annotations

from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session, sessionmaker

import app.models  # noqa: F401 - ensure all ORM models are registered on Base.metadata
from app.core.config import settings
from app.core.db import Base, get_db
from app.main import app


def _validated_test_database_url() -> str:
    test_url = settings.DATABASE_URL_TEST
    if not test_url:
        raise RuntimeError("DATABASE_URL_TEST must be configured")
    if test_url == settings.DATABASE_URL:
        raise RuntimeError("DATABASE_URL_TEST must not equal DATABASE_URL")

    db_name = make_url(test_url).database or ""
    if not db_name.endswith("_test"):
        raise RuntimeError(
            f"Refusing to run DB tests against database {db_name!r}: name must end with '_test'"
        )
    return test_url


@pytest.fixture(scope="session")
def db_engine() -> Generator[Engine, None, None]:
    """Provide a SQLAlchemy engine bound to the isolated *_test database."""
    test_url = _validated_test_database_url()
    engine = create_engine(test_url, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture()
def db_session(db_engine: Engine) -> Generator[Session, None, None]:
    """Provide a per-test Session wrapped in a rolled-back outer transaction."""
    connection = db_engine.connect()
    transaction = connection.begin()
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=connection,
        join_transaction_mode="create_savepoint",
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Provide a TestClient with get_db overridden to use the rolled-back test session."""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
