# AGENTS.md

## Project Overview
Microservices architecture for the Onboarding Diary Application using Python/FastAPI.

## Tech Stack
- Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async with asyncpg) / Pydantic v2
- PostgreSQL 16 / Alembic for migrations / Docker

## Repository Structure
- `shared/` — Shared Python package installed via `pip install -e shared/`
- `services/issues/` — Issue Service (port 8003)

## Conventions
- Each service has its own `app/`, `alembic/`, `tests/`, `Dockerfile`, and `requirements.txt`
- Auth via gateway headers (`X-User-Id`, `X-User-Email`, `X-User-Role`) with JWT fallback
- Soft deletes (`is_deleted` flag) instead of hard deletes
- Async SQLAlchemy sessions throughout
- Pydantic v2 with `ConfigDict(from_attributes=True)` for ORM models
- Use `Optional[T]` syntax (not `T | None`) for Pydantic fields to avoid type evaluation issues

## Running Tests
```bash
pip install -e shared/
pip install -r services/issues/requirements.txt
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=services/issues:shared python -m pytest services/issues/tests/ -v
```

## Adding a New Service
1. Create `services/<name>/` with the standard structure
2. Import shared utilities from the `shared` package
3. Add Alembic migration in `alembic/versions/`
4. Add Dockerfile and requirements.txt
5. Update README.md with new service documentation
