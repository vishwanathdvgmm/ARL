# ARL Model Provider Contract

**Document status:** Approved baseline (`ADR-0003`)  
**Version:** 0.2.0  
**Last updated:** 2026-12-04

## Purpose

All runtime model interactions must pass through the ARL-owned `ModelProvider` protocol defined in `arl.domain.models` (`FR-020`, `ADR-0003`). Agent and application code must never import or instantiate vendor SDKs directly.

## Protocol Interface

```python
class ModelProvider(Protocol):
    @property
    def provider_id(self) -> str: ...

    def capabilities(self, model_name: str) -> ModelCapabilities: ...

    async def generate(self, request: ModelRequest) -> ModelResponse: ...

    async def health(self) -> ProviderHealth: ...
```

## Normalized Data Structures

### `ModelCapabilities`
- `model_name`: `str`
- `supports_tools`: `bool`
- `supports_structured_output`: `bool`
- `supports_vision`: `bool`
- `supports_streaming`: `bool`
- `max_context_tokens`: `int | None`
- `is_paid`: `bool` (used to enforce `ARL_ALLOW_PAID_MODEL_USAGE` and cost disclosure)

### `ModelMessage` & `ToolCall`
- `ModelMessage`: `role` (`system | user | assistant | tool`), `content` (`str`), `tool_calls` (`list[ToolCall]`), `tool_call_id` (`str | None`)
- `ToolDefinition`: `name` (`str`), `description` (`str`), `json_schema` (`dict[str, Any]`)
- `ToolCall`: `id` (`str`), `name` (`str`), `arguments` (`dict[str, Any]`)

### `ModelRequest`
- `model_name`: `str`
- `messages`: `list[ModelMessage]`
- `tools`: `list[ToolDefinition]` (optional)
- `response_schema`: `dict[str, Any] | None` (optional JSON Schema for structured output)
- `temperature`: `float` (default `0.0` for deterministic/reproducible workflows where supported)
- `max_tokens`: `int | None`
- `timeout_seconds`: `float`
- `metadata`: `dict[str, str]` (e.g., `project_id`, `job_id`, `agent_name` — **must never contain secrets**)

### `ModelUsage`
- `input_tokens`: `int | None`
- `output_tokens`: `int | None`
- `total_tokens`: `int | None`
- `estimated_cost_usd`: `Decimal | None`

### `ModelResponse`
- `provider_id`: `str`
- `model_name`: `str`
- `message`: `ModelMessage`
- `structured_output`: `dict[str, Any] | None` (populated and schema-validated when `response_schema` is requested)
- `finish_reason`: `stop | tool_calls | length | content_filter | error`
- `usage`: `ModelUsage`
- `latency_ms`: `int`
- `raw_request_id`: `str | None`

## Error Taxonomy

All adapter-specific exceptions must be mapped to a closed set of ARL domain errors:

- `ModelAuthenticationError` (non-retryable; missing/invalid credentials)
- `ModelRateLimitError` (retryable with `retry_after_seconds` when provided)
- `ModelTimeoutError` (retryable within job policy)
- `ModelCapabilityError` (non-retryable; e.g., requesting `response_schema` or `tools` on a model whose `ModelCapabilities` declares `false`)
- `ModelInvalidOutputError` (schema validation failure on structured output)
- `ModelProviderUnavailableError` (retryable; network or upstream 5xx)
- `ModelBudgetExceededError` (non-retryable; project or cost policy block)

## Deterministic Mock Provider (`mock`)

Required for Phase 1, offline CI (`NFR-009`), and credential-free local operation (`FR-021`, `ADR-0004`):

1. **Zero network/key requirement:** Runs entirely in-process.
2. **Deterministic mapping:** Given identical `(model_name, messages, tools, response_schema)`, returns identical `ModelResponse` content, `tool_calls`, or `structured_output`.
3. **Fixture & rule support:** Supports a configurable response registry for tests (by prompt/agent tag or sequence) and a default deterministic fallback when no fixture is registered.
4. **Usage reporting:** Reports deterministic synthetic token counts and `estimated_cost_usd = 0`.
5. **Capability declaration:** Declares `supports_tools=True`, `supports_structured_output=True`, `is_paid=False`.
