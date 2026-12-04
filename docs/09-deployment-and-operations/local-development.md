# Local Development and Operations

## Supported development approach

- Windows 10/11 or Linux/macOS development.
- Python 3.12 baseline managed with `uv`.
- Node.js LTS for the web frontend.
- PostgreSQL local instance (or optional local Docker Compose service; verify `pgvector` and `langgraph-checkpoint-postgres` compatibility with PostgreSQL 18 before locking dependency versions). `pgvector` remains optional for MVP.
- Container runtime for the experiment runner when execution support is enabled: native Docker Engine / rootless Docker / Podman (Linux) or Docker Desktop with WSL2 Linux containers (Windows).
- No Conda requirement.

> **Container runtime licensing note:** Docker Desktop is free for personal use, education, and small businesses below Docker's commercial thresholds, but larger institutions or enterprises may require a paid Docker subscription. ARL therefore avoids making Docker Desktop the sole supported deployment option: Linux native Docker Engine, rootless Docker, or OCI-compatible runtimes behind `ExecutionRunner` are supported, and ARL can run in fail-closed `NoOpRunner` mode (`ARL_RUNNER_ENABLED=false`) when no container runtime is available.

## Resource-conscious local profile

The first local profile avoids requiring OpenTelemetry collectors, Kubernetes, Redis, Temporal, `pgvector`, or local model weights. Observability uses structured JSON logging initially.

See [Repository Structure](../03-technical-design/repository-structure.md) for the target monorepo layout and [Configuration Contract](../03-technical-design/configuration.md) for the full typed settings specification.

Required for the first API vertical slice:

- Python runtime;
- `uv`;
- PostgreSQL;
- backend API.

Required for the web vertical slice:

- Node.js LTS;
- frontend dependencies.

Optional:

- Docker Desktop/WSL2 for experiment execution;
- local model server;
- MLflow UI;
- external provider API credentials.

## Configuration policy

- Commit `.env.example`, never `.env`.
- Validate configuration at startup.
- Fail with a clear message when a required setting is missing.
- Optional integrations must remain disabled until configured.
- Redact secret values in diagnostic output.

See [Configuration Contract](../03-technical-design/configuration.md) for the authoritative typed settings groups, defaults, validation rules, and secret redaction policy.

## First setup sequence (Phase 1)

### Prerequisites
- Python 3.12 and `uv`
- Node.js LTS (`22+`) and `npm`
- Optional PostgreSQL 18 (local installation or [docker-compose.yml](../../docker-compose.yml))

### Backend setup and startup
1. Sync the Python workspace from the committed lockfile:
   ```powershell
   uv sync --locked
   ```
   *(On Windows when the `uv` cache is on a different drive than the repository, pass `--link-mode=copy` or set `UV_LINK_MODE=copy` to suppress hardlink fallback warnings.)*
2. Copy `.env.example` to `.env` and configure local values (`cp .env.example .env`).
3. (Optional, when PostgreSQL is running) Apply Alembic migrations from `backend/`:
   ```powershell
   uv run alembic -c backend/alembic.ini upgrade head
   ```
4. Start the FastAPI server:
   ```powershell
   uv run uvicorn arl.api:create_app --factory --host 127.0.0.1 --port 8000 --reload
   ```
5. Verify backend tests and static checks:
   ```powershell
   uv run pytest
   uv run ruff check backend
   uv run mypy backend/src
   ```

### Frontend setup and startup
1. Configure `frontend/.env.local` if overriding the API URL (defaults to `http://localhost:8000`; see `frontend/.env.example`):
   ```text
   NEXT_PUBLIC_ARL_API_BASE_URL=http://localhost:8000
   ```
   Never place secrets in `NEXT_PUBLIC_*` variables.
2. Install locked dependencies inside `frontend/`:
   ```powershell
   cd frontend
   npm ci
   ```
3. Start the Next.js development server:
   ```powershell
   npm run dev
   ```
4. Run frontend lint, typecheck, and production build:
   ```powershell
   npm run lint
   npm run typecheck
   npm run build
   ```

## Continuous Integration (CI)

GitHub Actions ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)) runs on pushes to `main` and pull requests with two offline jobs:
- **Backend:** sets up Python 3.12 + `uv`, runs `uv sync --locked`, `uv run pytest`, `uv run ruff check backend`, and `uv run mypy backend/src` without requiring PostgreSQL, Docker, or paid API keys.
- **Frontend:** sets up Node.js 22 LTS, runs `npm ci`, `npm run lint`, `npm run typecheck`, and `npm run build` in `frontend/`.

## Operational requirements

- Database backups and restore instructions.
- Artifact storage backup strategy.
- Health and readiness checks.
- Structured logs with request/job IDs.
- Worker heartbeat and stuck-job recovery.
- Job cancellation and timeout handling.
- Connector rate-limit monitoring.
- Provider usage and budget visibility.
