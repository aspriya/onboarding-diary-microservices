# AGENTS.md

## Project Structure
- `shared/` — Installable Python package with common utilities (database, auth, schemas, errors)
- `services/feedback/` — Feedback microservice (FastAPI, port 8004)

## Tech Stack
- Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async with asyncpg) / Pydantic v2 / Alembic / PostgreSQL 16

## Conventions
- Use `Optional[X]` instead of `X | None` in type annotations for Pydantic models and FastAPI dependencies (runtime compatibility)
- All services use async SQLAlchemy with asyncpg for PostgreSQL
- Auth via gateway-injected headers: X-User-Id, X-User-Email, X-User-Role
- Soft deletes via `is_deleted` boolean column
- All list endpoints return `PaginatedResponse[T]` with page/limit/total/pages

## Build & Test
```bash
# Install shared package
pip install -e shared/

# Install service dependencies
pip install -r services/feedback/requirements.txt

# Run tests (requires aiosqlite for SQLite test backend)
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=.:services/feedback pytest services/feedback/tests/ -v
```

## Adding New Services
1. Create `services/<name>/` following the feedback service structure
2. Import shared utilities from `shared.database`, `shared.auth`, `shared.schemas`, `shared.errors`
3. Create Alembic migration in `services/<name>/alembic/versions/`
4. Add Dockerfile following the same pattern
