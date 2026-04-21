# onboarding-diary-microservices
Microservices architecture for the Onboarding Diary Application

## Services

### Checklist Service (`services/checklists/`)
Manages onboarding checklist templates and assigned checklists for recruits.

- **Port**: 8006
- **Tech**: Python 3.11+ / FastAPI / SQLAlchemy 2.0 (async) / PostgreSQL 16
- **API Prefix**: `/api/checklists`

#### Endpoints

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/api/checklists/templates` | List active templates | Any authenticated |
| GET | `/api/checklists/templates/{id}` | Get template with items | Any authenticated |
| POST | `/api/checklists/templates` | Create template | Admin only |
| PUT | `/api/checklists/templates/{id}` | Update template | Admin only |
| DELETE | `/api/checklists/templates/{id}` | Soft-delete template | Admin only |
| POST | `/api/checklists/assign` | Assign template to recruit | Manager/Admin |
| GET | `/api/checklists/mine` | Get my assigned checklists | Any authenticated |
| GET | `/api/checklists/mine/{id}` | Get specific assigned checklist | Owner |
| PATCH | `/api/checklists/{id}/items/{item_id}` | Toggle item completion | Owner |
| GET | `/health` | Health check | None |

#### Running Locally
```bash
cd services/checklists
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8006
```

#### Running Tests
```bash
cd services/checklists
PYTHONPATH=../../shared:. pytest tests/ -v
```

## Shared Package (`shared/`)
Common utilities shared across services (auth header extraction, role enforcement).

```bash
pip install -e shared/
```
