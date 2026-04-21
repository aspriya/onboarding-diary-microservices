"""Standard error responses and exception handlers."""

from typing import Any

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class ServiceError(HTTPException):
    """Custom HTTP exception with structured error response."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Any = None,
    ):
        self.code = code
        self.message = message
        self.details = details
        super().__init__(status_code=status_code, detail=message)


def validation_error(details: Any = None) -> ServiceError:
    return ServiceError(
        status_code=422,
        code="VALIDATION_ERROR",
        message="Validation failed",
        details=details,
    )


def unauthorized_error(msg: str = "Unauthorized") -> ServiceError:
    return ServiceError(
        status_code=401,
        code="UNAUTHORIZED",
        message=msg,
    )


def forbidden_error(msg: str = "Forbidden") -> ServiceError:
    return ServiceError(
        status_code=403,
        code="FORBIDDEN",
        message=msg,
    )


def not_found_error(msg: str = "Not found") -> ServiceError:
    return ServiceError(
        status_code=404,
        code="NOT_FOUND",
        message=msg,
    )


def conflict_error(msg: str = "Conflict") -> ServiceError:
    return ServiceError(
        status_code=409,
        code="CONFLICT",
        message=msg,
    )


def forbidden(msg: str = "Forbidden") -> ServiceError:
    """Alias for forbidden_error for backward compatibility."""
    return forbidden_error(msg)


def not_found(msg: str = "Not found") -> ServiceError:
    """Alias for not_found_error for backward compatibility."""
    return not_found_error(msg)


async def service_error_handler(_request: Request, exc: ServiceError) -> JSONResponse:
    """FastAPI exception handler for ServiceError."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            }
        },
    )
