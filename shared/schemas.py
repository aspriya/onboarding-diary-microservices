"""Shared Pydantic schemas used across microservices."""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    limit: int
    pages: int


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "healthy"
    service: str


class ErrorResponse(BaseModel):
    """Standard error response."""

    detail: str
    status_code: int
