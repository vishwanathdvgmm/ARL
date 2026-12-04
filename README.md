# AI Research Laboratory (ARL)

**Documentation release:** `0.2.1`  
**Status:** Approved for Phase 1 implementation  
**License:** Apache-2.0 ([`LICENSE`](LICENSE))  
**Project type:** Open-source, hybrid, multi-agent research platform  
**Initial research domain:** Artificial Intelligence and Machine Learning

ARL is intended to support the complete research lifecycle: problem discovery, literature review, hypothesis formation, research planning, experiment execution, analysis, validation, scientific writing, peer review, and publication preparation.

> **Documentation-first rule:** The repository documentation is the project's source of truth. Implementation must follow approved requirements, architecture decisions, interface contracts, and acceptance criteria. If code and documentation disagree, stop and resolve the discrepancy; do not silently invent a new design.

## Product principles

1. Evidence before claims.
2. Reproducibility by default.
3. Explicit provenance for sources, data, code, models, and results.
4. Human approval for consequential research and execution decisions.
5. Provider-independent model integration.
6. Safe-by-design execution of generated code.
7. A useful free local development path; paid services must never be mandatory for the core.
8. Modular architecture that can expand beyond AI/ML.

## Start here

1. Read [`AGENTS.md`](AGENTS.md) before asking an AI coding agent to modify the repository.
2. Read [`docs/00-governance/status-and-principles.md`](docs/00-governance/status-and-principles.md).
3. Read [`docs/01-project-vision/vision-scope.md`](docs/01-project-vision/vision-scope.md) and [`requirements.md`](docs/01-project-vision/requirements.md).
4. Read the architecture and technology decisions under `docs/02-system-architecture/`, `docs/03-technical-design/`, and `docs/decisions/`.
5. Follow the implementation sequence in `docs/10-development-roadmap/roadmap.md`.

## Initial architecture direction

- **Backend:** Python + FastAPI, organised as a modular monolith.
- **Frontend:** Next.js + TypeScript.
- **Persistence:** PostgreSQL with Alembic migrations; pgvector is an optional extension for semantic retrieval.
- **Agent runtime:** LangGraph for stateful agent graphs and approval checkpoints.
- **Model access:** An ARL-owned provider interface; provider adapters are replaceable. LiteLLM may be evaluated as an optional adapter/gateway, not treated as the domain contract.
- **Jobs:** A separate worker process. The first milestone uses a database-backed job queue to avoid mandatory Redis/Temporal infrastructure.
- **Experiment tracking:** MLflow integration behind an adapter; local filesystem storage for the first local profile.
- **Execution:** A dedicated `ExecutionRunner` interface. A worker-invoked local Docker adapter is the initial implementation target (with fail-closed `NoOpRunner` when disabled); no arbitrary code runs inside the API process.
- **Observability:** Structured JSON logs first; OpenTelemetry instrumentation is deferred until justified.

This is a proposed baseline. Version constraints and exact package versions are to be selected and locked when implementation begins, after compatibility checks.

## Free-first operating model

ARL's own core code and local development stack should be usable without paid subscriptions. This does **not** mean every external model, dataset, paper full text, cloud host, or publisher API is free. The system must:

- run with a deterministic mock model provider;
- support local OpenAI-compatible model endpoints where hardware permits;
- allow optional user-supplied API credentials;
- disclose provider quotas and costs before enabling paid usage;
- never assume that an IDE coding-model subscription grants an application API entitlement.

## Repository map

All documentation files live at the repository root alongside future application directories (`backend/`, `frontend/`, `runner/`). Do not create a nested `Documentation/` subdirectory when scaffolding the monorepo. See [Repository Structure](docs/03-technical-design/repository-structure.md) for the full Phase 1 layout.

```text
arl/
├── AGENTS.md
├── CHANGELOG.md
├── LICENSE
├── README.md
├── RELEASE_MANIFEST.json
├── docs/
│   ├── 00-governance/
│   ├── 01-project-vision/
│   ├── 02-system-architecture/
│   ├── 03-technical-design/
│   ├── 04-agent-specifications/
│   ├── 05-research-workflows/
│   ├── 06-data-and-integrations/
│   ├── 07-security-and-governance/
│   ├── 08-testing-and-validation/
│   ├── 09-deployment-and-operations/
│   ├── 10-development-roadmap/
│   ├── decisions/
│   └── SOURCES.md
└── [backend/, frontend/, runner/ created in Phase 1+ after specification approval]
```

## Local development & CI

See [Local Development and Operations](docs/09-deployment-and-operations/local-development.md) for prerequisites, environment variable setup, backend/frontend startup commands, and the offline CI workflow ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

## Current status

This release is a foundational specification, not an implemented product. It does not claim that the proposed stack has already been installed, benchmarked, security-audited, or integrated. See `CHANGELOG.md` and the roadmap for the next gate.
