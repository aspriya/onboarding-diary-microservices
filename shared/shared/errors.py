from fastapi import Request
from fastapi.responses import JSONResponse


class ServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def validation_error(detail: str = "Validation error") -> ServiceError:
    return ServiceError(status_code=422, detail=detail)


def unauthorized_error(detail: str = "Not authenticated") -> ServiceError:
    return ServiceError(status_code=401, detail=detail)


def forbidden_error(detail: str = "Insufficient permissions") -> ServiceError:
    return ServiceError(status_code=403, detail=detail)


def not_found_error(detail: str = "Resource not found") -> ServiceError:
    return ServiceError(status_code=404, detail=detail)


def conflict_error(detail: str = "Resource already exists") -> ServiceError:
    return ServiceError(status_code=409, detail=detail)


async def service_error_handler(request: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
    )
