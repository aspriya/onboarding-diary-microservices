from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import IssueEntry
from app.schemas import IssueCreate, IssueUpdate


async def create_issue(db: AsyncSession, user_id: str, data: IssueCreate) -> IssueEntry:
    issue = IssueEntry(
        user_id=user_id,
        date=data.date,
        title=data.title,
        description=data.description,
        severity=data.severity.value,
        status=data.status.value,
        resolution_notes=data.resolution_notes,
    )
    db.add(issue)
    await db.commit()
    await db.refresh(issue)
    return issue


async def get_issue_by_id(db: AsyncSession, issue_id: str) -> IssueEntry | None:
    query = select(IssueEntry).where(
        IssueEntry.id == issue_id,
        IssueEntry.is_deleted == False,  # noqa: E712
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def list_issues(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    severity: str | None = None,
) -> tuple[list[IssueEntry], int]:
    query = select(IssueEntry).where(
        IssueEntry.user_id == user_id,
        IssueEntry.is_deleted == False,  # noqa: E712
    )

    if status:
        query = query.where(IssueEntry.status == status)
    if severity:
        query = query.where(IssueEntry.severity == severity)

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(IssueEntry.date.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    items = list(result.scalars().all())

    return items, total


async def list_issues_by_user(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[IssueEntry], int]:
    query = select(IssueEntry).where(
        IssueEntry.user_id == user_id,
        IssueEntry.is_deleted == False,  # noqa: E712
    )

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(IssueEntry.date.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    items = list(result.scalars().all())

    return items, total


async def update_issue(db: AsyncSession, issue: IssueEntry, data: IssueUpdate) -> IssueEntry:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(value, "value"):
            value = value.value
        setattr(issue, key, value)

    await db.commit()
    await db.refresh(issue)
    return issue


async def soft_delete_issue(db: AsyncSession, issue: IssueEntry) -> IssueEntry:
    issue.is_deleted = True
    await db.commit()
    await db.refresh(issue)
    return issue


async def get_issue_stats(db: AsyncSession, user_id: str) -> dict:
    base_query = select(func.count()).where(
        IssueEntry.user_id == user_id,
        IssueEntry.is_deleted == False,  # noqa: E712
    )
    total_result = await db.execute(base_query)
    total = total_result.scalar() or 0

    open_query = base_query.where(IssueEntry.status == "Open")
    open_result = await db.execute(open_query)
    open_count = open_result.scalar() or 0

    resolved_query = select(func.count()).where(
        IssueEntry.user_id == user_id,
        IssueEntry.is_deleted == False,  # noqa: E712
        IssueEntry.status == "Resolved",
    )
    resolved_result = await db.execute(resolved_query)
    resolved_count = resolved_result.scalar() or 0

    return {"total": total, "open": open_count, "resolved": resolved_count}
