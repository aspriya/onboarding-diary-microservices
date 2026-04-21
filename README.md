# onboarding-diary-microservices
Microservices architecture for the Onboarding Diary Application

## Architecture

```
shared/              # Shared Python package (database, auth, schemas, errors)
services/
  issues/            # Issue Service (port 8003)
```

## Services

### Issue Service (`services/issues/`)

Manages issue tracking for onboarding recruits.

**Tech Stack:** Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async) / PostgreSQL 16 / Alembic

**API Endpoints:**

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/api/issues` | List issues (paginated, filtered) | Yes |
| GET | `/api/issues/{id}` | Get single issue | Yes |
| POST | `/api/issues` | Create issue | Yes |
| PUT | `/api/issues/{id}` | Update issue | Yes (owner) |
| DELETE | `/api/issues/{id}` | Soft-delete issue | Yes (owner) |
| GET | `/api/issues/user/{user_id}` | List by user | Yes (manager/admin) |
| GET | `/api/issues/stats/{user_id}` | Issue stats | No |
| GET | `/health` | Health check | No |

**Running locally:**

```bash
# Install shared package
pip install -e shared/

# Install service dependencies
pip install -r services/issues/requirements.txt

# Run the service
cd services/issues
uvicorn app.main:app --host 0.0.0.0 --port 8003
```

**Running tests:**

```bash
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=services/issues:shared python -m pytest services/issues/tests/ -v
```

**Docker:**

```bash
docker build -f services/issues/Dockerfile -t issue-service .
docker run -p 8003:8003 -e DATABASE_URL=postgresql+asyncpg://... issue-service
```

## Shared Package (`shared/`)

Reusable utilities for all microservices:

- **database.py** - Async SQLAlchemy engine/session factory, DeclarativeBase
- **schemas.py** - PaginatedResponse[T], HealthResponse, ErrorResponse
- **auth.py** - JWT/header-based auth (X-User-Id/X-User-Email/X-User-Role), role checking
- **errors.py** - ServiceError class, error factories, exception handler
