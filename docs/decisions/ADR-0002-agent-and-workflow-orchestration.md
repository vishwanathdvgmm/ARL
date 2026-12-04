# ADR-0002: LangGraph for Agent Graphs; Defer Temporal

- **Status:** Accepted baseline; Temporal deferred
- **Date:** 2026-12-04

## Context
ARL requires stateful multi-agent workflows, pause/resume, human approval, and persisted execution state. It also needs long-running jobs, but the first release must remain free and simple to operate locally.

## Decision
Use LangGraph for agent graph execution, state, checkpointing, and human-in-the-loop interrupts. Use a small PostgreSQL-backed job queue to dispatch workflow jobs in the MVP. Do not require Temporal or Redis in the first milestone.

## Rationale
LangGraph persistence and interrupt mechanisms align with agent state and approval workflows. A PostgreSQL job queue avoids introducing a second mandatory infrastructure service. Temporal remains a strong candidate for durable distributed workflow orchestration when ARL reaches multi-day, multi-worker, or complex recovery requirements.

## Consequences
- Agent graph state and application job state must have distinct responsibilities.
- Queue claiming, leasing, retries, and idempotency must be explicitly implemented and tested.
- Workflow code must be designed so a future Temporal adapter can own outer workflow lifecycle without changing domain contracts.

## Revisit when
- Jobs must survive complex distributed failure patterns.
- Workflow execution spans days/weeks with many external signals.
- Multiple worker pools require robust scheduling and recovery.
