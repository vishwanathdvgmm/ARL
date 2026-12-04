# System Architecture Overview

## Architectural style

ARL starts as a **modular monolith with separately run worker and execution-runner processes**. This minimises operational complexity while preserving clear boundaries for future extraction.

Do not begin with microservices. Extract a component only when scaling, security, deployment independence, or team ownership creates a measurable need.

## Logical architecture

```mermaid
flowchart TB
    UI[Next.js Web UI] --> API[FastAPI Application]
    CLI[Future CLI] --> API
    API --> APP[Application Services]
    APP --> DB[(PostgreSQL)]
    APP --> JOBS[(Database Job Queue)]
    APP --> MODEL[Model Gateway Interface]
    APP --> SOURCES[Research Connector Interface]
    APP --> GRAPH[LangGraph Agent Runtime]
    GRAPH --> MODEL
    GRAPH --> SOURCES
    GRAPH --> DB
    WORKER[Background Worker] --> JOBS
    WORKER --> APP
    WORKER --> GRAPH
    WORKER --> TRACK[Experiment Tracking Adapter]
    WORKER --> RUNNER[Execution Runner Interface]
    RUNNER --> SANDBOX[Isolated Execution Environment]
    RUNNER --> ARTIFACTS[(Artifact Storage)]
    TRACK --> ARTIFACTS
    API --> OTEL[Telemetry]
    WORKER --> OTEL
```

## Runtime profiles

### Local development profile

- Web UI and API run as local processes.
- One PostgreSQL instance stores application state, job queue, and LangGraph checkpoints (`pgvector` is optional and disabled by default).
- Worker runs as a separate process and invokes the local Docker `ExecutionRunner` adapter when enabled.
- Artifact storage uses a local project data directory.
- Model provider defaults to deterministic `mock`; local OpenAI-compatible endpoints or optional external APIs are configured explicitly.
- Experiment runner defaults to disabled (`NoOpRunner`, failing closed) until Docker/WSL2 or Linux container runtime is available.
- Observability uses structured JSON logs initially; OpenTelemetry infrastructure is deferred until justified.

### Small-team profile

- API and workers run as separate containers or processes.
- PostgreSQL uses persistent storage and backups.
- Artifacts use S3-compatible object storage.
- Model and source credentials are managed as deployment secrets.
- Execution workers run separately from API/worker control plane.

### Scaled profile (later)

- Multiple API replicas.
- Multiple worker pools by task type.
- Durable workflow engine if workload complexity justifies it.
- Separate execution cluster with hardened sandboxing.
- Centralised telemetry and object storage.

## Main trust boundaries

1. Browser to API: local single-user identity profile (MVP) or authenticated request boundary (token / small-team profile).
2. API/worker to external providers: outbound network and credential boundary.
3. Agent to tools: explicit capability boundary.
4. Control plane to experiment runner: untrusted workload boundary.
5. Execution sandbox to host/storage/network: strict isolation boundary.
6. User/project data to generated content: prompt-injection and data-exfiltration boundary.

## Request lifecycle

1. API validates the request and authorisation.
2. Application service creates a durable job record.
3. Worker claims the job and records a start event.
4. Workflow/agent graph executes allowed steps.
5. State, evidence, and events are persisted.
6. Human approval pauses execution where required.
7. Results and artifacts are attached to the project.
8. Job completes, fails, or is cancelled with a structured reason.

## Reliability principles

- Use idempotency keys for externally retried commands.
- Use database transactions for state transitions.
- Use an outbox pattern if event publication is later introduced.
- Retry only transient failures; do not retry policy denials or invalid inputs.
- Record partial progress and allow safe resumption.
- Make cancellation cooperative and bounded.
