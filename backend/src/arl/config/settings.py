"""Typed configuration groups, validation, and secret redaction for ARL."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from arl import __version__

REDACTED_VALUE = "***REDACTED***"
_SECRET_KEY_MARKERS = ("KEY", "TOKEN", "SECRET", "PASSWORD", "DATABASE_URL")


def _base_config() -> SettingsConfigDict:
    return SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
        populate_by_name=True,
    )


class AppSettings(BaseSettings):
    """Core application settings shared by API and worker processes."""

    model_config = _base_config()

    env: Literal["local", "test", "staging", "production"] = Field(
        default="local", validation_alias="ARL_ENV"
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", validation_alias="ARL_LOG_LEVEL"
    )
    log_format: Literal["json", "console"] = Field(
        default="json", validation_alias="ARL_LOG_FORMAT"
    )
    app_version: str = Field(
        default=__version__, validation_alias="ARL_APP_VERSION"
    )

    @model_validator(mode="after")
    def _validate_log_format(self) -> AppSettings:
        if self.log_format == "console" and self.env != "local":
            raise ValueError("ARL_LOG_FORMAT=console is permitted only when ARL_ENV=local.")
        return self


class DatabaseSettings(BaseSettings):
    """PostgreSQL database settings for API and worker processes."""

    model_config = _base_config()

    database_url: SecretStr | None = Field(
        default=None, validation_alias="ARL_DATABASE_URL"
    )
    pool_size: int = Field(default=5, ge=1, validation_alias="ARL_DB_POOL_SIZE")
    pgvector_enabled: bool = Field(
        default=False, validation_alias="ARL_PGVECTOR_ENABLED"
    )

    @field_validator("database_url")
    @classmethod
    def _validate_postgres_dsn(cls, value: SecretStr | None) -> SecretStr | None:
        if value is None:
            return None
        raw = value.get_secret_value().strip()
        allowed_prefixes = ("postgresql://", "postgres://", "postgresql+")
        if not raw.startswith(allowed_prefixes) or "://" not in raw:
            raise ValueError("ARL_DATABASE_URL must be a valid PostgreSQL connection URI.")
        return value


class IdentitySettings(BaseSettings):
    """Local single-user or token identity settings for the API process."""

    model_config = _base_config()

    auth_mode: Literal["local_single_user", "token"] = Field(
        default="local_single_user", validation_alias="ARL_AUTH_MODE"
    )
    local_user_id: UUID = Field(
        default=UUID("00000000-0000-0000-0000-000000000001"),
        validation_alias="ARL_LOCAL_USER_ID",
    )
    local_user_email: str = Field(
        default="researcher@local.arl", validation_alias="ARL_LOCAL_USER_EMAIL"
    )
    api_token: SecretStr | None = Field(
        default=None, validation_alias="ARL_API_TOKEN"
    )

    @model_validator(mode="after")
    def _validate_auth_mode(self) -> IdentitySettings:
        if self.auth_mode == "token" and (
            self.api_token is None or not self.api_token.get_secret_value().strip()
        ):
            raise ValueError("ARL_API_TOKEN is required when ARL_AUTH_MODE=token.")
        return self


class StorageSettings(BaseSettings):
    """Artifact storage settings for API and worker processes."""

    model_config = _base_config()

    artifact_backend: Literal["filesystem", "s3"] = Field(
        default="filesystem", validation_alias="ARL_ARTIFACT_BACKEND"
    )
    artifact_root: Path = Field(
        default=Path("./data/artifacts"), validation_alias="ARL_ARTIFACT_ROOT"
    )


class ModelSettings(BaseSettings):
    """Model provider settings for API diagnostics and worker inference."""

    model_config = _base_config()

    provider: Literal["mock", "openai_compatible", "gemini"] = Field(
        default="mock", validation_alias="ARL_MODEL_PROVIDER"
    )
    model_name: str = Field(default="arl-mock-v1", validation_alias="ARL_MODEL_NAME")
    base_url: AnyHttpUrl | None = Field(
        default=None, validation_alias="ARL_MODEL_BASE_URL"
    )
    api_key: SecretStr | None = Field(
        default=None, validation_alias="ARL_MODEL_API_KEY"
    )
    timeout_seconds: float = Field(
        default=60.0, gt=0.0, validation_alias="ARL_MODEL_TIMEOUT_SECONDS"
    )
    allow_paid_model_usage: bool = Field(
        default=False, validation_alias="ARL_ALLOW_PAID_MODEL_USAGE"
    )

    @model_validator(mode="after")
    def _validate_provider_requirements(self) -> ModelSettings:
        if self.provider == "openai_compatible" and self.base_url is None:
            raise ValueError(
                "ARL_MODEL_BASE_URL is required when ARL_MODEL_PROVIDER=openai_compatible."
            )
        if self.provider == "gemini":
            if self.api_key is None or not self.api_key.get_secret_value().strip():
                raise ValueError(
                    "ARL_MODEL_API_KEY is required when ARL_MODEL_PROVIDER=gemini."
                )
            if not self.allow_paid_model_usage:
                raise ValueError(
                    "ARL_ALLOW_PAID_MODEL_USAGE=true is required for hosted provider 'gemini'."
                )
        return self


class ConnectorSettings(BaseSettings):
    """Literature connector settings for the worker process."""

    model_config = _base_config()

    connectors_enabled: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["openalex", "crossref", "arxiv"],
        validation_alias="ARL_CONNECTORS_ENABLED",
    )
    user_agent: str = Field(
        default=f"ARL/{__version__} (mailto:unset)",
        validation_alias="ARL_CONNECTOR_USER_AGENT",
    )
    openalex_api_key: SecretStr | None = Field(
        default=None, validation_alias="ARL_OPENALEX_API_KEY"
    )
    timeout_seconds: float = Field(
        default=15.0, gt=0.0, validation_alias="ARL_CONNECTOR_TIMEOUT_SECONDS"
    )

    @field_validator("connectors_enabled", mode="before")
    @classmethod
    def _parse_connectors(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                import json

                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            return [part.strip() for part in stripped.split(",") if part.strip()]
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        raise ValueError("ARL_CONNECTORS_ENABLED must be a list or comma-separated string.")


class WorkerSettings(BaseSettings):
    """Job queue worker settings."""

    model_config = _base_config()

    poll_interval_seconds: float = Field(
        default=2.0, gt=0.0, validation_alias="ARL_WORKER_POLL_INTERVAL_SECONDS"
    )
    lease_seconds: int = Field(
        default=300, ge=1, validation_alias="ARL_WORKER_LEASE_SECONDS"
    )
    max_concurrency: int = Field(
        default=2, ge=1, validation_alias="ARL_WORKER_MAX_CONCURRENCY"
    )


class RunnerSettings(BaseSettings):
    """Execution runner settings for worker/runner processes."""

    model_config = _base_config()

    enabled: bool = Field(default=False, validation_alias="ARL_RUNNER_ENABLED")
    backend: Literal["noop", "docker"] = Field(
        default="noop", validation_alias="ARL_RUNNER_BACKEND"
    )
    default_timeout_seconds: int = Field(
        default=300, ge=1, validation_alias="ARL_RUNNER_DEFAULT_TIMEOUT_SECONDS"
    )
    default_memory_mb: int = Field(
        default=2048, ge=1, validation_alias="ARL_RUNNER_DEFAULT_MEMORY_MB"
    )
    default_cpus: float = Field(
        default=2.0, gt=0.0, validation_alias="ARL_RUNNER_DEFAULT_CPUS"
    )
    network_enabled: bool = Field(
        default=False, validation_alias="ARL_RUNNER_NETWORK_ENABLED"
    )

    @model_validator(mode="after")
    def _validate_runner_backend(self) -> RunnerSettings:
        if self.enabled and self.backend == "noop":
            raise ValueError(
                "ARL_RUNNER_BACKEND cannot be 'noop' when ARL_RUNNER_ENABLED=true."
            )
        if not self.enabled and self.backend != "noop":
            raise ValueError(
                "ARL_RUNNER_BACKEND must be 'noop' when ARL_RUNNER_ENABLED=false."
            )
        return self


class FrontendSettings(BaseSettings):
    """Frontend public configuration settings."""

    model_config = _base_config()

    api_base_url: str = Field(
        default="http://localhost:8000",
        validation_alias="NEXT_PUBLIC_ARL_API_BASE_URL",
    )


class ApiSettings:
    """Scoped settings bundle for the FastAPI process."""

    def __init__(
        self,
        *,
        app: AppSettings | None = None,
        database: DatabaseSettings | None = None,
        identity: IdentitySettings | None = None,
        storage: StorageSettings | None = None,
        model: ModelSettings | None = None,
        require_database: bool = False,
    ) -> None:
        self.app = app or AppSettings()
        self.database = database or DatabaseSettings()
        self.identity = identity or IdentitySettings()
        self.storage = storage or StorageSettings()
        self.model = model or ModelSettings()
        if require_database and self.app.env != "test" and self.database.database_url is None:
            raise ValueError("ARL_DATABASE_URL is required outside unit tests.")


class WorkerProcessSettings:
    """Scoped settings bundle for the background worker process."""

    def __init__(
        self,
        *,
        app: AppSettings | None = None,
        database: DatabaseSettings | None = None,
        storage: StorageSettings | None = None,
        model: ModelSettings | None = None,
        connectors: ConnectorSettings | None = None,
        worker: WorkerSettings | None = None,
        runner: RunnerSettings | None = None,
        require_database: bool = False,
    ) -> None:
        self.app = app or AppSettings()
        self.database = database or DatabaseSettings()
        self.storage = storage or StorageSettings()
        self.model = model or ModelSettings()
        self.connectors = connectors or ConnectorSettings()
        self.worker = worker or WorkerSettings()
        self.runner = runner or RunnerSettings()
        if require_database and self.app.env != "test" and self.database.database_url is None:
            raise ValueError("ARL_DATABASE_URL is required outside unit tests.")


class ARLSettings:
    """Complete ARL settings bundle across all process groups."""

    def __init__(self, *, require_database: bool = False) -> None:
        self.app = AppSettings()
        self.database = DatabaseSettings()
        self.identity = IdentitySettings()
        self.storage = StorageSettings()
        self.model = ModelSettings()
        self.connectors = ConnectorSettings()
        self.worker = WorkerSettings()
        self.runner = RunnerSettings()
        self.frontend = FrontendSettings()
        if require_database and self.app.env != "test" and self.database.database_url is None:
            raise ValueError("ARL_DATABASE_URL is required outside unit tests.")

    def to_redacted_dict(self) -> dict[str, Any]:
        """Return a diagnostic dictionary with all secret values masked."""
        return redact_mapping(
            {
                "app": self.app.model_dump(),
                "database": self.database.model_dump(),
                "identity": self.identity.model_dump(),
                "storage": self.storage.model_dump(),
                "model": self.model.model_dump(),
                "connectors": self.connectors.model_dump(),
                "worker": self.worker.model_dump(),
                "runner": self.runner.model_dump(),
                "frontend": self.frontend.model_dump(),
            }
        )


def is_secret_key(key: str) -> bool:
    """Return True if a field or environment variable name indicates a secret."""
    upper = key.upper()
    return any(marker in upper for marker in _SECRET_KEY_MARKERS)


def redact_value(key: str, value: Any) -> Any:
    """Mask SecretStr instances or values under secret-named keys."""
    if isinstance(value, SecretStr):
        return REDACTED_VALUE
    if is_secret_key(key) and value is not None:
        return REDACTED_VALUE
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, AnyHttpUrl):
        return str(value)
    return value


def redact_mapping(data: dict[str, Any]) -> dict[str, Any]:
    """Recursively redact secret values from a dictionary."""
    redacted: dict[str, Any] = {}
    for key, value in data.items():
        if isinstance(value, dict):
            redacted[key] = redact_mapping(value)
        elif isinstance(value, list):
            redacted[key] = [
                redact_mapping(item) if isinstance(item, dict) else redact_value(key, item)
                for item in value
            ]
        else:
            redacted[key] = redact_value(key, value)
    return redacted
