"""Structured JSON logging and correlation context for ARL API and worker processes."""

from __future__ import annotations

import contextvars
import json
import logging
import re
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any, Literal, TextIO

from arl.config.settings import REDACTED_VALUE, redact_mapping

_CORRELATION_CTX: contextvars.ContextVar[dict[str, str] | None] = contextvars.ContextVar(
    "arl_correlation_ctx", default=None
)

_BEARER_RE = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-+/=]+")
_DSN_CRED_RE = re.compile(r"(?i)(postgres(?:ql)?(?:\+[a-z0-9_]+)?://)([^:@/\s]+):([^@/\s]+)@")
_KEY_VAL_SECRET_RE = re.compile(
    r"(?i)\b(api_key|api_token|secret|password|token)\s*([=:])\s*([^\s,;]+)"
)

_STANDARD_RECORD_ATTRS = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "module",
        "msecs",
        "message",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "thread",
        "threadName",
        "taskName",
    }
)


def redact_log_text(text: str) -> str:
    """Redact common credential patterns from free-form log strings."""
    masked = _BEARER_RE.sub(rf"\1 {REDACTED_VALUE}", text)
    masked = _DSN_CRED_RE.sub(rf"\1{REDACTED_VALUE}:{REDACTED_VALUE}@", masked)
    masked = _KEY_VAL_SECRET_RE.sub(rf"\1\2{REDACTED_VALUE}", masked)
    return masked


def get_correlation_context() -> dict[str, str]:
    """Return a copy of the active correlation context."""
    current = _CORRELATION_CTX.get()
    return dict(current) if current is not None else {}


@contextmanager
def bind_correlation_context(**fields: str | None) -> Iterator[None]:
    """Temporarily bind correlation identifiers (e.g. request_id, job_id, project_id)."""
    current = get_correlation_context()
    updated = dict(current)
    for key, value in fields.items():
        if value is not None:
            updated[key] = str(value)
    token = _CORRELATION_CTX.set(updated)
    try:
        yield
    finally:
        _CORRELATION_CTX.reset(token)


class JsonLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON with secret redaction."""

    def __init__(self, *, service_name: str = "arl") -> None:
        super().__init__()
        self._service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.fromtimestamp(record.created, tz=UTC).isoformat()
        payload: dict[str, Any] = {
            "timestamp": timestamp,
            "level": record.levelname,
            "logger": record.name,
            "service": self._service_name,
            "message": redact_log_text(record.getMessage()),
        }

        correlation = get_correlation_context()
        if correlation:
            payload["correlation"] = redact_mapping(correlation)

        extra: dict[str, Any] = {}
        for key, value in record.__dict__.items():
            if key not in _STANDARD_RECORD_ATTRS and not key.startswith("_"):
                extra[key] = value
        if extra:
            payload["context"] = redact_mapping(extra)

        if record.exc_info:
            payload["exception"] = redact_log_text(self.formatException(record.exc_info))

        return json.dumps(payload, default=str, ensure_ascii=False)


class ConsoleLogFormatter(logging.Formatter):
    """Human-readable local console formatter with secret redaction."""

    def __init__(self, *, service_name: str = "arl") -> None:
        super().__init__()
        self._service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.fromtimestamp(record.created, tz=UTC).strftime("%H:%M:%S")
        message = redact_log_text(record.getMessage())
        correlation = get_correlation_context()
        corr_str = ""
        if correlation:
            safe_corr = redact_mapping(correlation)
            corr_str = " " + " ".join(f"{k}={v}" for k, v in safe_corr.items())
        return (
            f"{timestamp} [{record.levelname}] "
            f"{self._service_name}.{record.name}: {message}{corr_str}"
        )


def configure_logging(
    *,
    level: str = "INFO",
    log_format: Literal["json", "console"] = "json",
    service_name: str = "arl",
    stream: TextIO | None = None,
) -> logging.Logger:
    """Configure root ARL logging for API or worker processes."""
    root_logger = logging.getLogger("arl")
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    root_logger.handlers.clear()
    root_logger.propagate = False

    handler = logging.StreamHandler(stream if stream is not None else sys.stdout)
    formatter: logging.Formatter = (
        ConsoleLogFormatter(service_name=service_name)
        if log_format == "console"
        else JsonLogFormatter(service_name=service_name)
    )
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    return root_logger
