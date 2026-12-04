"""Unit tests for ARL typed configuration, validation, and secret redaction."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

import pytest
from pydantic import ValidationError

from arl.config import (
    REDACTED_VALUE,
    ApiSettings,
    AppSettings,
    ARLSettings,
    ConnectorSettings,
    DatabaseSettings,
    IdentitySettings,
    ModelSettings,
    RunnerSettings,
    WorkerProcessSettings,
)


def test_configuration_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "ARL_ENV",
        "ARL_LOG_LEVEL",
        "ARL_LOG_FORMAT",
        "ARL_DATABASE_URL",
        "ARL_MODEL_PROVIDER",
        "ARL_RUNNER_ENABLED",
        "ARL_RUNNER_BACKEND",
        "ARL_AUTH_MODE",
    ):
        monkeypatch.delenv(var, raising=False)

    settings = ARLSettings()
    assert settings.app.env == "local"
    assert settings.app.log_level == "INFO"
    assert settings.app.log_format == "json"
    assert settings.database.pool_size == 5
    assert settings.database.pgvector_enabled is False
    assert settings.identity.auth_mode == "local_single_user"
    assert settings.identity.local_user_id == UUID("00000000-0000-0000-0000-000000000001")
    assert settings.storage.artifact_backend == "filesystem"
    assert settings.storage.artifact_root == Path("./data/artifacts")
    assert settings.model.provider == "mock"
    assert settings.model.model_name == "arl-mock-v1"
    assert settings.model.allow_paid_model_usage is False
    assert settings.connectors.connectors_enabled == ["openalex", "crossref", "arxiv"]
    assert settings.runner.enabled is False
    assert settings.runner.backend == "noop"
    assert settings.runner.network_enabled is False
    assert settings.frontend.api_base_url == "http://localhost:8000"


def test_configuration_env_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_ENV", "local")
    monkeypatch.setenv("ARL_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ARL_LOG_FORMAT", "console")
    monkeypatch.setenv("ARL_DATABASE_URL", "postgresql+psycopg://arl:secret@localhost:5432/arl")
    monkeypatch.setenv("ARL_CONNECTORS_ENABLED", "openalex,arxiv")
    monkeypatch.setenv("ARL_MODEL_PROVIDER", "openai_compatible")
    monkeypatch.setenv("ARL_MODEL_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.setenv("ARL_RUNNER_ENABLED", "true")
    monkeypatch.setenv("ARL_RUNNER_BACKEND", "docker")

    api = ApiSettings(require_database=True)
    worker = WorkerProcessSettings(require_database=True)

    assert api.app.log_level == "DEBUG"
    assert api.app.log_format == "console"
    assert api.model.provider == "openai_compatible"
    assert str(api.model.base_url) == "http://localhost:11434/v1"
    assert worker.connectors.connectors_enabled == ["openalex", "arxiv"]
    assert worker.runner.enabled is True
    assert worker.runner.backend == "docker"


def test_invalid_configuration_rejections(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_ENV", "production")
    monkeypatch.setenv("ARL_LOG_FORMAT", "console")
    with pytest.raises(ValidationError, match="ARL_LOG_FORMAT=console"):
        AppSettings()

    monkeypatch.delenv("ARL_LOG_FORMAT", raising=False)
    monkeypatch.setenv("ARL_AUTH_MODE", "token")
    monkeypatch.delenv("ARL_API_TOKEN", raising=False)
    with pytest.raises(ValidationError, match="ARL_API_TOKEN"):
        IdentitySettings()

    monkeypatch.setenv("ARL_MODEL_PROVIDER", "openai_compatible")
    monkeypatch.delenv("ARL_MODEL_BASE_URL", raising=False)
    with pytest.raises(ValidationError, match="ARL_MODEL_BASE_URL"):
        ModelSettings()

    monkeypatch.setenv("ARL_MODEL_PROVIDER", "gemini")
    monkeypatch.setenv("ARL_MODEL_API_KEY", "test-key")
    monkeypatch.setenv("ARL_ALLOW_PAID_MODEL_USAGE", "false")
    with pytest.raises(ValidationError, match="ARL_ALLOW_PAID_MODEL_USAGE"):
        ModelSettings()

    monkeypatch.setenv("ARL_RUNNER_ENABLED", "true")
    monkeypatch.setenv("ARL_RUNNER_BACKEND", "noop")
    with pytest.raises(ValidationError, match="noop"):
        RunnerSettings()

    monkeypatch.setenv("ARL_RUNNER_ENABLED", "false")
    monkeypatch.setenv("ARL_RUNNER_BACKEND", "docker")
    with pytest.raises(ValidationError, match="must be 'noop'"):
        RunnerSettings()

    monkeypatch.setenv("ARL_DATABASE_URL", "mysql://user:pass@localhost/db")
    with pytest.raises(ValidationError, match="PostgreSQL"):
        DatabaseSettings()

    monkeypatch.delenv("ARL_DATABASE_URL", raising=False)
    monkeypatch.delenv("ARL_AUTH_MODE", raising=False)
    monkeypatch.delenv("ARL_MODEL_PROVIDER", raising=False)
    monkeypatch.setenv("ARL_ENV", "local")
    with pytest.raises(ValueError, match="ARL_DATABASE_URL is required"):
        ApiSettings(require_database=True)


def test_connector_json_list_parsing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_CONNECTORS_ENABLED", '["openalex","crossref"]')
    settings = ConnectorSettings()
    assert settings.connectors_enabled == ["openalex", "crossref"]


def test_secret_redaction(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ARL_DATABASE_URL", "postgresql://arl:supersecret@localhost:5432/arl")
    monkeypatch.setenv("ARL_AUTH_MODE", "token")
    monkeypatch.setenv("ARL_API_TOKEN", "tok-12345")
    monkeypatch.setenv("ARL_OPENALEX_API_KEY", "oa-key-999")
    monkeypatch.setenv("ARL_MODEL_PROVIDER", "gemini")
    monkeypatch.setenv("ARL_MODEL_API_KEY", "gem-secret-key")
    monkeypatch.setenv("ARL_ALLOW_PAID_MODEL_USAGE", "true")

    redacted = ARLSettings().to_redacted_dict()
    serialized = str(redacted)

    assert "supersecret" not in serialized
    assert "tok-12345" not in serialized
    assert "oa-key-999" not in serialized
    assert "gem-secret-key" not in serialized
    assert redacted["database"]["database_url"] == REDACTED_VALUE
    assert redacted["identity"]["api_token"] == REDACTED_VALUE
    assert redacted["connectors"]["openalex_api_key"] == REDACTED_VALUE
    assert redacted["model"]["api_key"] == REDACTED_VALUE
