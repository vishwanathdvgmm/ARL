"""Typed Pydantic response schemas for system endpoints."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


class DatabaseStatus(BaseModel):
    """Database readiness status payload."""

    model_config = ConfigDict(frozen=True)

    ready: bool
    detail: str


class HealthResponse(BaseModel):
    """Liveness response contract for GET /health."""

    model_config = ConfigDict(frozen=True)

    status: Literal["ok"]
    liveness: Literal["ok"]


class ReadyResponse(BaseModel):
    """Readiness response contract for GET /ready."""

    model_config = ConfigDict(frozen=True)

    status: Literal["ready", "unready"]
    readiness: Literal["ready", "unready"]
    database: DatabaseStatus


class VersionResponse(BaseModel):
    """Version metadata response contract for GET /api/v1/version."""

    model_config = ConfigDict(frozen=True)

    name: str
    version: str
    environment: str
    model_provider: str
