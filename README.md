# onboarding-diary-microservices
Microservices architecture for the Onboarding Diary Application

## Architecture

This project uses a microservices architecture with the following services:

| Service | Port | Description |
|---------|------|-------------|
| Task Service | 8002 | Task management (CRUD, filtering, stats) |

## Tech Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0 (async with asyncpg)
- **Validation**: Pydantic v2
- **Database**: PostgreSQL 16
- **Migrations**: Alembic
- **Containerization**: Docker / Docker Compose

## Project Structure

```
.
├── shared/                  # Shared utilities package
│   ├── auth.py              # JWT decode + FastAPI auth dependencies
│   ├── database.py          # SQLAlchemy engine/session factory
│   ├── errors.py            # Common error classes
│   ├── schemas.py           # Shared Pydantic schemas
│   └── pyproject.toml
├── services/
│   └── tasks/               # Task Service
│       ├── app/
│       │   ├── main.py      # FastAPI app entry point
│       │   ├── config.py    # Settings via pydantic-settings
│       │   ├── models.py    # SQLAlchemy models
│       │   ├── schemas.py   # Pydantic request/response schemas
│       │   ├── crud.py      # Database operations
│       │   ├── routes.py    # API route handlers
│       │   └── dependencies.py  # FastAPI dependencies
│       ├── alembic/         # Database migrations
│       ├── tests/           # Pytest test suite
│       ├── Dockerfile
│       └── requirements.txt
└── docker-compose.yml
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Running with Docker Compose

```bash
docker-compose up --build
```

The task service will be available at `http://localhost:8002`.

### Local Development

```bash
# Install shared package
pip install -e ./shared/

# Install task service dependencies
pip install -r services/tasks/requirements.txt

# Run the task service
cd services/tasks
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

### Running Tests

```bash
pip install pytest pytest-asyncio aiosqlite httpx

cd services/tasks
PYTHONPATH=$(pwd):$(pwd)/../.. python -m pytest tests/ -v
```

## API Endpoints (Task Service)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /health | Health check | No |
| GET | /api/tasks | List tasks (paginated, filtered) | Yes |
| GET | /api/tasks/{id} | Get single task | Yes |
| POST | /api/tasks | Create task | Yes |
| PUT | /api/tasks/{id} | Update task | Yes (owner) |
| DELETE | /api/tasks/{id} | Soft-delete task | Yes (owner) |
| GET | /api/tasks/user/{user_id} | List tasks by user | Yes (manager/admin) |
| GET | /api/tasks/stats/{user_id} | Task stats for user | Internal |

### Authentication

Services extract user info from gateway-set headers:
- `X-User-Id`, `X-User-Email`, `X-User-Role`

Falls back to JWT decode from `Authorization` header for direct testing.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | postgresql+asyncpg://postgres:postgres@task-db:5432/task_db | Database connection string |
| JWT_SECRET | dev-secret-key | Secret key for JWT validation |
