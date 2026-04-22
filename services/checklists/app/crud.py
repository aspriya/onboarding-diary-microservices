from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models import (
    AssignedChecklist,
    AssignedChecklistItem,
    ChecklistTemplate,
    ChecklistTemplateItem,
)
from app.schemas import (
    AssignedItemUpdate,
    AssignRequest,
    TemplateCreate,
    TemplateUpdate,
)


# ---- Template CRUD ----


async def list_templates(db: AsyncSession) -> list[ChecklistTemplate]:
    result = await db.execute(
        select(ChecklistTemplate).where(ChecklistTemplate.is_active == True)
    )
    return list(result.scalars().all())


async def get_template(db: AsyncSession, template_id: str) -> ChecklistTemplate | None:
    result = await db.execute(
        select(ChecklistTemplate)
        .options(selectinload(ChecklistTemplate.items))
        .where(
            ChecklistTemplate.id == template_id,
            ChecklistTemplate.is_active == True,
        )
    )
    return result.scalar_one_or_none()


async def create_template(
    db: AsyncSession, data: TemplateCreate, created_by: str
) -> ChecklistTemplate:
    template = ChecklistTemplate(
        id=str(uuid4()),
        name=data.name,
        description=data.description,
        created_by=created_by,
    )
    for item_data in data.items:
        item = ChecklistTemplateItem(
            id=str(uuid4()),
            template_id=template.id,
            title=item_data.title,
            description=item_data.description,
            sort_order=item_data.sort_order,
        )
        template.items.append(item)

    db.add(template)
    await db.commit()
    await db.refresh(template)
    result = await db.execute(
        select(ChecklistTemplate)
        .options(selectinload(ChecklistTemplate.items))
        .where(ChecklistTemplate.id == template.id)
    )
    return result.scalar_one()


async def update_template(
    db: AsyncSession, template_id: str, data: TemplateUpdate
) -> ChecklistTemplate | None:
    template = await get_template(db, template_id)
    if not template:
        return None

    template.name = data.name
    template.description = data.description

    # Replace all items
    template.items.clear()
    for item_data in data.items:
        item = ChecklistTemplateItem(
            id=str(uuid4()),
            template_id=template.id,
            title=item_data.title,
            description=item_data.description,
            sort_order=item_data.sort_order,
        )
        template.items.append(item)

    await db.commit()
    await db.refresh(template)
    result = await db.execute(
        select(ChecklistTemplate)
        .options(selectinload(ChecklistTemplate.items))
        .where(ChecklistTemplate.id == template.id)
    )
    return result.scalar_one()


async def delete_template(db: AsyncSession, template_id: str) -> bool:
    template = await get_template(db, template_id)
    if not template:
        return False
    template.is_active = False
    await db.commit()
    return True


# ---- User Validation ----


async def validate_recruit(user_id: str) -> bool:
    """Validate user exists and has recruit role via Auth Service.
    Returns True on success or if auth service is unreachable (graceful degradation).
    """
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"{settings.AUTH_SERVICE_URL}/api/auth/users/validate/{user_id}"
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("role") == "recruit"
            return False
    except (httpx.RequestError, httpx.TimeoutException):
        # Graceful degradation: proceed if auth service is unreachable
        return True


# ---- Assignment ----


async def assign_checklist(
    db: AsyncSession, data: AssignRequest
) -> AssignedChecklist | None:
    # Load template with items
    template = await get_template(db, data.template_id)
    if not template:
        return None

    # Validate recruit
    is_valid = await validate_recruit(data.user_id)
    if not is_valid:
        raise ValueError("User is not a valid recruit")

    checklist = AssignedChecklist(
        id=str(uuid4()),
        user_id=data.user_id,
        template_id=template.id,
        name=template.name,
        description=template.description,
    )

    for tpl_item in template.items:
        item = AssignedChecklistItem(
            id=str(uuid4()),
            checklist_id=checklist.id,
            title=tpl_item.title,
            description=tpl_item.description,
            sort_order=tpl_item.sort_order,
        )
        checklist.items.append(item)

    db.add(checklist)
    await db.commit()
    await db.refresh(checklist)
    result = await db.execute(
        select(AssignedChecklist)
        .options(selectinload(AssignedChecklist.items))
        .where(AssignedChecklist.id == checklist.id)
    )
    return result.scalar_one()


# ---- Recruit Views ----


async def get_my_checklists(
    db: AsyncSession, user_id: str
) -> list[AssignedChecklist]:
    result = await db.execute(
        select(AssignedChecklist).where(AssignedChecklist.user_id == user_id)
    )
    return list(result.scalars().all())


async def get_my_checklist(
    db: AsyncSession, checklist_id: str, user_id: str
) -> AssignedChecklist | None:
    result = await db.execute(
        select(AssignedChecklist)
        .options(selectinload(AssignedChecklist.items))
        .where(
            AssignedChecklist.id == checklist_id,
            AssignedChecklist.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def toggle_item(
    db: AsyncSession,
    checklist_id: str,
    item_id: str,
    user_id: str,
    data: AssignedItemUpdate,
) -> AssignedChecklistItem | None:
    # Verify ownership
    checklist = await get_my_checklist(db, checklist_id, user_id)
    if not checklist:
        return None

    # Find the item
    item_result = await db.execute(
        select(AssignedChecklistItem).where(
            AssignedChecklistItem.id == item_id,
            AssignedChecklistItem.checklist_id == checklist_id,
        )
    )
    item = item_result.scalar_one_or_none()
    if not item:
        return None

    item.is_completed = data.is_completed
    item.completed_at = (
        datetime.now(timezone.utc) if data.is_completed else None
    )
    if data.notes is not None:
        item.notes = data.notes

    # Check if all items are completed
    all_items_result = await db.execute(
        select(AssignedChecklistItem).where(
            AssignedChecklistItem.checklist_id == checklist_id
        )
    )
    all_items = list(all_items_result.scalars().all())

    all_completed = all(
        i.is_completed if i.id != item_id else data.is_completed
        for i in all_items
    )

    if all_completed:
        checklist.completed_at = datetime.now(timezone.utc)
    else:
        checklist.completed_at = None

    await db.commit()
    await db.refresh(item)
    return item
