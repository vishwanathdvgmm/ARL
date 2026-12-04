# ADR-0001: Modular Monolith with Separate Worker and Runner

- **Status:** Accepted baseline
- **Date:** 2026-12-04

## Context
ARL is an early-stage open-source project with a zero-budget requirement. A microservice-first architecture would add deployment, networking, and operational overhead before scale demands it.

## Decision
Start with a modular monolith for the API/domain/application layers, a separately run worker process for long-running jobs, and a separately controlled execution runner for generated code.

## Consequences
Positive:
- Simple local development.
- Clear domain boundaries.
- Easier transactional consistency.
- Future service extraction remains possible.

Negative:
- Module boundaries require discipline.
- Worker and API share release lifecycle initially.
- Scaling each module independently is limited until extraction.

## Revisit when
- Independent scaling is required.
- A component has distinct security or deployment requirements.
- Team ownership or release cadence requires service separation.
