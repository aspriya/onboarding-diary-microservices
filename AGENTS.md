# Agents Guide

## Repository Structure
```
shared/                    # Common utilities shared across services
services/analytics/        # Analytics aggregator service (port 8007)
```

## Conventions
- **Framework**: FastAPI with Pydantic v2 models
- **HTTP Client**: httpx (async) for inter-service communication
- **Auth**: Header-based (X-User-Id, X-User-Email, X-User-Role) forwarded from API gateway
- **Config**: pydantic-settings with `ConfigDict(env_file=".env")`
- **Testing**: pytest + pytest-asyncio with mocked httpx calls

## Build & Test Commands
```bash
# Install dependencies
cd services/analytics && pip install -r requirements.txt

# Run tests
cd services/analytics && python -m pytest tests/ -v

# Docker build (from repo root)
docker build -f services/analytics/Dockerfile -t analytics-service .
```

## Architecture Decisions
- Analytics service has no database; it aggregates data from other services via HTTP
- Uses `asyncio.gather()` for parallel downstream calls
- Graceful degradation: returns default/zero values if a downstream service is unreachable
- Recruits are restricted to their own data; managers/admins can view any user's data
