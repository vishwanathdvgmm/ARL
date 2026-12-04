# ADR-0003: ARL-Owned Model Provider Interface

- **Status:** Accepted
- **Date:** 2026-12-04

## Context
ARL must support multiple hosted and local models without binding agent/domain code to one vendor SDK.

## Decision
Define an ARL-owned protocol for chat/generation calls, structured output, tool-call requests, model metadata, usage reporting, timeouts, and error mapping. Vendor SDKs are confined to adapter modules. A deterministic mock provider is mandatory. LiteLLM may be evaluated as an optional adapter or gateway.

## Consequences
- Provider feature differences must be represented explicitly.
- Capabilities must be queried or declared; do not assume all models support tools, JSON mode, images, or streaming.
- API keys are supplied through secret configuration, never agent state.
- Model calls must report provider/model identity and usage when available.
- Runtime use of Gemini is separate from the coding model selected in Antigravity.
