"""Feedback service FastAPI application entry point."""

from fastapi import FastAPI

from shared.schemas import HealthResponse

from .config import settings
from .routes import router

app = FastAPI(
    title="Feedback Service",
    description="Feedback management for Onboarding Diary",
    version="1.0.0",
)

app.state.jwt_secret = settings.JWT_SECRET
app.include_router(router)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(service=settings.SERVICE_NAME)
