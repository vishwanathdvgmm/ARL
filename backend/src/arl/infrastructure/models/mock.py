"""Deterministic in-process mock ModelProvider for tests and local credential-free operation."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from arl.domain.models import (
    ModelCapabilities,
    ModelCapabilityError,
    ModelInvalidOutputError,
    ModelMessage,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    ProviderHealth,
    ToolCall,
)


@dataclass(frozen=True)
class MockRule:
    """Configurable deterministic response rule for tests."""

    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    structured_output: dict[str, Any] | None = None
    error: Exception | None = None


def _request_fingerprint(request: ModelRequest) -> str:
    canonical = json.dumps(
        {
            "model_name": request.model_name,
            "messages": [m.model_dump(mode="json") for m in request.messages],
            "tools": [t.model_dump(mode="json") for t in request.tools],
            "response_schema": request.response_schema,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _validate_against_schema(
    data: dict[str, Any], schema: dict[str, Any]
) -> None:
    """Validate required fields and basic top-level JSON schema property types."""
    required = schema.get("required", [])
    if isinstance(required, list):
        for key in required:
            if key not in data:
                raise ModelInvalidOutputError(
                    f"Structured output missing required key '{key}'."
                )
    properties = schema.get("properties", {})
    if isinstance(properties, dict):
        type_map: dict[str, type[Any] | tuple[type[Any], ...]] = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
        }
        for prop_name, prop_spec in properties.items():
            if prop_name not in data or not isinstance(prop_spec, dict):
                continue
            expected_type = prop_spec.get("type")
            if isinstance(expected_type, str) and expected_type in type_map:
                value = data[prop_name]
                if expected_type == "integer" and isinstance(value, bool):
                    raise ModelInvalidOutputError(
                        f"Property '{prop_name}' expected integer, got bool."
                    )
                if not isinstance(value, type_map[expected_type]):
                    raise ModelInvalidOutputError(
                        f"Property '{prop_name}' expected {expected_type}."
                    )


def _synthesize_structured_output(
    schema: dict[str, Any], fingerprint: str
) -> dict[str, Any]:
    """Deterministically construct a minimal valid dict matching schema properties."""
    properties = schema.get("properties", {})
    result: dict[str, Any] = {}
    if isinstance(properties, dict):
        for prop_name, prop_spec in properties.items():
            if not isinstance(prop_spec, dict):
                result[prop_name] = f"mock-{fingerprint[:8]}"
                continue
            prop_type = prop_spec.get("type", "string")
            if prop_type == "string":
                result[prop_name] = f"mock-{prop_name}-{fingerprint[:8]}"
            elif prop_type == "integer":
                result[prop_name] = int(fingerprint[:4], 16) % 100
            elif prop_type == "number":
                result[prop_name] = float(int(fingerprint[:4], 16) % 100) / 10.0
            elif prop_type == "boolean":
                result[prop_name] = (int(fingerprint[0], 16) % 2) == 0
            elif prop_type == "array":
                result[prop_name] = []
            elif prop_type == "object":
                result[prop_name] = {}
            else:
                result[prop_name] = f"mock-{fingerprint[:8]}"
    return result


class DeterministicMockModelProvider:
    """In-process deterministic ModelProvider implementation (ADR-0003, ADR-0004)."""

    def __init__(
        self,
        *,
        rules: dict[str, MockRule] | None = None,
        capabilities_by_model: dict[str, ModelCapabilities] | None = None,
    ) -> None:
        self._rules: dict[str, MockRule] = dict(rules) if rules else {}
        self._capabilities_by_model: dict[str, ModelCapabilities] = (
            dict(capabilities_by_model) if capabilities_by_model else {}
        )

    @property
    def provider_id(self) -> str:
        return "mock"

    def capabilities(self, model_name: str) -> ModelCapabilities:
        if model_name in self._capabilities_by_model:
            return self._capabilities_by_model[model_name]
        return ModelCapabilities(
            model_name=model_name,
            supports_tools=True,
            supports_structured_output=True,
            supports_vision=False,
            supports_streaming=False,
            max_context_tokens=128000,
            is_paid=False,
        )

    async def health(self) -> ProviderHealth:
        return ProviderHealth(
            provider_id=self.provider_id,
            healthy=True,
            detail="Deterministic in-process mock provider ready.",
        )

    async def generate(self, request: ModelRequest) -> ModelResponse:
        caps = self.capabilities(request.model_name)
        if request.tools and not caps.supports_tools:
            raise ModelCapabilityError(
                f"Model '{request.model_name}' does not support tool calls."
            )
        if request.response_schema is not None and not caps.supports_structured_output:
            raise ModelCapabilityError(
                f"Model '{request.model_name}' does not support structured output."
            )

        fingerprint = _request_fingerprint(request)
        rule = self._match_rule(request)
        if rule is not None and rule.error is not None:
            raise rule.error

        input_tokens = max(1, sum(len(m.content.split()) for m in request.messages) * 2)

        if rule is not None and rule.tool_calls:
            message = ModelMessage(
                role="assistant",
                content=rule.content,
                tool_calls=list(rule.tool_calls),
            )
            output_tokens = max(1, len(rule.tool_calls) * 8)
            return ModelResponse(
                provider_id=self.provider_id,
                model_name=request.model_name,
                message=message,
                structured_output=None,
                finish_reason="tool_calls",
                usage=ModelUsage(
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=input_tokens + output_tokens,
                    estimated_cost_usd=Decimal("0"),
                ),
                latency_ms=0,
                raw_request_id=f"mock-{fingerprint[:16]}",
            )

        structured_output: dict[str, Any] | None = None
        if request.response_schema is not None:
            if rule is not None and rule.structured_output is not None:
                structured_output = dict(rule.structured_output)
            else:
                structured_output = _synthesize_structured_output(
                    request.response_schema, fingerprint
                )
            _validate_against_schema(structured_output, request.response_schema)
            content = (
                rule.content
                if rule is not None and rule.content
                else json.dumps(structured_output, sort_keys=True)
            )
        else:
            last_user = next(
                (m.content for m in reversed(request.messages) if m.role == "user"),
                request.messages[-1].content,
            )
            content = (
                rule.content
                if rule is not None and rule.content
                else f"[mock:{request.model_name}:{fingerprint[:8]}] {last_user}"
            )

        output_tokens = max(1, len(content.split()) * 2)
        return ModelResponse(
            provider_id=self.provider_id,
            model_name=request.model_name,
            message=ModelMessage(role="assistant", content=content),
            structured_output=structured_output,
            finish_reason="stop",
            usage=ModelUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=input_tokens + output_tokens,
                estimated_cost_usd=Decimal("0"),
            ),
            latency_ms=0,
            raw_request_id=f"mock-{fingerprint[:16]}",
        )

    def _match_rule(self, request: ModelRequest) -> MockRule | None:
        agent_key = request.metadata.get("agent_name")
        if agent_key and agent_key in self._rules:
            return self._rules[agent_key]
        joined = "\n".join(m.content for m in request.messages)
        for pattern, rule in self._rules.items():
            if pattern in joined:
                return rule
        return None
