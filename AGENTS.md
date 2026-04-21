# AGENTS.md — Onboarding Diary Microservices

## Project Overview

This is a microservices-based Onboarding Diary Application built with Python/FastAPI. It uses an API Gateway pattern with individual services behind it.

## Conventions

### Language & Framework
- Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2
- All database access is async via `asyncpg`
- Use `pydantic-settings` for configuration (BaseSettings)

### Project Layout
- `shared/` — installable Python package with common auth, errors, schemas, database, and middleware
- `gateway/` — API Gateway that proxies and validates JWT
- `services/<name>/` — each microservice with its own `app/`, `tests/`, `Dockerfile`, and `requirements.txt`
- `client/` — placeholder for the React frontend (not yet implemented)

### Code Style
- Use type hints everywhere
- Pydantic v2 models with `model_config = {"from_attributes": True}` for ORM models
- Use `field_validator` (not `validator`) for Pydantic v2
- Async functions for all route handlers and DB operations
- FastAPI dependency injection for DB sessions and auth

### Authentication
- JWT tokens signed with HS256
- `shared.auth.get_current_user` dependency extracts Bearer token
- `shared.auth.require_roles(*roles)` for role-based access control
- Roles: `recruit`, `manager`, `admin`

### Error Handling
- Use `shared.errors.ServiceError` and factory functions (`not_found_error`, `conflict_error`, etc.)
- Standard error response format: `{"error": {"code": "...", "message": "...", "details": ...}}`

### Database
- PostgreSQL 16 via asyncpg
- Alembic for migrations (async-configured)
- Each service gets its own database (currently auth_db is shared between auth and admin)
- Use `shared.database.AsyncSessionFactory` for session management

### Docker
- Each service has its own Dockerfile; build context is the repo root
- `docker-compose.yml` orchestrates all services
- Services communicate via Docker network hostnames

### Testing
- pytest + pytest-asyncio + httpx AsyncClient
- SQLite (aiosqlite) for test databases
- Test fixtures in `conftest.py` with isolated DB per test

### Branch Naming
- Feature branches: `devin/<timestamp>-<description>` or `devin/<description>`

## Build & Test Commands

```bash
# Run auth tests
cd services/auth && pytest tests/ -v

# Run admin tests
cd services/admin && pytest tests/ -v

# Start all services
docker-compose up --build

# Run migrations
docker-compose exec auth-service alembic upgrade head
```

## Key Architectural Decisions

1. **Admin service shares auth_db directly** (not via HTTP) for simplicity in v1. TODO: refactor to HTTP calls.
2. **Gateway validates JWT** and injects user headers (`X-User-Id`, `X-User-Email`, `X-User-Role`) into proxied requests.
3. **Shared package** is installed as editable (`pip install -e`) in each service's Docker image.
4. **Correlation ID middleware** traces requests across services via `X-Correlation-ID` header.
