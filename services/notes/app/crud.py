from typing import Optional
from uuid import uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import NoteEntry
from .schemas import NoteCreate, NoteUpdate


def _tags_overlap_filter(tags: list[str]):
    """Build a filter for notes whose tags overlap with the given list.

    Uses PostgreSQL ARRAY overlap when available, falls back to JSON
    contains checks for SQLite (used in tests).
    """
    try:
        return NoteEntry.tags.overlap(tags)
    except AttributeError:
        return or_(*(NoteEntry.tags.contains(tag) for tag in tags))


async def create_note(
    db: AsyncSession, note_data: NoteCreate, user_id: str
) -> NoteEntry:
    note = NoteEntry(
        id=str(uuid4()),
        user_id=user_id,
        date=note_data.date,
        title=note_data.title,
        content=note_data.content,
        tags=note_data.tags,
    )
    db.add(note)
    await db.flush()
    await db.refresh(note)
    return note


async def get_note_by_id(db: AsyncSession, note_id: str) -> Optional[NoteEntry]:
    stmt = select(NoteEntry).where(
        NoteEntry.id == note_id, NoteEntry.is_deleted == False  # noqa: E712
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_notes(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
    tags: Optional[list[str]] = None,
) -> tuple[list[NoteEntry], int]:
    base = select(NoteEntry).where(
        NoteEntry.user_id == user_id, NoteEntry.is_deleted == False  # noqa: E712
    )

    if tags:
        base = base.where(_tags_overlap_filter(tags))

    count_stmt = select(func.count()).select_from(base.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    offset = (page - 1) * limit
    items_stmt = base.order_by(NoteEntry.date.desc()).offset(offset).limit(limit)
    items_result = await db.execute(items_stmt)
    items = list(items_result.scalars().all())

    return items, total


async def list_notes_by_user(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[NoteEntry], int]:
    base = select(NoteEntry).where(
        NoteEntry.user_id == user_id, NoteEntry.is_deleted == False  # noqa: E712
    )

    count_stmt = select(func.count()).select_from(base.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    offset = (page - 1) * limit
    items_stmt = base.order_by(NoteEntry.date.desc()).offset(offset).limit(limit)
    items_result = await db.execute(items_stmt)
    items = list(items_result.scalars().all())

    return items, total


async def update_note(
    db: AsyncSession, note: NoteEntry, note_data: NoteUpdate
) -> NoteEntry:
    update_dict = note_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(note, key, value)
    await db.flush()
    await db.refresh(note)
    return note


async def soft_delete_note(db: AsyncSession, note: NoteEntry) -> NoteEntry:
    note.is_deleted = True
    await db.flush()
    await db.refresh(note)
    return note


async def get_user_note_count(db: AsyncSession, user_id: str) -> int:
    stmt = select(func.count()).where(
        NoteEntry.user_id == user_id, NoteEntry.is_deleted == False  # noqa: E712
    )
    result = await db.execute(stmt)
    return result.scalar_one()
