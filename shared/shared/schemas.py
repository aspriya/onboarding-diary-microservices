"""Common Pydantic models used across services."""

import math
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    data: list[T]
    total: int
    page: int
    limit: int
    total_pages: int

    @classmethod
    def create(cls, data: list[T], total: int, page: int, limit: int) -> "PaginatedResponse[T]":
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        return cls(
            data=data,
            total=total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        )


class ErrorResponse(BaseModel):
    error: dict


class HealthResponse(BaseModel):
    status: str = "healthy"
    service: str
    timestamp: datetime | None = None
