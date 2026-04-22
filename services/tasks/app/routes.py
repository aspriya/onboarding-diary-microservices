import math
from datetime import date as date_type
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import (
    create_task,
    get_task_by_id,
    list_tasks,
    list_tasks_by_user,
    update_task,
    soft_delete_task,
    get_task_stats,
)
from app.dependencies import get_current_user_from_headers
from app.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskStats,
    TaskCategory,
    TaskStatus,
)
from shared.auth import TokenData
from shared.errors import ServiceError
from shared.schemas import PaginatedResponse

router = APIRouter()


async def get_db():
    raise NotImplementedError("Must be overridden at startup")


@router.get("/api/tasks", response_model=PaginatedResponse[TaskResponse])
async def list_user_tasks(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    date_filter: Optional[date_type] = Query(default=None, alias="date"),
    category: Optional[TaskCategory] = Query(default=None),
    status: Optional[TaskStatus] = Query(default=None),
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    tasks, total = await list_tasks(
        db, user.user_id, page, limit, date_filter, category, status
    )
    total_pages = math.ceil(total / limit) if total > 0 else 0
    return PaginatedResponse(
        data=[TaskResponse.model_validate(t) for t in tasks],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages,
    )


@router.get("/api/tasks/stats/{user_id}", response_model=TaskStats)
async def task_stats(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    stats = await get_task_stats(db, user_id)
    return TaskStats(**stats)


@router.get("/api/tasks/user/{user_id}", response_model=PaginatedResponse[TaskResponse])
async def list_tasks_for_user(
    user_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    if user.role not in ("manager", "admin"):
        raise ServiceError(403, "FORBIDDEN", "Only managers and admins can view other users' tasks")
    tasks, total = await list_tasks_by_user(db, user_id, page, limit)
    total_pages = math.ceil(total / limit) if total > 0 else 0
    return PaginatedResponse(
        data=[TaskResponse.model_validate(t) for t in tasks],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages,
    )


@router.get("/api/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    task = await get_task_by_id(db, task_id)
    if task is None or task.is_deleted:
        raise ServiceError(404, "NOT_FOUND", "Task not found")
    if user.role == "recruit" and task.user_id != user.user_id:
        raise ServiceError(403, "FORBIDDEN", "You can only view your own tasks")
    return TaskResponse.model_validate(task)


@router.post("/api/tasks", response_model=TaskResponse, status_code=201)
async def create_new_task(
    task_data: TaskCreate,
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    task = await create_task(db, task_data, user.user_id)
    return TaskResponse.model_validate(task)


@router.put("/api/tasks/{task_id}", response_model=TaskResponse)
async def update_existing_task(
    task_id: str,
    task_data: TaskUpdate,
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    task = await get_task_by_id(db, task_id)
    if task is None or task.is_deleted:
        raise ServiceError(404, "NOT_FOUND", "Task not found")
    if task.user_id != user.user_id:
        raise ServiceError(403, "FORBIDDEN", "You can only update your own tasks")
    updated = await update_task(db, task, task_data)
    return TaskResponse.model_validate(updated)


@router.delete("/api/tasks/{task_id}")
async def delete_task(
    task_id: str,
    user: TokenData = Depends(get_current_user_from_headers),
    db: AsyncSession = Depends(get_db),
):
    task = await get_task_by_id(db, task_id)
    if task is None or task.is_deleted:
        raise ServiceError(404, "NOT_FOUND", "Task not found")
    if task.user_id != user.user_id:
        raise ServiceError(403, "FORBIDDEN", "You can only delete your own tasks")
    await soft_delete_task(db, task)
    return {"message": "Task deleted"}
