"""Unit tests for the deterministic mock ModelProvider."""

from __future__ import annotations

import asyncio
from decimal import Decimal

import pytest

from arl.domain.models import (
    ModelCapabilities,
    ModelCapabilityError,
    ModelInvalidOutputError,
    ModelMessage,
    ModelRateLimitError,
    ModelRequest,
    ToolCall,
    ToolDefinition,
)
from arl.infrastructure.models import DeterministicMockModelProvider, MockRule


def test_mock_provider_deterministic_text_and_usage() -> None:
    provider = DeterministicMockModelProvider()
    request = ModelRequest(
        model_name="arl-mock-v1",
        messages=[
            ModelMessage(role="system", content="You are a concise assistant."),
            ModelMessage(role="user", content="Summarize the hypothesis."),
        ],
    )

    resp1 = asyncio.run(provider.generate(request))
    resp2 = asyncio.run(provider.generate(request))

    assert resp1 == resp2
    assert resp1.provider_id == "mock"
    assert resp1.finish_reason == "stop"
    assert resp1.usage.input_tokens is not None and resp1.usage.input_tokens > 0
    assert resp1.usage.output_tokens is not None and resp1.usage.output_tokens > 0
    assert resp1.usage.total_tokens == resp1.usage.input_tokens + resp1.usage.output_tokens
    assert resp1.usage.estimated_cost_usd == Decimal("0")


def test_mock_provider_tool_calls_and_structured_output() -> None:
    tool_call = ToolCall(id="call-1", name="search_papers", arguments={"query": "transformers"})
    provider = DeterministicMockModelProvider(
        rules={"literature": MockRule(content="", tool_calls=[tool_call])}
    )

    tool_req = ModelRequest(
        model_name="arl-mock-v1",
        messages=[ModelMessage(role="user", content="Find papers on transformers.")],
        tools=[ToolDefinition(name="search_papers", description="Search papers", json_schema={})],
        metadata={"agent_name": "literature"},
    )
    tool_resp = asyncio.run(provider.generate(tool_req))
    assert tool_resp.finish_reason == "tool_calls"
    assert tool_resp.message.tool_calls == [tool_call]

    schema_req = ModelRequest(
        model_name="arl-mock-v1",
        messages=[ModelMessage(role="user", content="Return structured summary.")],
        response_schema={
            "type": "object",
            "required": ["title", "count"],
            "properties": {"title": {"type": "string"}, "count": {"type": "integer"}},
        },
    )
    schema_resp = asyncio.run(provider.generate(schema_req))
    assert schema_resp.structured_output is not None
    assert isinstance(schema_resp.structured_output["title"], str)
    assert isinstance(schema_resp.structured_output["count"], int)


def test_mock_provider_error_handling() -> None:
    limited_caps = ModelCapabilities(
        model_name="tiny-mock",
        supports_tools=False,
        supports_structured_output=False,
        is_paid=False,
    )
    provider = DeterministicMockModelProvider(
        capabilities_by_model={"tiny-mock": limited_caps},
        rules={
            "bad-json": MockRule(structured_output={"wrong": "field"}),
            "rate-limit": MockRule(
                error=ModelRateLimitError("Too many requests", retry_after_seconds=5.0)
            ),
        },
    )

    with pytest.raises(ModelCapabilityError):
        asyncio.run(
            provider.generate(
                ModelRequest(
                    model_name="tiny-mock",
                    messages=[ModelMessage(role="user", content="Use tool")],
                    tools=[ToolDefinition(name="t", description="t", json_schema={})],
                )
            )
        )

    with pytest.raises(ModelCapabilityError):
        asyncio.run(
            provider.generate(
                ModelRequest(
                    model_name="tiny-mock",
                    messages=[ModelMessage(role="user", content="JSON")],
                    response_schema={"type": "object"},
                )
            )
        )

    with pytest.raises(ModelInvalidOutputError):
        asyncio.run(
            provider.generate(
                ModelRequest(
                    model_name="arl-mock-v1",
                    messages=[ModelMessage(role="user", content="Trigger bad-json")],
                    response_schema={"type": "object", "required": ["expected_key"]},
                )
            )
        )

    with pytest.raises(ModelRateLimitError) as exc_info:
        asyncio.run(
            provider.generate(
                ModelRequest(
                    model_name="arl-mock-v1",
                    messages=[ModelMessage(role="user", content="Trigger rate-limit")],
                )
            )
        )
    assert exc_info.value.retryable is True
    assert exc_info.value.retry_after_seconds == 5.0
