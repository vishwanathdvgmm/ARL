"""FastAPI application factory for AI Research Laboratory (ARL)."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.engine import Engine

from arl.api.routes.system import router as system_router
from arl.config import ApiSettings
from arl.infrastructure.db import create_db_engine_from_settings, create_session_factory
from arl.infrastructure.logging import bind_correlation_context, configure_logging


def create_app(
    settings: ApiSettings | None = None,
    *,
    engine: Engine | None = None,
) -> FastAPI:
    """Create and configure the ARL FastAPI application."""
    resolved_settings = settings or ApiSettings()

    configure_logging(
        level=resolved_settings.app.log_level,
        log_format=resolved_settings.app.log_format,
        service_name="arl-api",
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        owns_engine = False
        active_engine = engine
        if active_engine is None and resolved_settings.database.database_url is not None:
            active_engine = create_db_engine_from_settings(resolved_settings.database)
            owns_engine = True

        app.state.settings = resolved_settings
        app.state.engine = active_engine
        app.state.session_factory = (
            create_session_factory(active_engine) if active_engine is not None else None
        )
        try:
            yield
        finally:
            if owns_engine and active_engine is not None:
                active_engine.dispose()

    app = FastAPI(
        title="AI Research Laboratory (ARL) API",
        version=resolved_settings.app.app_version,
        description="Modular-monolith backend API for AI Research Laboratory.",
        lifespan=lifespan,
    )

    app.state.settings = resolved_settings
    app.state.engine = engine

    if resolved_settings.app.env in ("local", "test"):
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
            allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )

    @app.middleware("http")
    async def request_correlation_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        with bind_correlation_context(request_id=request_id):
            response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    app.include_router(system_router)
    return app
