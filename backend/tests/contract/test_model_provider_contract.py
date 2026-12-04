"""Contract tests for the ARL ModelProvider protocol and edge cases."""

from __future__ import annotations

import asyncio

import pytest
from pydantic import ValidationError

from arl.domain.models import (
    ModelAuthenticationError,
    ModelBudgetExceededError,
    ModelCapabilityError,
    ModelInvalidOutputError,
    ModelMessage,
    ModelProvider,
    ModelProviderUnavailableError,
    ModelRateLimitError,
    ModelRequest,
    ModelTimeoutError,
)
from arl.infrastructure.models import DeterministicMockModelProvider


def test_mock_provider_implements_protocol_and_health() -> None:
    provider = DeterministicMockModelProvider()
    assert isinstance(provider, ModelProvider)
    assert provider.provider_id == "mock"

    caps = provider.capabilities("arl-mock-v1")
    assert caps.supports_tools is True
    assert caps.supports_structured_output is True
    assert caps.is_paid is False

    health = asyncio.run(provider.health())
    assert health.provider_id == "mock"
    assert health.healthy is True


def test_model_request_contract_edge_cases() -> None:
    with pytest.raises(ValidationError):
        ModelRequest(model_name="arl-mock-v1", messages=[])

    with pytest.raises(ValidationError):
        ModelRequest(
            model_name="arl-mock-v1",
            messages=[ModelMessage(role="user", content="hi")],
            temperature=3.0,
        )

    with pytest.raises(ValidationError, match="secret key"):
        ModelRequest(
            model_name="arl-mock-v1",
            messages=[ModelMessage(role="user", content="hi")],
            metadata={"api_key": "should-never-be-here"},
        )


def test_error_taxonomy_retryability_contract() -> None:
    assert ModelAuthenticationError("auth").retryable is False
    assert ModelCapabilityError("cap").retryable is False
    assert ModelInvalidOutputError("invalid").retryable is False
    assert ModelBudgetExceededError("budget").retryable is False
    assert ModelRateLimitError("rate").retryable is True
    assert ModelTimeoutError("timeout").retryable is True
    assert ModelProviderUnavailableError("down").retryable is True
