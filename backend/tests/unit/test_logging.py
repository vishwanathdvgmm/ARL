"""Unit tests for ARL structured JSON logging and secret redaction."""

from __future__ import annotations

import io
import json
import logging

from arl.config import REDACTED_VALUE
from arl.infrastructure.logging import bind_correlation_context, configure_logging


def test_json_logging_structure_and_correlation() -> None:
    stream = io.StringIO()
    logger = configure_logging(
        level="INFO", log_format="json", service_name="arl-api", stream=stream
    )
    child = logging.getLogger("arl.api.health")

    with bind_correlation_context(request_id="req-123", project_id="proj-456"):
        child.info("Health check completed", extra={"status": "ok"})

    assert logger.name == "arl"
    line = stream.getvalue().strip()
    payload = json.loads(line)

    assert "timestamp" in payload
    assert payload["level"] == "INFO"
    assert payload["logger"] == "arl.api.health"
    assert payload["service"] == "arl-api"
    assert payload["message"] == "Health check completed"
    assert payload["correlation"] == {"request_id": "req-123", "project_id": "proj-456"}
    assert payload["context"] == {"status": "ok"}


def test_logging_redacts_secrets_in_messages_and_context() -> None:
    stream = io.StringIO()
    configure_logging(level="DEBUG", log_format="json", service_name="arl-worker", stream=stream)
    worker_log = logging.getLogger("arl.worker.runner")

    worker_log.warning(
        "Connecting to postgresql+psycopg://arl:topsecret@db:5432/arl "
        "with Bearer abc.def.ghi and api_key=sk-12345",
        extra={"api_key": "sk-extra-secret", "job_id": "job-1"},
    )

    raw = stream.getvalue().strip()
    assert "topsecret" not in raw
    assert "abc.def.ghi" not in raw
    assert "sk-12345" not in raw
    assert "sk-extra-secret" not in raw

    payload = json.loads(raw)
    assert payload["context"]["api_key"] == REDACTED_VALUE
    assert payload["context"]["job_id"] == "job-1"


def test_console_logging_format() -> None:
    stream = io.StringIO()
    configure_logging(level="INFO", log_format="console", service_name="arl-api", stream=stream)
    log = logging.getLogger("arl.api")

    with bind_correlation_context(request_id="req-9"):
        log.info("Started local server")

    output = stream.getvalue().strip()
    assert "[INFO] arl-api.arl.api: Started local server" in output
    assert "request_id=req-9" in output
