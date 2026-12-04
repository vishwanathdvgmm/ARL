"""System liveness, readiness, and version endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.engine import Engine

from arl.api.deps import get_api_settings, get_db_engine
from arl.api.schemas import DatabaseStatus, HealthResponse, ReadyResponse, VersionResponse
from arl.config import ApiSettings
from arl.infrastructure.db import check_database_readiness

router = APIRouter(tags=["system"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Application process liveness",
)
def get_health() -> HealthResponse:
    """Report API process liveness without opening a database connection."""
    return HealthResponse(status="ok", liveness="ok")


@router.get(
    "/ready",
    response_model=ReadyResponse,
    summary="Application and database readiness",
)
def get_ready(
    response: Response,
    engine: Annotated[Engine | None, Depends(get_db_engine)],
) -> ReadyResponse:
    """Report application readiness by checking PostgreSQL connectivity."""
    if engine is None:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadyResponse(
            status="unready",
            readiness="unready",
            database=DatabaseStatus(
                ready=False,
                detail="Database engine is not configured.",
            ),
        )

    db_health = check_database_readiness(engine)
    if not db_health.ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadyResponse(
            status="unready",
            readiness="unready",
            database=DatabaseStatus(ready=False, detail=db_health.detail),
        )

    return ReadyResponse(
        status="ready",
        readiness="ready",
        database=DatabaseStatus(ready=True, detail=db_health.detail),
    )


@router.get(
    "/api/v1/version",
    response_model=VersionResponse,
    summary="API version and runtime profile metadata",
)
def get_version(
    settings: Annotated[ApiSettings, Depends(get_api_settings)],
) -> VersionResponse:
    """Return non-secret application version and environment metadata."""
    return VersionResponse(
        name="arl-api",
        version=settings.app.app_version,
        environment=settings.app.env,
        model_provider=settings.model.provider,
    )
