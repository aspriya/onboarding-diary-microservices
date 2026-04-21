"""Auth service FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import router
from shared.database import AsyncSessionFactory, create_async_engine_from_url
from shared.errors import ServiceError, service_error_handler
from shared.middleware import CorrelationIdMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine_from_url(settings.database_url)
    app.state.db_session_factory = AsyncSessionFactory(engine)
    app.state.jwt_secret = settings.jwt_secret
    yield
    await engine.dispose()


app = FastAPI(
    title="Auth Service",
    description="Authentication and user management service",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(CorrelationIdMiddleware)

app.add_exception_handler(ServiceError, service_error_handler)

app.include_router(router)
