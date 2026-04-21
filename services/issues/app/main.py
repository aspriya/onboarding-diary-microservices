from fastapi import FastAPI

from app.config import settings
from app.routes import router
from shared.errors import ServiceError, service_error_handler
from shared.schemas import HealthResponse

app = FastAPI(title="Issue Service", version="1.0.0")

app.add_exception_handler(ServiceError, service_error_handler)
app.state.jwt_secret = settings.JWT_SECRET

app.include_router(router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", service=settings.SERVICE_NAME)
