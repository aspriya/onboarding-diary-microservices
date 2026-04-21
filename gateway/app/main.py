"""API Gateway FastAPI application."""

from datetime import datetime, timezone

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.config import settings
from app.routes import PUBLIC_PATHS, router
from shared.schemas import HealthResponse


class JWTValidationMiddleware(BaseHTTPMiddleware):
    """Validates JWT tokens and injects user headers into forwarded requests."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        path = request.url.path

        if path in PUBLIC_PATHS or path == "/health" or path.startswith("/health"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return Response(
                content='{"error": {"code": "UNAUTHORIZED", "message": "Missing or invalid Authorization header"}}',
                status_code=401,
                media_type="application/json",
            )

        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
            request.state.user_id = payload.get("user_id", "")
            request.state.user_email = payload.get("email", "")
            request.state.user_role = payload.get("role", "")
        except JWTError:
            return Response(
                content='{"error": {"code": "UNAUTHORIZED", "message": "Invalid or expired token"}}',
                status_code=401,
                media_type="application/json",
            )

        return await call_next(request)


app = FastAPI(
    title="API Gateway",
    description="API Gateway for Onboarding Diary Microservices",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(JWTValidationMiddleware)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        service=settings.service_name,
        timestamp=datetime.now(timezone.utc),
    )


app.include_router(router)
