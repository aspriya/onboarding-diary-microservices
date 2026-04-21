# onboarding-diary-microservices

Microservices architecture for the Onboarding Diary Application.

## Tech Stack

- Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async with asyncpg) / Pydantic v2
- Alembic for migrations
- PostgreSQL 16
- Docker

## Project Structure

```
shared/                  # Shared utilities used by all services
  database.py            # Async SQLAlchemy engine, session factory, DeclarativeBase
  schemas.py             # PaginatedResponse[T], HealthResponse, ErrorResponse
  auth.py                # TokenData, get_current_user, require_roles
  errors.py              # ServiceError and error factories

services/
  notes/                 # Note Service (port 8005)
    app/                 # FastAPI application
    alembic/             # Database migrations
    tests/               # Pytest test suite
    Dockerfile
    requirements.txt
```

## Services

### Note Service

CRUD service for diary note entries with tag-based filtering and soft delete.

**Port:** 8005

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /api/notes | List notes (paginated, tag-filterable) | Yes |
| GET | /api/notes/{id} | Get single note | Yes |
| POST | /api/notes | Create note | Yes |
| PUT | /api/notes/{id} | Update note | Owner |
| DELETE | /api/notes/{id} | Soft-delete note | Owner |
| GET | /api/notes/user/{user_id} | List by user | Manager/Admin |
| GET | /api/notes/stats/{user_id} | Stats (internal) | No |
| GET | /health | Health check | No |

## Running Tests

```bash
cd services/notes
pip install -e ../../shared/
pip install -r requirements.txt
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=../.. python -m pytest tests/ -v
```

## Docker

Build from the repo root:

```bash
docker build -f services/notes/Dockerfile -t note-service .
```
