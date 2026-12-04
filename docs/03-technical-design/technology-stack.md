# Technology Stack Evaluation and Baseline

**Status:** Baseline recommendation; exact package versions are selected and locked at implementation time.

## Selected direction

| Layer                   | Baseline                          | Rationale                                                                | Status                           |
| ----------------------- | --------------------------------- | ------------------------------------------------------------------------ | -------------------------------- |
| Backend language        | Python 3.12 baseline              | Strongest ecosystem fit for AI/ML, research libraries, data science      | Adopt                            |
| API                     | FastAPI + Pydantic                | Typed API contracts and async I/O support                                | Adopt                            |
| Frontend                | Next.js + TypeScript              | Mature React framework and typed client ecosystem                        | Adopt                            |
| Python environment      | uv                                | Cross-platform dependency management, lockfiles, workspaces              | Adopt                            |
| Database                | PostgreSQL 18                     | Mature relational system; current supported stable line at research date | Adopt                            |
| Database migrations     | Alembic                           | Forward-only schema migrations for PostgreSQL                            | Adopt                            |
| Vector retrieval        | pgvector extension                | Keeps embeddings near metadata; exact and approximate search options     | Optional MVP                     |
| Agent runtime           | LangGraph                         | Stateful agent graphs, checkpoints, interrupt/resume                     | Adopt for agent workflows        |
| Job queue               | PostgreSQL-backed queue           | Avoids mandatory Redis for initial local profile                         | Adopt for MVP                    |
| Durable workflow engine | Temporal                          | Strong long-running workflow recovery; defer until needed                | Later evaluation                 |
| Model abstraction       | ARL internal protocol             | Prevents vendor lock-in                                                  | Mandatory                        |
| Model gateway           | LiteLLM optional adapter          | Broad provider integration, routing/fallback capabilities                | Evaluate                         |
| Experiment tracking     | MLflow adapter                    | Parameters, metrics, code versions, artifacts                            | Integrate after core run schema  |
| Execution               | Docker Linux containers initially | Reproducible process and resource controls                               | Initial runner target            |
| Stronger sandbox        | gVisor or equivalent              | Additional isolation for higher-risk multi-tenant execution              | Later, Linux validation required |
| Telemetry               | OpenTelemetry                     | Vendor-neutral traces and metrics                                        | Incremental                      |

## Why Python rather than Go for the whole backend?

The dominant workload is research orchestration, LLM integration, scientific Python, dataset processing, and ML experimentation. Python reduces integration friction. FastAPI supports asynchronous I/O, while CPU-bound ML workloads should run in workers or external execution environments rather than API request handlers.

Go remains a valid future choice for a narrowly scoped high-throughput service if profiling proves Python is the bottleneck. It is not part of the MVP stack.

## Why a modular monolith?

The initial user and deployment scale does not justify the operational overhead of many independently deployed services. Clear module boundaries allow later extraction without imposing distributed-system complexity on the first implementation.

## Why not require Temporal and Redis on day one?

Both can be valuable, but they add infrastructure and operational surface area. The first milestone uses PostgreSQL-backed jobs plus LangGraph checkpoints. Temporal should be added only when durable multi-day workflows, distributed worker coordination, or recovery requirements exceed the simpler design. Redis is added only for a measured caching, rate-limit, or coordination need.

## Version policy

- Choose currently supported stable releases when implementation starts.
- Pin compatible versions in manifests and commit lockfiles.
- Never copy version numbers from an old tutorial without checking current compatibility.
- Upgrade through a dedicated dependency-change task with tests.
- Record runtime version requirements in `.python-version`, `pyproject.toml`, and the setup guide.

## Licensing review

The project is open-source under the **Apache-2.0** license (`LICENSE`), approved by the project owner because it is permissive and includes an express patent grant. Review the license of every dependency and optional adapter independently.
