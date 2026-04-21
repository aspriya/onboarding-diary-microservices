from fastapi import HTTPException, status


class ServiceError(HTTPException):
    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


def not_found(resource: str = "Resource") -> ServiceError:
    return ServiceError(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found",
    )


def forbidden(detail: str = "Forbidden") -> ServiceError:
    return ServiceError(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=detail,
    )


def bad_request(detail: str = "Bad request") -> ServiceError:
    return ServiceError(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=detail,
    )
