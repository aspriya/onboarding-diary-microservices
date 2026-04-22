"""Common middleware for correlation ID and logging."""

import logging
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("shared.middleware")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Adds a correlation ID to each request for tracing across services."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        request.state.correlation_id = correlation_id

        logger.info(
            "Request: %s %s [correlation_id=%s]",
            request.method,
            request.url.path,
            correlation_id,
        )

        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id

        logger.info(
            "Response: %s %s [status=%s, correlation_id=%s]",
            request.method,
            request.url.path,
            response.status_code,
            correlation_id,
        )

        return response
