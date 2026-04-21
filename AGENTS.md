# AGENTS.md

## Project Structure
- `shared/` — Shared Python package (auth utilities, common models). Install with `pip install -e shared/`.
- `services/<service_name>/` — Individual microservices, each with their own `requirements.txt`, `Dockerfile`, `alembic/`, `app/`, and `tests/`.

## Tech Stack
- Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async with asyncpg) / Pydantic v2 / Alembic / PostgreSQL 16 / Docker

## Conventions
- Auth is handled via gateway-injected headers: `X-User-Id`, `X-User-Email`, `X-User-Role`. Shared auth utilities are in `shared/shared/auth.py`.
- Role enforcement uses `require_role()` from the shared package.
- Each service uses async SQLAlchemy with `asyncpg` for PostgreSQL. Tests use `aiosqlite` with SQLite.
- Alembic migrations are stored in `services/<service>/alembic/versions/`.
- Dockerfiles are built from the repo root context to include `shared/`.

## Running Tests
```bash
cd services/<service_name>
pip install -e ../../shared/
pip install -r requirements.txt
PYTHONPATH=../../shared:. pytest tests/ -v
```

## Lint
No project-wide linter is configured yet. Follow standard Python conventions (PEP 8).

## Adding a New Service
1. Create `services/<name>/` with the standard structure (`app/`, `tests/`, `alembic/`, `Dockerfile`, `requirements.txt`).
2. Use the shared auth package for authentication.
3. Add Alembic migration in `alembic/versions/`.
4. Update `README.md` with the new service details.
