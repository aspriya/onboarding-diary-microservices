"""API routes for the Feedback service."""

from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared.auth import TokenData, get_current_user, require_roles
from shared.errors import forbidden, not_found
from shared.schemas import PaginatedResponse

from . import crud
from .dependencies import get_db
from .schemas import (
    FeedbackCreate,
    FeedbackResponse,
    FeedbackStats,
    FeedbackUpdate,
)

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=201)
async def create_feedback(
    data: FeedbackCreate,
    current_user: Annotated[TokenData, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeedbackResponse:
    """Create a new feedback entry."""
    entry = await crud.create_feedback(db, current_user.user_id, data)
    return FeedbackResponse.model_validate(entry)


@router.get("", response_model=PaginatedResponse[FeedbackResponse])
async def list_feedback(
    current_user: Annotated[TokenData, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    type: Optional[str] = Query(default=None),
) -> PaginatedResponse[FeedbackResponse]:
    """List feedback entries with pagination. Recruits see own only."""
    user_id = None
    if current_user.role not in ("manager", "admin"):
        user_id = current_user.user_id

    result = await crud.list_feedback(
        db, user_id=user_id, feedback_type=type, page=page, limit=limit
    )
    return PaginatedResponse[FeedbackResponse](
        data=[FeedbackResponse.model_validate(i) for i in result["items"]],
        total=result["total"],
        page=result["page"],
        limit=result["limit"],
        total_pages=result["pages"],
    )


@router.get("/stats/{user_id}", response_model=FeedbackStats)
async def get_stats(
    user_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeedbackStats:
    """Get feedback stats for a user (internal, no auth)."""
    total = await crud.get_feedback_stats(db, user_id)
    return FeedbackStats(total=total)


@router.get("/user/{user_id}", response_model=PaginatedResponse[FeedbackResponse])
async def list_feedback_by_user(
    user_id: str,
    current_user: Annotated[
        TokenData, Depends(require_roles("manager", "admin"))
    ],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    type: Optional[str] = Query(default=None),
) -> PaginatedResponse[FeedbackResponse]:
    """List feedback by user ID. Requires manager or admin role."""
    result = await crud.list_feedback(
        db, user_id=user_id, feedback_type=type, page=page, limit=limit
    )
    return PaginatedResponse[FeedbackResponse](
        data=[FeedbackResponse.model_validate(i) for i in result["items"]],
        total=result["total"],
        page=result["page"],
        limit=result["limit"],
        total_pages=result["pages"],
    )


@router.get("/{feedback_id}", response_model=FeedbackResponse)
async def get_feedback(
    feedback_id: str,
    current_user: Annotated[TokenData, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeedbackResponse:
    """Get a single feedback entry."""
    entry = await crud.get_feedback_by_id(db, feedback_id)
    if not entry:
        raise not_found("Feedback entry")
    if current_user.role not in ("manager", "admin") and entry.user_id != current_user.user_id:
        raise forbidden("You can only view your own feedback")
    return FeedbackResponse.model_validate(entry)


@router.put("/{feedback_id}", response_model=FeedbackResponse)
async def update_feedback(
    feedback_id: str,
    data: FeedbackUpdate,
    current_user: Annotated[TokenData, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeedbackResponse:
    """Update a feedback entry. Only the owner can update."""
    entry = await crud.get_feedback_by_id(db, feedback_id)
    if not entry:
        raise not_found("Feedback entry")
    if entry.user_id != current_user.user_id:
        raise forbidden("You can only update your own feedback")
    updated = await crud.update_feedback(db, entry, data)
    return FeedbackResponse.model_validate(updated)


@router.delete("/{feedback_id}", response_model=FeedbackResponse)
async def delete_feedback(
    feedback_id: str,
    current_user: Annotated[TokenData, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FeedbackResponse:
    """Soft-delete a feedback entry. Only the owner can delete."""
    entry = await crud.get_feedback_by_id(db, feedback_id)
    if not entry:
        raise not_found("Feedback entry")
    if entry.user_id != current_user.user_id:
        raise forbidden("You can only delete your own feedback")
    deleted = await crud.soft_delete_feedback(db, entry)
    return FeedbackResponse.model_validate(deleted)
