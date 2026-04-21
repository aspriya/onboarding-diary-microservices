from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.routes import router, get_db
from shared.database import Base, create_engine, create_session_factory
from shared.schemas import HealthResponse

engine = create_engine(settings.DATABASE_URL)
SessionLocal = create_session_factory(engine)


async def get_db_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Task Service",
    description="Task management service for Onboarding Diary",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.jwt_secret = settings.JWT_SECRET
app.dependency_overrides[get_db] = get_db_session
app.include_router(router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        service=settings.SERVICE_NAME,
        timestamp=datetime.now(timezone.utc),
    )
