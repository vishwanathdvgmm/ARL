# ADR-0004: Free-First Local Development

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

The owner requires an open-source project with a zero infrastructure budget.

## Decision

The core application must be testable and demonstrable without paid services or paid API credentials. Use local PostgreSQL, local artifact storage, a deterministic mock model provider, and fixture-based source connectors in CI. Local model inference and external provider APIs are optional.

## Consequences

- Free tiers are not treated as guaranteed production capacity.
- External APIs may impose quotas, registration, rate limits, or terms.
- No paid hosted database, hosted workflow engine, or hosted vector DB is mandatory.
- The system must clearly disclose when a configured provider may incur charges.
- Full autonomous research may be constrained by model quality, local hardware, and external API quotas.
