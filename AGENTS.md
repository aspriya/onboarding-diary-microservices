# AGENTS.md

## Project Overview

Microservices architecture for the Onboarding Diary Application using Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16, and Docker.

## Repository Layout

- `shared/` — Installable Python package with common utilities (database, auth, schemas, errors). Install with `pip install -e shared/`.
- `services/<name>/` — Each microservice lives in its own directory with its own `app/`, `alembic/`, `tests/`, `Dockerfile`, and `requirements.txt`.

## Conventions

- **Async everywhere**: All database access uses SQLAlchemy async sessions with asyncpg.
- **Pydantic v2**: Use `ConfigDict(from_attributes=True)` for ORM model serialization. Use `Optional[X]` instead of `X | None` for Pydantic model fields.
- **Auth**: Services read `X-User-Id`, `X-User-Email`, `X-User-Role` headers (set by API gateway). Falls back to JWT Bearer token.
- **Soft delete**: Records use `is_deleted` boolean flag instead of hard deletes.
- **Tags**: Stored as PostgreSQL `ARRAY(String)` columns. Use `from sqlalchemy.dialects.postgresql import ARRAY`.

## Running Tests

Tests use SQLite (aiosqlite) with JSON columns substituted for PostgreSQL ARRAY columns.

```bash
cd services/<service>
pip install -e ../../shared/
pip install -r requirements.txt
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=../.. python -m pytest tests/ -v
```

## Build

```bash
docker build -f services/<service>/Dockerfile -t <service-name> .
```
