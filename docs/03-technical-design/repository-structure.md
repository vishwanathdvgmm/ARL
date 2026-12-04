# Repository Structure

**Document status:** Approved baseline for Phase 1 scaffolding  
**Version:** 0.2.1  
**Last updated:** 2026-12-04

## Root layout principle

All documentation files (`AGENTS.md`, `README.md`, `CHANGELOG.md`, `RELEASE_MANIFEST.json`, and `docs/`) live at the **repository root** alongside the application directories. Do not nest documentation inside an extra `Documentation/` subdirectory when initializing the monorepo.

## Target monorepo layout

```text
arl/
├── AGENTS.md
├── CHANGELOG.md
├── LICENSE                         # Apache-2.0 license
├── README.md
├── RELEASE_MANIFEST.json
├── .env.example                    # Committed template; never commit .env
├── .gitignore
├── .python-version                 # Python 3.12 baseline
├── pyproject.toml                  # uv workspace root configuration
├── uv.lock                         # Committed Python lockfile
├── docker-compose.yml              # Optional local PostgreSQL (+ optional pgvector) profile
│
├── docs/                           # Architectural, product, and governance specifications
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
│
├── backend/                        # Python workspace (managed by uv)
│   ├── pyproject.toml
│   ├── src/
│   │   └── arl/
│   │       ├── __init__.py
│   │       ├── config/             # Typed settings & validation (configuration.md)
│   │       ├── domain/             # Pure domain entities, enums, protocols, and policies
│   │       │   ├── identity/
│   │       │   ├── projects/
│   │       │   ├── literature/
│   │       │   ├── evidence/
│   │       │   ├── agents/
│   │       │   ├── models/
│   │       │   ├── planning/
│   │       │   ├── experiments/
│   │       │   ├── execution/
│   │       │   ├── manuscripts/
│   │       │   ├── reviews/
│   │       │   └── audit/
│   │       ├── application/        # Use-case services & workflow orchestration
│   │       ├── infrastructure/     # Concrete adapters implementing domain protocols
│   │       │   ├── db/             # PostgreSQL repositories, job queue, migrations
│   │       │   ├── models/         # Mock, local OpenAI-compatible, external adapters
│   │       │   ├── connectors/     # OpenAlex, Crossref, arXiv adapters
│   │       │   ├── storage/        # Local filesystem & future S3 artifact store
│   │       │   ├── runner/         # Local Docker & fail-closed NoOp runner adapters
│   │       │   ├── tracking/       # Future MLflow adapter
│   │       │   └── logging/        # Structured JSON logging & secret redaction
│   │       ├── api/                # FastAPI entrypoint, routers, schemas, DI wiring
│   │       └── worker/             # Background worker entrypoint, job loop, DI wiring
│   ├── migrations/                 # Forward-only Alembic migrations
│   └── tests/
│       ├── unit/
│       ├── integration/
│       ├── contract/
│       └── security/
│
├── frontend/                       # Next.js + TypeScript web client
│   ├── package.json
│   ├── package-lock.json           # Or pnpm-lock.yaml (committed lockfile)
│   ├── tsconfig.json
│   ├── next.config.ts
│   └── src/
│       ├── app/
│       ├── components/
│       └── lib/                    # Typed API client generated/checked against OpenAPI
│
└── runner/                         # Isolated execution images & policy manifests (Phase 5)
    ├── docker/                     # Non-root base Dockerfiles for experiment workloads
    └── policies/                   # Versioned RunnerPolicy definitions
```

## Module boundary enforcement

1. `arl.domain` must not import `arl.infrastructure`, `arl.api`, `arl.worker`, or vendor SDKs (FastAPI, SQLAlchemy/psycopg, LangGraph, OpenAI, Gemini, Docker SDK).
2. `arl.application` depends only on `arl.domain` protocols and entities. Concrete implementations from `arl.infrastructure` are injected at composition boundaries (`arl.api` and `arl.worker` entrypoints).
3. `arl.api` and `arl.worker` are separate runtime entrypoints sharing `arl.domain` and `arl.application`.
4. `frontend/` communicates with `arl.api` exclusively over documented `/api/v1` HTTP/JSON contracts and never accesses internal credentials or PostgreSQL directly.
