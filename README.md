# Onboarding Diary Microservices

Microservices architecture for the Onboarding Diary Application — a platform for managing employee onboarding workflows, tasks, feedback, and progress tracking.

## Architecture

```
┌─────────────┐
│   Client    │
│  (React)    │
└──────┬──────┘
       │
┌──────▼──────┐
│ API Gateway │ :8000
│  (FastAPI)  │
└──────┬──────┘
       │
┌──────┴──────────────────────────────┐
│              Services               │
├─────────────┬───────────────────────┤
│ Auth :8001  │ Admin :8008           │
│             │                       │
│ (Future: Task, Issue, Feedback,     │
│  Note, Checklist, Analytics)        │
└─────────────┴───────────────────────┘
       │
┌──────▼──────┐
│ PostgreSQL  │ :5433
│  (auth_db)  │
└─────────────┘
```

## Tech Stack

- **Language:** Python 3.11+
- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2.0 (async)
- **Validation:** Pydantic v2
- **Migrations:** Alembic
- **Database:** PostgreSQL 16
- **Auth:** PyJWT + passlib[bcrypt]
- **Containerization:** Docker + Docker Compose
- **Testing:** pytest + httpx

## Project Structure

```
onboarding-diary-microservices/
├── docker-compose.yml          # Docker Compose for all services
├── .env.example                # Environment variable template
├── shared/                     # Shared Python package
│   ├── pyproject.toml
│   └── shared/
│       ├── auth.py             # JWT decode, get_current_user, require_roles
│       ├── errors.py           # ServiceError, error factories, exception handler
│       ├── schemas.py          # PaginatedResponse, ErrorResponse, HealthResponse
│       ├── database.py         # Async SQLAlchemy engine/session factory
│       └── middleware.py       # Correlation ID middleware
├── gateway/                    # API Gateway
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI app + JWT middleware
│       ├── config.py           # Service URL configuration
│       └── routes.py           # httpx reverse proxy
├── services/
│   ├── auth/                   # Auth Service
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── alembic.ini
│   │   ├── alembic/            # Database migrations
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── models.py       # User SQLAlchemy model
│   │   │   ├── schemas.py      # Pydantic request/response schemas
│   │   │   ├── crud.py         # DB operations
│   │   │   ├── routes.py       # Auth endpoints
│   │   │   └── dependencies.py
│   │   └── tests/
│   └── admin/                  # Admin Service
│       ├── Dockerfile
│       ├── requirements.txt
│       ├── app/
│       │   ├── main.py
│       │   ├── config.py
│       │   ├── models.py       # Shared User model (direct DB access)
│       │   ├── schemas.py
│       │   ├── routes.py       # Admin CRUD endpoints
│       │   └── dependencies.py
│       └── tests/
└── client/                     # Placeholder for frontend
    └── .gitkeep
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)

### Using Docker Compose

```bash
# Clone the repository
git clone https://github.com/aspriya/onboarding-diary-microservices.git
cd onboarding-diary-microservices

# Copy environment variables
cp .env.example .env

# Start all services
docker-compose up --build

# Services will be available at:
# Gateway:      http://localhost:8000
# Auth Service: http://localhost:8001
# Admin Service: http://localhost:8008
```

### Run Alembic Migrations (inside auth-service container)

```bash
docker-compose exec auth-service alembic upgrade head
```

### Local Development

```bash
# Install shared package
cd shared && pip install -e . && cd ..

# Install auth service dependencies
cd services/auth && pip install -r requirements.txt && cd ../..

# Install admin service dependencies
cd services/admin && pip install -r requirements.txt && cd ../..

# Install gateway dependencies
cd gateway && pip install -r requirements.txt && cd ..
```

### Running Tests

```bash
# Auth service tests
cd services/auth
pip install pytest pytest-asyncio httpx aiosqlite
pytest tests/ -v

# Admin service tests
cd services/admin
pip install pytest pytest-asyncio httpx aiosqlite
pytest tests/ -v
```

## API Endpoints

### Auth Service (port 8001)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| POST | /api/auth/register | Register new user | No |
| POST | /api/auth/login | Login | No |
| POST | /api/auth/logout | Logout | Yes |
| GET | /api/auth/me | Get profile | Yes |
| PUT | /api/auth/me | Update profile | Yes |
| GET | /api/auth/users/{id} | Get user by ID (internal) | No |
| GET | /api/auth/users/validate/{id} | Validate user (internal) | No |
| GET | /health | Health check | No |

### Admin Service (port 8008)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /api/admin/users | List users (paginated) | Admin |
| GET | /api/admin/users/{id} | Get user details | Admin |
| POST | /api/admin/users | Create user | Admin |
| PUT | /api/admin/users/{id} | Update user | Admin |
| DELETE | /api/admin/users/{id} | Deactivate user | Admin |
| GET | /health | Health check | No |

### Gateway (port 8000)

Proxies all `/api/*` requests to appropriate services. Validates JWT on all routes except `/api/auth/register`, `/api/auth/login`, and `/health`.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| JWT_SECRET | Secret key for JWT signing | your-secret-key-change-in-production |
| DATABASE_URL | PostgreSQL connection string | postgresql+asyncpg://postgres:postgres@auth-db:5432/auth_db |
| JWT_EXPIRES_DAYS | Token expiration in days | 7 |

## Development Notes

- The admin service currently shares the auth_db directly rather than making HTTP calls to the auth service. This simplifies development and can be refactored later.
- All services use the shared package for common auth, error handling, database, and middleware utilities.
- The gateway validates JWT tokens and injects `X-User-Id`, `X-User-Email`, `X-User-Role` headers into forwarded requests.
