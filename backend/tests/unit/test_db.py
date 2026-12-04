"""Unit tests for ARL SQLAlchemy engine, session lifecycle, and readiness checks."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import SecretStr
from sqlalchemy import text

from arl.config import DatabaseSettings
from arl.infrastructure.db import (
    DatabaseConfigurationError,
    check_database_readiness,
    create_db_engine,
    create_db_engine_from_settings,
    create_session_factory,
    session_scope,
)


def test_create_engine_from_settings_requires_url() -> None:
    settings = DatabaseSettings(database_url=None)
    with pytest.raises(DatabaseConfigurationError, match="ARL_DATABASE_URL"):
        create_db_engine_from_settings(settings)


def test_create_engine_from_settings_success() -> None:
    settings = DatabaseSettings(
        database_url=SecretStr("postgresql+psycopg://arl:secret@localhost:5432/arl"),
        pool_size=3,
    )
    engine = create_db_engine_from_settings(settings)
    try:
        assert engine.url.drivername == "postgresql+psycopg"
        assert engine.url.database == "arl"
    finally:
        engine.dispose()


def test_session_scope_commit_rollback_and_close(tmp_path: Path) -> None:
    db_file = tmp_path / "session_test.db"
    engine = create_db_engine(f"sqlite:///{db_file}")
    try:
        with engine.begin() as conn:
            conn.execute(text("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)"))

        factory = create_session_factory(engine)

        with session_scope(factory) as session:
            session.execute(text("INSERT INTO items (id, name) VALUES (1, 'alpha')"))

        with pytest.raises(RuntimeError, match="boom"):
            with session_scope(factory) as session:
                session.execute(text("INSERT INTO items (id, name) VALUES (2, 'beta')"))
                raise RuntimeError("boom")

        with engine.connect() as conn:
            rows = conn.execute(text("SELECT id, name FROM items")).fetchall()
        assert rows == [(1, "alpha")]
    finally:
        engine.dispose()


def test_check_database_readiness_handles_connection_failure() -> None:
    engine = create_db_engine("postgresql+psycopg://arl:topsecret@127.0.0.1:1/arl")
    try:
        health = check_database_readiness(engine)
        assert health.ready is False
        assert "topsecret" not in health.detail
        assert "unavailable" in health.detail.lower()
    finally:
        engine.dispose()
