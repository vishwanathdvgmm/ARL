# Database Migrations

Forward-only Alembic migrations live under `versions/`.

Run from `backend/`:
- `uv run alembic -c alembic.ini current`
- `uv run alembic -c alembic.ini upgrade head`
- `uv run alembic -c alembic.ini downgrade base` (for local test verification only; production migrations are forward-only)
