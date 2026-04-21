# onboarding-diary-microservices
Microservices architecture for the Onboarding Diary Application

## Architecture

```
shared/                  # Shared utilities (database, auth, schemas, errors)
services/
  feedback/              # Feedback Service (port 8004)
```

## Services

### Feedback Service
Manages feedback entries for the onboarding process.

- **Port**: 8004
- **Tech**: Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async) / PostgreSQL 16
- **Database**: `feedback_db`

#### API Endpoints

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /health | Health check | No |
| POST | /api/feedback | Create feedback | Yes |
| GET | /api/feedback | List feedback (paginated) | Yes |
| GET | /api/feedback/{id} | Get single feedback | Yes |
| PUT | /api/feedback/{id} | Update feedback | Owner |
| DELETE | /api/feedback/{id} | Soft-delete feedback | Owner |
| GET | /api/feedback/user/{user_id} | List by user | Manager/Admin |
| GET | /api/feedback/stats/{user_id} | Stats (internal) | No |

#### Query Parameters (GET /api/feedback)
- `page` (default 1), `limit` (default 20, max 50), `type` (optional filter: Positive, Suggestion, Concern)

## Shared Package

The `shared/` package provides common utilities:
- `database.py` — async SQLAlchemy engine, session factory, DeclarativeBase
- `schemas.py` — PaginatedResponse[T], HealthResponse, ErrorResponse
- `auth.py` — TokenData model, get_current_user (reads X-User-Id/X-User-Email/X-User-Role headers), require_roles
- `errors.py` — ServiceError, error factories (not_found, forbidden, bad_request, unauthorized)

## Development

### Prerequisites
- Python 3.11+
- PostgreSQL 16

### Run Tests
```bash
pip install -e shared/
pip install -r services/feedback/requirements.txt
pip install pytest pytest-asyncio aiosqlite httpx
PYTHONPATH=.:services/feedback pytest services/feedback/tests/ -v
```

### Run Service
```bash
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/feedback_db \
uvicorn app.main:app --host 0.0.0.0 --port 8004
```

### Docker
```bash
docker build -f services/feedback/Dockerfile -t feedback-service .
docker run -p 8004:8004 -e DATABASE_URL=... feedback-service
```

### Migrations
```bash
cd services/feedback
alembic upgrade head
```
