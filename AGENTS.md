# AGENTS.md

## Project Overview

Onboarding Diary Microservices - a microservices-based application for tracking onboarding tasks and progress.

## Tech Stack

- Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async) / Pydantic v2 / Alembic
- PostgreSQL 16 / Docker

## Repository Structure

- `shared/` - Installable Python package with common utilities (auth, database, schemas, errors)
- `services/tasks/` - Task management microservice (port 8002)
- `docker-compose.yml` - Container orchestration

## Build & Run

```bash
# Docker
docker-compose up --build

# Local dev
pip install -e ./shared/
pip install -r services/tasks/requirements.txt
cd services/tasks && uvicorn app.main:app --port 8002 --reload
```

## Testing

```bash
cd services/tasks
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=$(pwd):$(pwd)/../.. python -m pytest tests/ -v
```

Tests use SQLite in-memory with aiosqlite. Auth is tested via `X-User-*` headers.

## Conventions

- Each service has its own Dockerfile with build context at repo root
- Shared package is installed via `pip install -e /app/shared/` in Dockerfiles
- Services use gateway headers (`X-User-Id`, `X-User-Email`, `X-User-Role`) for auth
- Soft delete pattern: `is_deleted` boolean column
- Alembic migrations live inside each service directory
- Enum values use PascalCase (e.g., `NotStarted`, `InProgress`)

## Adding a New Service

1. Create `services/<name>/` with the same structure as `services/tasks/`
2. Add service + database to `docker-compose.yml`
3. Install `shared/` package in the service Dockerfile
4. Update this file and README.md
