"""CRUD operations for FeedbackEntry."""

import math
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import FeedbackEntry
from .schemas import FeedbackCreate, FeedbackUpdate


async def create_feedback(
    db: AsyncSession, user_id: str, data: FeedbackCreate
) -> FeedbackEntry:
    """Create a new feedback entry."""
    entry = FeedbackEntry(
        user_id=user_id,
        date=data.date,
        subject=data.subject,
        type=data.type.value,
        details=data.details,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return entry


async def get_feedback_by_id(db: AsyncSession, feedback_id: str) -> Optional[FeedbackEntry]:
    """Get a single feedback entry by ID (excluding soft-deleted)."""
    stmt = select(FeedbackEntry).where(
        FeedbackEntry.id == feedback_id,
        FeedbackEntry.is_deleted.is_(False),
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_feedback(
    db: AsyncSession,
    user_id: Optional[str] = None,
    feedback_type: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
) -> dict:
    """List feedback entries with pagination and optional type filter."""
    stmt = select(FeedbackEntry).where(FeedbackEntry.is_deleted.is_(False))
    count_stmt = select(func.count(FeedbackEntry.id)).where(
        FeedbackEntry.is_deleted.is_(False)
    )

    if user_id:
        stmt = stmt.where(FeedbackEntry.user_id == user_id)
        count_stmt = count_stmt.where(FeedbackEntry.user_id == user_id)

    if feedback_type:
        stmt = stmt.where(FeedbackEntry.type == feedback_type)
        count_stmt = count_stmt.where(FeedbackEntry.type == feedback_type)

    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    offset = (page - 1) * limit
    stmt = stmt.order_by(FeedbackEntry.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(stmt)
    items = list(result.scalars().all())

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": math.ceil(total / limit) if limit > 0 else 0,
    }


async def update_feedback(
    db: AsyncSession, entry: FeedbackEntry, data: FeedbackUpdate
) -> FeedbackEntry:
    """Update a feedback entry with partial data."""
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key == "type" and value is not None:
            value = value.value if hasattr(value, "value") else value
        setattr(entry, key, value)
    await db.commit()
    await db.refresh(entry)
    return entry


async def soft_delete_feedback(db: AsyncSession, entry: FeedbackEntry) -> FeedbackEntry:
    """Soft-delete a feedback entry."""
    entry.is_deleted = True
    await db.commit()
    await db.refresh(entry)
    return entry


async def get_feedback_stats(db: AsyncSession, user_id: str) -> int:
    """Get total feedback count for a user."""
    stmt = select(func.count(FeedbackEntry.id)).where(
        FeedbackEntry.user_id == user_id,
        FeedbackEntry.is_deleted.is_(False),
    )
    result = await db.execute(stmt)
    return result.scalar_one()
