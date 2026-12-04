# Development Roadmap

## Phase 0 — Specification baseline & v0.2.0 refinement

**Status:** Approved for Phase 1 implementation (`0.1.0` foundational spec; `0.2.0` audit resolution; `0.2.1` license & migration tooling finalized)

Deliverables:

- Product vision and requirements.
- Architecture and technology baseline.
- Agent, lifecycle, data, and security contracts.
- Testing and deployment strategy.
- ADRs and coding-agent instructions.

Exit gate:

- Owner approved the `v0.2.0` specification, Apache-2.0 license, and Alembic migration tool (`v0.2.1`).

## Phase 1 — Repository skeleton and developer experience

Deliverables:

- Monorepo layout at repository root (`docs/03-technical-design/repository-structure.md`).
- Python backend package and `uv.lock` (after verifying PostgreSQL 18 / `pgvector` / `langgraph` compatibility).
- Next.js frontend skeleton.
- Typed configuration validation (`docs/03-technical-design/configuration.md`) and structured JSON logging.
- PostgreSQL connection and Alembic migration framework.
- Health/version endpoints.
- CI lint/type/test workflow.
- `ModelProvider` protocol and deterministic mock model provider (`docs/03-technical-design/model-provider-contract.md`).

Exit gate:

- Clean clone can be installed and tested without API credentials.

## Phase 2 — Project workspace and lifecycle

Deliverables:

- Local single-user `identity` profile (`ARL_AUTH_MODE=local_single_user`).
- `ResearchProject`, `Job`, and `AuditEvent` domain models.
- CRUD API.
- Database migrations and `JobQueue` (`SELECT ... FOR UPDATE SKIP LOCKED`) baseline.
- Basic web workspace.
- Lifecycle state transitions and audit events.

Exit gate:

- Project creation and retrieval persist across restart.

## Phase 3 — Literature intelligence

Deliverables:

- Connector protocol.
- OpenAlex, Crossref, arXiv adapters.
- Normalised paper schema.
- DOI deduplication.
- Search jobs, caching, throttling, and provenance.
- Evidence records.

Exit gate:

- Fixture-based connector tests pass; user can inspect sources and provenance.

## Phase 4 — Agent runtime and model gateway

Deliverables:

- ARL model-provider protocol adapters (mock + first configured real adapter).
- LangGraph workflow and `autonomy_mode` policy enforcement (`assisted`, `supervised_autonomous`, `bounded_autonomous`).
- Persisted state, human approval interrupts, and approval-to-resume job flow.
- Agent event/audit trail.

Exit gate:

- A literature workflow can pause, resume, and record its evidence.

## Phase 5 — Research planning and experimentation

Deliverables:

- Hypothesis and methodology entities.
- Experiment plan API/UI.
- `ExecutionRunner` protocol and fail-closed `NoOpRunner`.
- Worker-invoked local Docker runner adapter with resource limits and policy enforcement.
- Run metadata and `ArtifactStore` storage.

Exit gate:

- Approved sample experiment can run in isolation and be reproduced from recorded metadata.

## Phase 6 — Analysis, validation, and manuscript

Deliverables:

- Results analysis records.
- Validation checks.
- Claim-evidence links.
- Manuscript versions.
- Markdown and LaTeX export.
- Citation validation.

Exit gate:

- Draft manuscript claims and results link to evidence and experiment records.

## Phase 7 — Review and publication preparation

Deliverables:

- Reviewer agents.
- Revision workflow.
- Venue checklist.
- Submission package export.
- Human final approval.

Exit gate:

- End-to-end lifecycle demonstration passes with a sample research project.

## Phase 8 — Scale and scientific-domain expansion

Potential deliverables:

- Temporal for durable distributed workflows.
- Redis where justified.
- OpenTelemetry instrumentation and centralised telemetry.
- Multi-user roles and organisations.
- Dedicated remote execution runner daemon/pools and stronger isolation (e.g., gVisor).
- Additional scholarly and dataset connectors (Semantic Scholar, PubMed, IEEE, ACM).
- Domain plugins beyond AI/ML.

## Milestone discipline

Each phase is implemented as small vertical slices. Do not implement every agent before the first end-to-end workflow exists. Prefer a narrow but functioning pipeline over a broad set of disconnected stubs.
