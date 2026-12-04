"""SQLAlchemy 2.x engine, session management, and readiness checks."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from arl.config import DatabaseSettings
from arl.infrastructure.logging import redact_log_text

_logger = logging.getLogger("arl.infrastructure.db")


class DatabaseConfigurationError(ValueError):
    """Raised when database settings are missing or invalid for runtime use."""


@dataclass(frozen=True)
class DatabaseHealth:
    """Result of a database readiness probe."""

    ready: bool
    detail: str


def create_db_engine(
    database_url: str,
    *,
    pool_size: int = 5,
    echo: bool = False,
) -> Engine:
    """Create a SQLAlchemy Engine without opening an immediate connection."""
    kwargs: dict[str, Any] = {
        "echo": echo,
        "pool_pre_ping": True,
    }
    if not database_url.startswith("sqlite"):
        kwargs["pool_size"] = pool_size
    return create_engine(database_url, **kwargs)


def create_db_engine_from_settings(settings: DatabaseSettings) -> Engine:
    """Create a SQLAlchemy Engine from typed DatabaseSettings."""
    if settings.database_url is None:
        raise DatabaseConfigurationError(
            "ARL_DATABASE_URL must be configured to create a database engine."
        )
    return create_db_engine(
        settings.database_url.get_secret_value(),
        pool_size=settings.pool_size,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a SQLAlchemy sessionmaker bound to the given engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@contextmanager
def session_scope(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    """Provide a transactional session scope that always closes cleanly."""
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def check_database_readiness(engine: Engine) -> DatabaseHealth:
    """Execute a lightweight SELECT 1 probe and return readiness without leaking secrets."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return DatabaseHealth(ready=True, detail="PostgreSQL connection ready.")
    except (SQLAlchemyError, OSError) as exc:
        safe_detail = redact_log_text(str(exc.__class__.__name__))
        _logger.warning("Database readiness check failed (%s).", safe_detail)
        return DatabaseHealth(ready=False, detail=f"Database unavailable ({safe_detail}).")
