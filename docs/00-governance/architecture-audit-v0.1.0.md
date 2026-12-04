# Architecture and Documentation Consistency Audit — v0.1.0

**Audit date:** 2026-12-04  
**Auditor role:** Principal Software Architect  
**Baseline audited:** Documentation release `0.1.0` (`RELEASE_MANIFEST.json`, `AGENTS.md`, `README.md`, `docs/` including `ADR-0001` through `ADR-0005`)  
**Audit status:** Completed — awaiting human review and approval before any documentation or implementation changes.

---

## 1. Executive Summary

The AI Research Laboratory (ARL) `0.1.0` documentation establishes a coherent, disciplined, and security-conscious foundational specification. The core architectural choices—a Python/FastAPI modular monolith with a separate worker and isolated execution runner (`ADR-0001`), LangGraph + PostgreSQL job queue deferring Temporal/Redis (`ADR-0002`), an ARL-owned model provider protocol (`ADR-0003`), a free-first local development model (`ADR-0004`), and fail-closed containerised execution (`ADR-0005`)—are well aligned with the project's zero-budget, local-first, and scientific-integrity goals.

However, the audit identified **several cross-document contradictions**, **missing technical interface contracts**, and **operational/security ambiguities** that should be resolved before implementation advances beyond Phase 1 (and in a few cases, before Phase 1 scaffolding begins). None of these invalidate the accepted ADRs, but they require targeted specification updates and human decisions.

---

## 2. Verification Against Audit Objectives

### 2.1 Vision & Technical Architecture Alignment

- The 11-stage research lifecycle (`docs/01-project-vision/vision-scope.md`, `docs/05-research-workflows/lifecycle.md`), 12 backend domain modules (`docs/02-system-architecture/components-and-boundaries.md`), and 8-phase roadmap (`docs/10-development-roadmap/roadmap.md`) align conceptually.
- Scientific integrity principles (evidence-backed claims, immutable run records, human approval gates, non-fabrication of citations/results) are consistently reinforced across `README.md`, `AGENTS.md`, `status-and-principles.md`, `agent-contracts.md`, and `threat-model.md`.

### 2.2 Technology Compatibility & Free, Local-First Appropriateness

- **Python 3.12 + `uv` + FastAPI + Pydantic:** Well-suited, free, cross-platform, and appropriate for AI/ML orchestration.
- **Next.js + TypeScript + Node.js LTS:** Appropriate for the web client, though it introduces a second runtime for local developers; keeping the initial frontend thin is advisable.
- **PostgreSQL 18 + optional `pgvector`:** Free and local-first. However, PostgreSQL 18 is recent enough that `pgvector` and `langgraph-checkpoint-postgres` compatibility/wheels on both Linux and Windows must be verified before locking versions. Keeping `pgvector` optional for MVP avoids native Windows extension friction.
- **LangGraph + PostgreSQL job queue:** Appropriate for avoiding Redis/Temporal in MVP. Requires careful implementation of job leasing, heartbeats, retries, and idempotency (`ADR-0002`).
- **Docker Linux containers (Docker Desktop + WSL2 on Windows):** Appropriate for local isolation, with fail-closed behavior when disabled (`ADR-0005`). Note that Docker Desktop has commercial licensing thresholds for larger institutions/enterprises, which should be noted for university/professional lab users.

### 2.3 Infrastructure Complexity Assessment

- The specification shows strong restraint by explicitly deferring **Temporal**, **Redis**, **Kubernetes**, **Kafka**, and **Go** (`AGENTS.md`, `technology-stack.md`, `ADR-0002`).
- **Remaining complexity risks:**
  - **OpenTelemetry:** Listed in `architecture-overview.md` and `technology-stack.md`; `README.md` appropriately notes _"Structured logs first; OpenTelemetry instrumentation as the platform matures."_ Ensure Phase 1–3 use structured logging only.
  - **Separate `runner` process in local MVP:** `components-and-boundaries.md` lists 5 processes (`api`, `worker`, `runner`, `web`, `postgres`). Running a 5th long-lived daemon locally may be unnecessary in early phases if the `worker` dispatches to a local `Runner` adapter (e.g., an isolated subprocess/CLI wrapper invoking Docker) behind the same `Runner` protocol.
  - **LiteLLM:** Correctly marked as _"Evaluate"_ / optional adapter (`technology-stack.md`, `ADR-0003`) rather than a mandatory dependency.

### 2.4 Support for All Three Autonomy Modes

- **Supported conceptually:** `lifecycle.md` defines `Assisted`, `Supervised autonomous`, and `Bounded autonomous`; `requirements.md` defines `FR-050 (P0)`, `FR-051 (P0)`, `FR-052 (P1)`, and `FR-053 (P0)`. LangGraph interrupts and `ApprovalRequest` provide the execution mechanism.
- **Gaps:** No domain entity or configuration contract stores the project's active `autonomy_mode`, defines which actions qualify as _"low-risk, pre-authorised"_ in Supervised mode, or defines the budget schema/enforcement rules (token, time, compute, cost) for Bounded autonomous mode.

### 2.5 Isolation of Generated Research Code

- **Policy strength:** `AGENTS.md`, `requirements.md` (`FR-032`–`FR-035`), `threat-model.md`, and `ADR-0005` consistently prohibit executing generated code in the API process or directly on the host, and require fail-closed behavior when no runner is available.
- **Gaps:**
  - The `Runner` interface contract, `RunnerPolicy` schema, and artifact staging/mount contract are not yet specified.
  - The privilege boundary between `worker` and `Docker` (where Docker socket access on a host is effectively root-equivalent unless rootless) needs explicit documentation so `worker` cannot be abused to bypass runner policies.

### 2.6 Provider-Independent AI Models

- **Supported:** `ADR-0003`, `AGENTS.md` (Section 4), `requirements.md` (`FR-020`–`FR-026`), and `components-and-boundaries.md` (`models` module) enforce an ARL-owned protocol with replaceable adapters and a mandatory deterministic mock provider.
- **Gap:** The protocol itself (method signatures, normalized message/tool-call/structured-output types, capability flags, error taxonomy, and cost/quota disclosure contract) is not yet specified in `docs/03-technical-design/`.

### 2.7 Component Responsibilities and Interfaces

- **Responsibilities:** `components-and-boundaries.md` clearly defines `Owns` and `Must not own` for 12 backend modules.
- **Interfaces:** Only `ResearchConnector` (`docs/06-data-and-integrations/source-connectors.md`) has concrete method signatures. `ModelProvider`, `JobQueue`, `ExecutionRunner`, `ArtifactStore`, and `AuditLogger` lack interface definitions.

---

## 3. Detailed Findings and Proposed Changes

### 3.1 Contradictions and Ambiguities

| ID         | Finding                                                                                                                                                                                                                                                                                                                                                                                                     | Affected Documents                                                                                                                                                                                                                                             | Proposed Change & Reason                                                                                                                                                                                                                              |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **CON-01** | **Semantic Scholar MVP contradiction:** `FR-011 (P0)` and `vision-scope.md` (MVP) require Semantic Scholar for MVP, whereas `source-connectors.md` (lines 39, 66–67) and `roadmap.md` (Phase 3) place only OpenAlex, Crossref, and arXiv in MVP and defer Semantic Scholar to "Next".                                                                                                                       | `docs/01-project-vision/requirements.md`, `docs/01-project-vision/vision-scope.md`, `docs/06-data-and-integrations/source-connectors.md`, `docs/10-development-roadmap/roadmap.md`                                                                             | Align all four documents. Recommend keeping MVP connectors to OpenAlex, Crossref, and arXiv (which require no paid keys) and moving Semantic Scholar to `P1` / Phase 3 follow-up, or explicitly adding it to Phase 3 deliverables.                    |
| **CON-02** | **Single-user MVP vs Identity module:** `vision-scope.md` specifies a _"Single-user local-first workspace"_ and `status-and-principles.md` excludes multi-tenancy from MVP, yet `components-and-boundaries.md` defines an `identity` module (_"Users, sessions, roles, permissions"_), `ResearchProject` requires `owner_id`, and `architecture-overview.md` defines an _"authenticated request boundary"_. | `docs/01-project-vision/vision-scope.md`, `docs/02-system-architecture/components-and-boundaries.md`, `docs/02-system-architecture/architecture-overview.md`, `docs/03-technical-design/api-and-domain-contracts.md`, `docs/10-development-roadmap/roadmap.md` | Define a lightweight local-single-user identity profile for MVP (e.g., deterministic seeded local owner + optional local session/API token) while keeping the `identity` interface ready for multi-user Phase 8. Add `identity` to Phase 1/2 roadmap. |
| **CON-03** | **Dependency direction diagram ambiguity:** `components-and-boundaries.md` (lines 36–42) shows `APP --> INFRA` alongside `INFRA --> DOMAIN`. Direct `APP -> INFRA` imports risk coupling application services to concrete adapters.                                                                                                                                                                         | `docs/02-system-architecture/components-and-boundaries.md`                                                                                                                                                                                                     | Clarify that `APP` depends on `DOMAIN` interfaces/protocols and receives `INFRA` implementations via composition/dependency injection at the application entrypoint.                                                                                  |
| **CON-04** | **Repository root nesting:** `README.md` shows `arl/` at the root containing `AGENTS.md`, `docs/`, and future code directories, whereas the current repository places `AGENTS.md`, `README.md`, and `docs/` under `Documentation/`.                                                                                                                                                                         | `README.md`, `docs/10-development-roadmap/roadmap.md`                                                                                                                                                                                                          | Clarify in `README.md` (or during Phase 1 repo setup) whether implementation directories will live at `D:\AI-Research-Laboratory\` alongside `Documentation/` or whether `Documentation/` contents move to the monorepo root.                         |
| **CON-05** | **Lifecycle states vs domain enum:** `lifecycle.md` defines 15 sequential/looping states plus 3 cross-cutting states (`Blocked`, `NeedsHumanInput`, `Cancelled`), while `api-and-domain-contracts.md` only notes `lifecycle_status: enum`. Additionally, `ExperimentRunning` has no explicit transition back to `Methodology`/`ExperimentReady` on failed experiments.                                      | `docs/05-research-workflows/lifecycle.md`, `docs/03-technical-design/api-and-domain-contracts.md`                                                                                                                                                              | Enumerate the exact `lifecycle_status` values in `api-and-domain-contracts.md`, separate project stage from run/job status, and add a valid `ExperimentRunning -> Methodology` / `ExperimentReady` iteration transition in `lifecycle.md`.            |

### 3.2 Missing Specifications

| ID         | Missing Specification                                                                                                                                                                                                                                                                               | Impacted Phase              | Affected Documents                                                                                                                | Proposed Change & Reason                                                                                                               |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| **GAP-01** | **Monorepo & package layout:** No target directory structure is defined for Python (`api`, `worker`, `runner`, shared domain packages, tests) and Next.js (`web`). `AGENTS.md` forbids inventing structure during coding.                                                                           | Phase 1                     | `README.md`, `docs/02-system-architecture/components-and-boundaries.md`, `docs/09-deployment-and-operations/local-development.md` | Add a target monorepo layout specification before Phase 1 begins.                                                                      |
| **GAP-02** | **Configuration contract:** `local-development.md` (line 55) states actual env var names and defaults must be defined in a configuration contract before code generation. Currently only 9 variable names are sketched.                                                                             | Phase 1                     | `docs/09-deployment-and-operations/local-development.md` (or new `docs/03-technical-design/configuration.md`)                     | Define typed settings groups, defaults, secret redaction rules, and per-process env vars (`api`, `worker`, `runner`, `web`).           |
| **GAP-03** | **Model Provider Protocol:** `ADR-0003` mandates an ARL-owned protocol, capability declaration, usage reporting, and deterministic mock provider, but no interface contract exists.                                                                                                                 | Phase 1 / Phase 4           | `docs/03-technical-design/api-and-domain-contracts.md` (or dedicated contract doc)                                                | Specify the `ModelProvider` protocol, request/response/tool-call DTOs, capability flags, error taxonomy, and deterministic mock rules. |
| **GAP-04** | **Database job queue & LangGraph checkpoint mapping:** `ADR-0002` requires queue claiming, leasing, retries, idempotency, and schema versioning, none of which are specified in `api-and-domain-contracts.md`.                                                                                      | Phase 1 / Phase 2 / Phase 4 | `docs/03-technical-design/api-and-domain-contracts.md`                                                                            | Add `Job` entity contract, lease/heartbeat/retry fields, idempotency record, and `thread_id <-> project_id/job_id` mapping.            |
| **GAP-05** | **Missing domain entity & API contracts:** `Job`, `AuditEvent`, `Artifact`, `Manuscript`, `ReviewReport`, and `AgentRun` exist in module tables/requirements but are absent from `api-and-domain-contracts.md`. Also missing: job polling/SSE contract and `ARL_RUNNER_ENABLED=false` API behavior. | Phase 2–6                   | `docs/03-technical-design/api-and-domain-contracts.md`                                                                            | Add schemas and endpoint families incrementally ahead of each phase (at minimum `Job` and `AuditEvent` before Phase 2).                |
| **GAP-06** | **Execution Runner protocol & policy schema:** `Runner` request/result types, `RunnerPolicy` fields, `worker -> runner` transport, and `Coding Agent -> Runner` validation gates are unspecified.                                                                                                   | Phase 5                     | `docs/03-technical-design/api-and-domain-contracts.md`, `docs/07-security-and-governance/threat-model.md`                         | Specify `ExecutionRequest`, `ExecutionResult`, `RunnerPolicy`, and fail-closed `NoOpRunner` behavior.                                  |
| **GAP-07** | **Autonomy mode & budget enforcement contract:** No schema for `autonomy_mode`, pre-approved low-risk action lists, or project token/time/compute/cost budgets (`FR-050`–`FR-053`).                                                                                                                 | Phase 4                     | `docs/03-technical-design/api-and-domain-contracts.md`, `docs/05-research-workflows/lifecycle.md`                                 | Define `AutonomyMode`, `ProjectBudget`, and gate-mapping rules for Stages 1–7.                                                         |
| **GAP-08** | **Approval expiry & graph resumption flow:** `ApprovalRequest` has an `expired` status, and LangGraph pauses on interrupts, but the resume trigger (`POST .../decision` -> enqueue resume job) and expiry mechanism are unspecified.                                                                | Phase 4                     | `docs/03-technical-design/api-and-domain-contracts.md`, `docs/05-research-workflows/lifecycle.md`                                 | Document the approval-to-resume job flow and optional TTL expiry handling.                                                             |

---

## 4. Consolidated Audit Summary

### Critical Issues

1. **MVP connector scope contradiction (`CON-01`):** `requirements.md` (`FR-011`) and `vision-scope.md` treat Semantic Scholar as a P0 MVP requirement, while `source-connectors.md` and `roadmap.md` defer it post-MVP.
2. **Missing Phase 1 prerequisite contracts (`GAP-01`, `GAP-02`):** Monorepo directory layout and the configuration contract (`local-development.md` line 55) are explicitly required before code generation, and `AGENTS.md` prohibits inventing them during coding.
3. **Undefined `identity` contract for local MVP (`CON-02`):** `ResearchProject.owner_id` and `identity` module exist alongside a single-user local MVP scope, with no authentication or local-user bootstrap specification.

### Important Improvements

1. **Clarify `APP` / `INFRA` dependency rule (`CON-03`):** Prevent `APP` from importing `INFRA` directly in `components-and-boundaries.md`.
2. **Simplify local MVP process topology:** Allow the `runner` interface in local MVP to run as a `worker`-invoked isolated adapter/subprocess (still enforcing Docker container isolation and fail-closed policy) rather than requiring a 5th long-lived daemon.
3. **Verify PostgreSQL 18 ecosystem compatibility:** Confirm `pgvector` and `langgraph-checkpoint-postgres` support against PostgreSQL 18 before locking versions in Phase 1; document a Docker Compose option for local PostgreSQL.
4. **Clarify repository root (`CON-04`):** Resolve whether `Documentation/` remains a subfolder or becomes the monorepo root.
5. **Note Docker Desktop licensing & OpenTelemetry deferral:** Document Docker Desktop licensing considerations for institutional users and confirm structured logs only (no OTel collector) for MVP.

### Missing Specifications

- **Pre-Phase 1:** Monorepo layout (`GAP-01`), Configuration contract (`GAP-02`), Local single-user identity bootstrap (`CON-02`), `ModelProvider` protocol for the Phase 1 mock provider (`GAP-03`).
- **Pre-Phase 2–4:** `Job` queue & lease/retry contract (`GAP-04`), `AuditEvent` & `Artifact` schemas (`GAP-05`), Autonomy mode & budget schema (`GAP-07`), Approval-to-resume & expiry flow (`GAP-08`), Lifecycle enum & iteration transitions (`CON-05`).
- **Pre-Phase 5–6:** `ExecutionRunner` protocol & `RunnerPolicy` schema (`GAP-06`), `Manuscript` & `ReviewReport` schemas (`GAP-05`).

### Recommended Architecture Changes

_All recommendations preserve the accepted ADRs (`ADR-0001` through `ADR-0005`):_

1. **Add a `Configuration` & `Core Protocols` technical design document** under `docs/03-technical-design/` covering env settings, `ModelProvider`, `JobQueue`, `ExecutionRunner`, and `ArtifactStore` protocols.
2. **Adopt a local-first `identity` profile** (seeded local user + configurable auth mode) so `owner_id` and `audit` work cleanly in MVP without premature multi-tenant login complexity.
3. **Keep `runner` behind a transport-agnostic `ExecutionRunner` protocol** so local MVP can use a Docker-CLI/subprocess adapter without a 5th daemon, while preserving `ADR-0001`/`ADR-0005` for remote runner extraction in Phase 8.
4. **Update `lifecycle.md`** to include experiment-iteration transitions (`ExperimentRunning -> ExperimentReady / Methodology`) and map each of Gates 1–7 to specific `lifecycle_status` transitions.

---

## 5. Readiness Assessment for Phase 1 Implementation

**Overall Verdict: CONDITIONALLY READY (Amber / Yellow)**

- **What is ready:** Product vision, non-goals, security threat model, test strategy, ADRs (`0001`–`0005`), and the Phase 1 scope (repo skeleton, `uv.lock`, FastAPI `/health` & `/version`, Next.js skeleton, Postgres connection + migrations, CI workflow, mock model provider) are clear and internally sound.
- **What blocks immediate Phase 1 start:** Under `AGENTS.md` Rule 1.3 (_"Do not invent product requirements, endpoints, database tables, agent roles, permissions, or dependencies"_) and `local-development.md` line 55 (_"Actual variable names and defaults must be implemented in a configuration contract before code generation"_), an AI coding agent cannot start Phase 1 cleanly until **four lightweight decisions/specs** are approved:
  1. Target monorepo directory layout (`GAP-01` / `CON-04`).
  2. Configuration contract (`GAP-02`).
  3. Minimal `ModelProvider` protocol for the Phase 1 mock provider (`GAP-03`).
  4. Resolution of the Semantic Scholar MVP contradiction (`CON-01`) and local single-user identity approach (`CON-02`).

Once those four items are approved and recorded in the documentation, Phase 1 implementation can proceed immediately with zero ambiguity.
