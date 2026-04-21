"""Service error classes and error factories."""

from fastapi import HTTPException, status


class ServiceError(HTTPException):
    """Base service error."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(status_code=status_code, detail=detail)


def not_found(resource: str = "Resource") -> ServiceError:
    """Create a 404 Not Found error."""
    return ServiceError(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found",
    )


def forbidden(detail: str = "Forbidden") -> ServiceError:
    """Create a 403 Forbidden error."""
    return ServiceError(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=detail,
    )


def bad_request(detail: str = "Bad request") -> ServiceError:
    """Create a 400 Bad Request error."""
    return ServiceError(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=detail,
    )


def unauthorized(detail: str = "Authentication required") -> ServiceError:
    """Create a 401 Unauthorized error."""
    return ServiceError(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
    )
