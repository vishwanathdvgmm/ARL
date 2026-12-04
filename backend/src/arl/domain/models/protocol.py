"""ARL-owned ModelProvider protocol and normalized request/response types."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field, field_validator

_SECRET_METADATA_MARKERS = ("KEY", "TOKEN", "SECRET", "PASSWORD", "DATABASE_URL")


class ModelCapabilities(BaseModel):
    """Explicit capability declaration for a model."""

    model_config = ConfigDict(frozen=True)

    model_name: str = Field(min_length=1)
    supports_tools: bool
    supports_structured_output: bool
    supports_vision: bool = False
    supports_streaming: bool = False
    max_context_tokens: int | None = Field(default=None, ge=1)
    is_paid: bool = False


class ToolDefinition(BaseModel):
    """Normalized tool schema passed to a model provider."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1)
    description: str
    json_schema: dict[str, Any] = Field(default_factory=dict)


class ToolCall(BaseModel):
    """Normalized tool invocation emitted by a model."""

    model_config = ConfigDict(frozen=True)

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class ModelMessage(BaseModel):
    """Normalized chat message."""

    model_config = ConfigDict(frozen=True)

    role: Literal["system", "user", "assistant", "tool"]
    content: str
    tool_calls: list[ToolCall] = Field(default_factory=list)
    tool_call_id: str | None = None


class ModelRequest(BaseModel):
    """Normalized model generation request."""

    model_config = ConfigDict(frozen=True)

    model_name: str = Field(min_length=1)
    messages: list[ModelMessage] = Field(min_length=1)
    tools: list[ToolDefinition] = Field(default_factory=list)
    response_schema: dict[str, Any] | None = None
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, gt=0)
    timeout_seconds: float = Field(default=60.0, gt=0.0)
    metadata: dict[str, str] = Field(default_factory=dict)

    @field_validator("metadata")
    @classmethod
    def _reject_secret_metadata_keys(cls, value: dict[str, str]) -> dict[str, str]:
        for key in value:
            upper = key.upper()
            if any(marker in upper for marker in _SECRET_METADATA_MARKERS):
                raise ValueError(
                    f"ModelRequest.metadata must never contain secret key '{key}'."
                )
        return value


class ModelUsage(BaseModel):
    """Token and cost usage reported by a model call."""

    model_config = ConfigDict(frozen=True)

    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    total_tokens: int | None = Field(default=None, ge=0)
    estimated_cost_usd: Decimal | None = Field(default=None, ge=Decimal("0"))


class ModelResponse(BaseModel):
    """Normalized model generation response."""

    model_config = ConfigDict(frozen=True)

    provider_id: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    message: ModelMessage
    structured_output: dict[str, Any] | None = None
    finish_reason: Literal["stop", "tool_calls", "length", "content_filter", "error"]
    usage: ModelUsage
    latency_ms: int = Field(ge=0)
    raw_request_id: str | None = None


class ProviderHealth(BaseModel):
    """Health status for a model provider."""

    model_config = ConfigDict(frozen=True)

    provider_id: str = Field(min_length=1)
    healthy: bool
    detail: str | None = None


@runtime_checkable
class ModelProvider(Protocol):
    """ARL-owned provider-independent model interface (ADR-0003)."""

    @property
    def provider_id(self) -> str: ...

    def capabilities(self, model_name: str) -> ModelCapabilities: ...

    async def generate(self, request: ModelRequest) -> ModelResponse: ...

    async def health(self) -> ProviderHealth: ...
