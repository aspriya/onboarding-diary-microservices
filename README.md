# onboarding-diary-microservices
Microservices architecture for the Onboarding Diary Application

## Services

### Analytics Service (port 8007)
API Composition / Aggregator service that calls other microservices via HTTP to compose responses. No database of its own.

**Endpoints:**
- `GET /api/dashboard/summary` — Dashboard summary cards (tasks, issues, feedback, notes)
- `GET /api/dashboard/activity` — Recent activity feed across all entry types
- `GET /api/analytics/tasks/status` — Task status breakdown chart data
- `GET /api/analytics/tasks/category` — Task category breakdown chart data
- `GET /api/analytics/issues/severity` — Issue severity breakdown chart data
- `GET /api/analytics/feedback/type` — Feedback type breakdown chart data
- `GET /api/analytics/weekly-progress` — Weekly task progress chart data
- `GET /api/search` — Global search across all entry types
- `GET /api/reports/tasks/csv` — Export tasks as CSV
- `GET /api/reports/issues/csv` — Export issues as CSV
- `GET /api/reports/full` — Full JSON report with all data
- `GET /api/manager/recruits` — List all recruits (manager/admin only)
- `GET /api/manager/recruits/{id}/dashboard` — Per-recruit dashboard (manager/admin only)
- `GET /health` — Health check

**Running locally:**
```bash
cd services/analytics
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8007
```

**Running tests:**
```bash
cd services/analytics
pip install pytest pytest-asyncio
python -m pytest tests/ -v
```

**Docker build (from repo root):**
```bash
docker build -f services/analytics/Dockerfile -t analytics-service .
```

## Tech Stack
- Python 3.11+ / FastAPI / Pydantic v2 / httpx / Docker

## Shared Package
The `shared/` directory contains common utilities (auth helpers, token decoding) used across services.
