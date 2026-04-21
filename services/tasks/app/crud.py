from datetime import date as date_type

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import TaskEntry
from app.schemas import TaskCreate, TaskUpdate, TaskCategory, TaskStatus


async def create_task(db: AsyncSession, task_data: TaskCreate, user_id: str) -> TaskEntry:
    task = TaskEntry(
        user_id=user_id,
        date=task_data.date,
        title=task_data.title,
        description=task_data.description,
        category=task_data.category.value,
        status=task_data.status.value,
        priority=task_data.priority.value,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def get_task_by_id(db: AsyncSession, task_id: str) -> TaskEntry | None:
    result = await db.execute(select(TaskEntry).where(TaskEntry.id == task_id))
    return result.scalar_one_or_none()


async def list_tasks(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
    date_filter: date_type | None = None,
    category: TaskCategory | None = None,
    status: TaskStatus | None = None,
) -> tuple[list[TaskEntry], int]:
    query = select(TaskEntry).where(
        TaskEntry.user_id == user_id,
        TaskEntry.is_deleted == False,  # noqa: E712
    )
    count_query = select(func.count()).select_from(TaskEntry).where(
        TaskEntry.user_id == user_id,
        TaskEntry.is_deleted == False,  # noqa: E712
    )

    if date_filter is not None:
        query = query.where(TaskEntry.date == date_filter)
        count_query = count_query.where(TaskEntry.date == date_filter)
    if category is not None:
        query = query.where(TaskEntry.category == category.value)
        count_query = count_query.where(TaskEntry.category == category.value)
    if status is not None:
        query = query.where(TaskEntry.status == status.value)
        count_query = count_query.where(TaskEntry.status == status.value)

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    offset = (page - 1) * limit
    query = query.order_by(TaskEntry.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    tasks = list(result.scalars().all())

    return tasks, total


async def list_tasks_by_user(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[TaskEntry], int]:
    query = select(TaskEntry).where(
        TaskEntry.user_id == user_id,
        TaskEntry.is_deleted == False,  # noqa: E712
    )
    count_query = select(func.count()).select_from(TaskEntry).where(
        TaskEntry.user_id == user_id,
        TaskEntry.is_deleted == False,  # noqa: E712
    )

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    offset = (page - 1) * limit
    query = query.order_by(TaskEntry.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    tasks = list(result.scalars().all())

    return tasks, total


async def update_task(db: AsyncSession, task: TaskEntry, task_data: TaskUpdate) -> TaskEntry:
    update_fields = task_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        if value is not None:
            if hasattr(value, "value"):
                setattr(task, field, value.value)
            else:
                setattr(task, field, value)
    await db.commit()
    await db.refresh(task)
    return task


async def soft_delete_task(db: AsyncSession, task: TaskEntry) -> None:
    task.is_deleted = True
    await db.commit()


async def get_task_stats(db: AsyncSession, user_id: str) -> dict:
    base_filter = [TaskEntry.user_id == user_id, TaskEntry.is_deleted == False]  # noqa: E712

    total_result = await db.execute(
        select(func.count()).select_from(TaskEntry).where(*base_filter)
    )
    total = total_result.scalar()

    completed_result = await db.execute(
        select(func.count()).select_from(TaskEntry).where(
            *base_filter, TaskEntry.status == "Completed"
        )
    )
    completed = completed_result.scalar()

    in_progress_result = await db.execute(
        select(func.count()).select_from(TaskEntry).where(
            *base_filter, TaskEntry.status == "InProgress"
        )
    )
    in_progress = in_progress_result.scalar()

    blocked_result = await db.execute(
        select(func.count()).select_from(TaskEntry).where(
            *base_filter, TaskEntry.status == "Blocked"
        )
    )
    blocked = blocked_result.scalar()

    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "blocked": blocked,
    }
