import math
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared.auth import TokenData, get_current_user, require_roles
from shared.errors import forbidden, not_found
from shared.schemas import PaginatedResponse

from . import crud
from .dependencies import get_db
from .schemas import NoteCreate, NoteResponse, NoteStats, NoteUpdate

router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.get("", response_model=PaginatedResponse[NoteResponse])
async def list_notes(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[TokenData, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    tags: Optional[str] = Query(default=None),
):
    tag_list: Optional[list[str]] = None
    if tags:
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]

    items, total = await crud.list_notes(
        db, user_id=current_user.user_id, page=page, limit=limit, tags=tag_list
    )
    return PaginatedResponse[NoteResponse](
        data=[NoteResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if total else 0,
    )


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[TokenData, Depends(get_current_user)],
):
    note = await crud.get_note_by_id(db, note_id)
    if not note:
        raise not_found("Note")
    if current_user.role == "recruit" and note.user_id != current_user.user_id:
        raise forbidden("You can only view your own notes")
    return NoteResponse.model_validate(note)


@router.post("", response_model=NoteResponse, status_code=201)
async def create_note(
    note_data: NoteCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[TokenData, Depends(get_current_user)],
):
    note = await crud.create_note(db, note_data, user_id=current_user.user_id)
    return NoteResponse.model_validate(note)


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: str,
    note_data: NoteUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[TokenData, Depends(get_current_user)],
):
    note = await crud.get_note_by_id(db, note_id)
    if not note:
        raise not_found("Note")
    if note.user_id != current_user.user_id:
        raise forbidden("You can only update your own notes")
    updated = await crud.update_note(db, note, note_data)
    return NoteResponse.model_validate(updated)


@router.delete("/{note_id}", response_model=NoteResponse)
async def delete_note(
    note_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[TokenData, Depends(get_current_user)],
):
    note = await crud.get_note_by_id(db, note_id)
    if not note:
        raise not_found("Note")
    if note.user_id != current_user.user_id:
        raise forbidden("You can only delete your own notes")
    deleted = await crud.soft_delete_note(db, note)
    return NoteResponse.model_validate(deleted)


@router.get(
    "/user/{user_id}",
    response_model=PaginatedResponse[NoteResponse],
    dependencies=[Depends(require_roles("manager", "admin"))],
)
async def list_notes_by_user(
    user_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
):
    items, total = await crud.list_notes_by_user(db, user_id=user_id, page=page, limit=limit)
    return PaginatedResponse[NoteResponse](
        data=[NoteResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if total else 0,
    )


@router.get("/stats/{user_id}", response_model=NoteStats)
async def get_stats(
    user_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    total = await crud.get_user_note_count(db, user_id)
    return NoteStats(total=total)
