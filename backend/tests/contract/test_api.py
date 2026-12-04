"""Contract and smoke tests for the ARL FastAPI application."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from arl.api import create_app
from arl.config import ApiSettings, AppSettings, ModelSettings
from arl.infrastructure.db import create_db_engine


def test_version_endpoint_and_request_id(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_ENV", "test")
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
        model=ModelSettings(provider="mock", model_name="arl-mock-v1"),
    )
    app = create_app(settings=settings)
    assert app.title == "AI Research Laboratory (ARL) API"

    with TestClient(app) as client:
        resp = client.get("/api/v1/version", headers={"X-Request-ID": "req-smoke-1"})

    assert resp.status_code == 200
    assert resp.headers["X-Request-ID"] == "req-smoke-1"
    assert resp.json() == {
        "name": "arl-api",
        "version": "0.2.1",
        "environment": "test",
        "model_provider": "mock",
    }


def test_health_liveness_succeeds_without_database_or_connection() -> None:
    mock_engine = MagicMock()
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
    )
    app = create_app(settings=settings, engine=mock_engine)

    with TestClient(app) as client:
        resp = client.get("/health")

    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "liveness": "ok"}
    mock_engine.connect.assert_not_called()


def test_health_liveness_succeeds_when_database_unreachable() -> None:
    engine = create_db_engine("postgresql+psycopg://arl:secretpass@127.0.0.1:1/arl")
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
    )
    app = create_app(settings=settings, engine=engine)
    try:
        with TestClient(app) as client:
            resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok", "liveness": "ok"}
    finally:
        engine.dispose()


def test_ready_endpoint_succeeds_with_working_database(tmp_path: Path) -> None:
    db_path = tmp_path / "ready_ok.db"
    engine = create_db_engine(f"sqlite:///{db_path}")
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
    )
    app = create_app(settings=settings, engine=engine)
    try:
        with TestClient(app) as client:
            resp = client.get("/ready")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ready"
        assert body["readiness"] == "ready"
        assert body["database"]["ready"] is True
    finally:
        engine.dispose()


def test_ready_endpoint_503_when_unconfigured() -> None:
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
    )
    app = create_app(settings=settings, engine=None)
    with TestClient(app) as client:
        resp = client.get("/ready")

    assert resp.status_code == 503
    body = resp.json()
    assert body["status"] == "unready"
    assert body["readiness"] == "unready"
    assert body["database"]["ready"] is False


def test_ready_endpoint_503_when_database_unreachable() -> None:
    engine = create_db_engine("postgresql+psycopg://arl:secretpass@127.0.0.1:1/arl")
    settings = ApiSettings(
        app=AppSettings(env="test", log_level="INFO", log_format="json", app_version="0.2.1"),
    )
    app = create_app(settings=settings, engine=engine)
    try:
        with TestClient(app) as client:
            resp = client.get("/ready")
        assert resp.status_code == 503
        body = resp.json()
        assert body["status"] == "unready"
        assert body["readiness"] == "unready"
        assert body["database"]["ready"] is False
        assert "secretpass" not in str(body)
    finally:
        engine.dispose()
