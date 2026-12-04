# Configuration Contract

**Document status:** Approved baseline for Phase 1 implementation  
**Version:** 0.2.0  
**Last updated:** 2026-12-04

## Principles

1. Configuration is loaded from environment variables (and `.env` in local development only, never committed) and validated at process startup using typed Pydantic settings models.
2. Missing required variables or invalid combinations must fail fast with a clear, non-secret error message.
3. Optional integrations (external model APIs, Docker runner, MLflow, pgvector) remain **disabled** by default until explicitly configured.
4. Secret fields must be masked/redacted in all startup diagnostics, structured logs, and error outputs.
5. Process-specific settings are scoped so the `api`, `worker`, `runner`, and `frontend` receive only the configuration they require.

## Typed configuration groups

### 1. Core application (`AppSettings`) — `api` and `worker`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_ENV` | `local \| test \| staging \| production` | `local` | No | Controls strictness and local defaults |
| `ARL_LOG_LEVEL` | `DEBUG \| INFO \| WARNING \| ERROR` | `INFO` | No | Structured JSON logging level |
| `ARL_LOG_FORMAT` | `json \| console` | `json` | No | `console` permitted in `local` only |
| `ARL_APP_VERSION` | `str` | From package metadata | No | Exposed on `GET /api/v1/version` |

### 2. Database (`DatabaseSettings`) — `api` and `worker`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_DATABASE_URL` | `PostgresDsn` (secret) | None | **Yes** (except unit tests) | PostgreSQL connection string; credentials redacted in logs |
| `ARL_DB_POOL_SIZE` | `int` | `5` | No | Bounded connection pool per process |
| `ARL_PGVECTOR_ENABLED` | `bool` | `false` | No | Optional MVP capability; must not be required at startup |

### 3. Identity & Local Auth (`IdentitySettings`) — `api`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_AUTH_MODE` | `local_single_user \| token` | `local_single_user` | No | MVP uses `local_single_user`; `token` requires `ARL_API_TOKEN` |
| `ARL_LOCAL_USER_ID` | `UUID` | Deterministic local UUID | No | Seeded local researcher identity for MVP |
| `ARL_LOCAL_USER_EMAIL` | `str` | `researcher@local.arl` | No | Local workspace display identity |
| `ARL_API_TOKEN` | `SecretStr \| None` | `None` | When `ARL_AUTH_MODE=token` | Never exposed to logs or unauthenticated endpoints |

### 4. Artifact & Storage (`StorageSettings`) — `api` and `worker`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_ARTIFACT_BACKEND` | `filesystem \| s3` | `filesystem` | No | `s3` reserved for small-team/scaled profiles |
| `ARL_ARTIFACT_ROOT` | `Path` | `./data/artifacts` | No | Git-ignored local directory |

### 5. Model Provider (`ModelSettings`) — `api` (health/config) and `worker` (inference)

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_MODEL_PROVIDER` | `mock \| openai_compatible \| gemini` | `mock` | No | Defaults to deterministic `mock` (`ADR-0004`) |
| `ARL_MODEL_NAME` | `str` | `arl-mock-v1` | No | Default model identifier |
| `ARL_MODEL_BASE_URL` | `AnyHttpUrl \| None` | `None` | For `openai_compatible` | Local or self-hosted OpenAI-compatible endpoint |
| `ARL_MODEL_API_KEY` | `SecretStr \| None` | `None` | For hosted providers | Never passed to agents or execution containers |
| `ARL_MODEL_TIMEOUT_SECONDS` | `float` | `60.0` | No | Bounded request timeout (`NFR-004`) |
| `ARL_ALLOW_PAID_MODEL_USAGE` | `bool` | `false` | No | Must be `true` before enabling non-free hosted models |

### 6. Literature Connectors (`ConnectorSettings`) — `worker`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_CONNECTORS_ENABLED` | `list[str]` | `["openalex","crossref","arxiv"]` | No | Comma-separated active connectors |
| `ARL_CONNECTOR_USER_AGENT` | `str` | `ARL/0.2.0 (mailto:unset)` | No | Polite identification for Crossref/OpenAlex/NCBI |
| `ARL_OPENALEX_API_KEY` | `SecretStr \| None` | `None` | No | Optional quota key |
| `ARL_CONNECTOR_TIMEOUT_SECONDS` | `float` | `15.0` | No | Bounded HTTP timeout (`NFR-004`) |

### 7. Worker & Job Queue (`WorkerSettings`) — `worker`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_WORKER_POLL_INTERVAL_SECONDS` | `float` | `2.0` | No | Polling cadence for PostgreSQL job queue |
| `ARL_WORKER_LEASE_SECONDS` | `int` | `300` | No | Job lease duration before stale-job recovery |
| `ARL_WORKER_MAX_CONCURRENCY` | `int` | `2` | No | Bounded concurrent jobs per worker |

### 8. Execution Runner (`RunnerSettings`) — `worker` / `runner`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `ARL_RUNNER_ENABLED` | `bool` | `false` | No | Fails closed (`NoOpRunner`) when `false` (`ADR-0005`) |
| `ARL_RUNNER_BACKEND` | `noop \| docker` | `noop` | No | Must match `ARL_RUNNER_ENABLED` |
| `ARL_RUNNER_DEFAULT_TIMEOUT_SECONDS` | `int` | `300` | No | Wall-clock limit |
| `ARL_RUNNER_DEFAULT_MEMORY_MB` | `int` | `2048` | No | Memory limit |
| `ARL_RUNNER_DEFAULT_CPUS` | `float` | `2.0` | No | CPU quota |
| `ARL_RUNNER_NETWORK_ENABLED` | `bool` | `false` | No | Network disabled by default |

### 9. Frontend (`FrontendSettings`) — `frontend`

| Variable | Type | Default | Required | Notes |
| --- | --- | --- | --- | --- |
| `NEXT_PUBLIC_ARL_API_BASE_URL` | `str` | `http://localhost:8000` | No | Public API base URL; never place secrets in `NEXT_PUBLIC_*` |

## Validation and Secret Redaction Rules

- If `ARL_RUNNER_ENABLED=true` and `ARL_RUNNER_BACKEND=noop`, startup must fail with a configuration error.
- If `ARL_MODEL_PROVIDER` requires an API key and `ARL_MODEL_API_KEY` is unset, startup or provider initialization must fail clearly rather than falling back silently to an unconfigured endpoint.
- Any field typed `SecretStr` or containing `KEY`, `TOKEN`, `SECRET`, `PASSWORD`, or `DATABASE_URL` credentials must be rendered as `***REDACTED***` in logs and health/diagnostic endpoints.
