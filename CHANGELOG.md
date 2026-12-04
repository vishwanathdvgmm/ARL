# Changelog

All notable documentation and product-specification changes are recorded here.

## [0.2.1] - 2026-12-04

### Added

- Canonical Apache-2.0 `LICENSE` file at repository root.

### Changed

- Recorded owner approval of the `v0.2.0` architecture for Phase 1 implementation (`roadmap.md`, `status-and-principles.md`, `documentation-audit-v0.2.0.md`, `README.md`).
- Recorded **Apache-2.0** as the approved project license (`status-and-principles.md`, `technology-stack.md`, `repository-structure.md`, `README.md`).
- Recorded **Alembic** as the approved database migration tool (`technology-stack.md`, `repository-structure.md`, `roadmap.md`, `README.md`).

### Not implemented

- No application source code, migrations, container images, model adapters, agents, or frontend have been implemented in this release.

## [0.2.0] - 2026-12-04

### Added

- Architecture consistency audit (`docs/00-governance/architecture-audit-v0.1.0.md`) and v0.2.0 validation audit (`docs/00-governance/documentation-audit-v0.2.0.md`).
- Target monorepo layout specification (`docs/03-technical-design/repository-structure.md`).
- Typed configuration contract with defaults, validation, and secret redaction (`docs/03-technical-design/configuration.md`).
- ARL-owned `ModelProvider` protocol, error taxonomy, and deterministic mock specification (`docs/03-technical-design/model-provider-contract.md`).
- Core infrastructure protocols (`JobQueue`, `ExecutionRunner`, `ArtifactStore`, `AuditLogger`) (`docs/03-technical-design/core-protocols.md`).

### Changed

- Aligned MVP literature connectors to OpenAlex, Crossref, and arXiv; moved Semantic Scholar to post-MVP (`requirements.md`, `vision-scope.md`, `source-connectors.md`, `roadmap.md`).
- Defined local single-user MVP identity profile and `autonomy_mode` / `ProjectBudget` / approval-to-resume contracts (`api-and-domain-contracts.md`, `lifecycle.md`, `components-and-boundaries.md`).
- Enforced dependency inversion (`APP -> DOMAIN <- INFRA`) in `components-and-boundaries.md`.
- Separated `ProjectLifecycleStatus` from `Job` and `ExperimentRun` statuses and added experiment iteration transitions (`lifecycle.md`, `api-and-domain-contracts.md`).
- Permitted worker-invoked local Docker `ExecutionRunner` adapter for MVP, documented Docker Desktop licensing considerations, kept `pgvector` optional, and deferred OpenTelemetry (`architecture-overview.md`, `local-development.md`, `roadmap.md`, `README.md`).

### Not implemented

- No application source code, migrations, container images, model adapters, agents, or frontend have been implemented in this release.

## [0.1.0] - 2026-12-04

### Added

- Initial ARL product vision and scope.
- Initial functional and non-functional requirements.
- Modular-monolith architecture direction.
- Technology evaluation and initial stack recommendations.
- Agent contracts and research lifecycle workflow.
- Research-source connector strategy.
- Security threat model and execution safety requirements.
- Test strategy, local development profile, and implementation roadmap.
- Initial Architecture Decision Records.
- AI coding-agent instructions.

### Not implemented

- No application source code, migrations, container images, model adapters, agents, or frontend have been implemented in this release.
