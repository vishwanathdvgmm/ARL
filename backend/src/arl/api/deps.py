"""FastAPI dependency providers."""

from __future__ import annotations

from fastapi import Request
from sqlalchemy.engine import Engine

from arl.config import ApiSettings


def get_api_settings(request: Request) -> ApiSettings:
    """Return the application's typed ApiSettings from app state."""
    settings: ApiSettings = request.app.state.settings
    return settings


def get_db_engine(request: Request) -> Engine | None:
    """Return the SQLAlchemy Engine from app state, if configured."""
    engine: Engine | None = getattr(request.app.state, "engine", None)
    return engine
