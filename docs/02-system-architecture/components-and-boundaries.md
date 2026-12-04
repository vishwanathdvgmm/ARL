# Components and Boundaries

## Backend modules

| Module        | Owns                                             | Must not own                      |
| ------------- | ------------------------------------------------ | --------------------------------- |
| `identity`    | Local single-user profile (MVP); users, sessions, roles (later) | Research reasoning |
| `projects`    | Project metadata and lifecycle                   | Provider SDK calls                |
| `literature`  | Paper metadata, source connectors, deduplication | Manuscript authorship             |
| `evidence`    | Claims, source links, locators, provenance       | Model execution                   |
| `agents`      | Agent definitions, graph assembly, tool policy   | Database connection details       |
| `models`      | Provider protocol, adapters, routing policy      | Research project business rules   |
| `planning`    | Hypotheses, methods, experiment plans            | Container management              |
| `experiments` | Run records, metrics, artifacts, lineage         | Running arbitrary code in-process |
| `execution`   | Runner policy and dispatch contract              | Research interpretation           |
| `manuscripts` | Sections, citations, versions, exports           | Fabricating references            |
| `reviews`     | Structured reviewer reports and revisions        | Final publication authority       |
| `audit`       | Append-only security and decision events         | Mutable business state            |

## Infrastructure adapters

- PostgreSQL repository implementations.
- Filesystem artifact store for local development.
- S3-compatible artifact store for later deployments.
- OpenAlex, Crossref, arXiv, Semantic Scholar connectors.
- Mock, local OpenAI-compatible, Gemini, and other model adapters as separately enabled modules.
- Docker runner adapter.
- MLflow tracking adapter.
- OpenTelemetry instrumentation.

## Dependency direction

Domain modules define entities and protocols (`ModelProvider`, `JobQueue`, `ExecutionRunner`, `ArtifactStore`, `AuditLogger`, `ResearchConnector`). Application services depend **only** on domain entities and protocols. Infrastructure modules implement domain protocols and are injected at the composition boundaries (`api` and `worker` entrypoints). The frontend communicates only through public API contracts.

```mermaid
flowchart LR
    PRESENTATION[Presentation] --> API[API Layer]
    API --> APP[Application Layer]
    APP --> DOMAIN[Domain Layer]
    INFRA[Infrastructure Adapters] --> DOMAIN
    COMPOSITION[API / Worker Entrypoints] --> APP
    COMPOSITION --> INFRA
```

## Initial process layout

- `api`: request/response handling, configuration/DI wiring, and short application transactions.
- `worker`: long-running jobs, agent graphs, connector batches, export jobs, and runner dispatch.
- `runner`: isolated execution boundary behind `ExecutionRunner`. In the local MVP, `worker` may invoke a local Docker runner adapter (or fail-closed `NoOpRunner`) without requiring a separate long-running runner daemon; a dedicated remote runner service remains a clean future extraction.
- `web`: frontend.
- `postgres`: persistent state.

The worker and execution environment must not share unrestricted access. The runner receives a narrow `ExecutionRequest` + `RunnerPolicy` and returns structured status plus artifact references.
