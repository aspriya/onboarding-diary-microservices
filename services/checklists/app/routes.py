from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.dependencies import get_db
from app.schemas import (
    AssignedChecklistListResponse,
    AssignedChecklistResponse,
    AssignedItemResponse,
    AssignedItemUpdate,
    AssignRequest,
    TemplateCreate,
    TemplateListResponse,
    TemplateResponse,
    TemplateUpdate,
)
from shared.auth import CurrentUser, get_current_user, require_role

router = APIRouter(prefix="/api/checklists", tags=["checklists"])

admin_only = require_role("admin")
manager_or_admin = require_role("manager", "admin")


# ---- Template Management ----


@router.get("/templates", response_model=list[TemplateListResponse])
async def list_templates(
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    return await crud.list_templates(db)


@router.get("/templates/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    template = await crud.get_template(db, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.post(
    "/templates", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED
)
async def create_template(
    data: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(admin_only),
):
    return await crud.create_template(db, data, current_user.user_id)


@router.put("/templates/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: str,
    data: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(admin_only),
):
    template = await crud.update_template(db, template_id, data)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(admin_only),
):
    deleted = await crud.delete_template(db, template_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Template not found")


# ---- Assignment ----


@router.post(
    "/assign",
    response_model=AssignedChecklistResponse,
    status_code=status.HTTP_201_CREATED,
)
async def assign_checklist(
    data: AssignRequest,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(manager_or_admin),
):
    try:
        result = await crud.assign_checklist(db, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not result:
        raise HTTPException(status_code=404, detail="Template not found or inactive")
    return result


# ---- Recruit Views ----


@router.get("/mine", response_model=list[AssignedChecklistListResponse])
async def get_my_checklists(
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    return await crud.get_my_checklists(db, current_user.user_id)


@router.get("/mine/{checklist_id}", response_model=AssignedChecklistResponse)
async def get_my_checklist(
    checklist_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    checklist = await crud.get_my_checklist(db, checklist_id, current_user.user_id)
    if not checklist:
        raise HTTPException(status_code=404, detail="Checklist not found")
    return checklist


@router.patch(
    "/{checklist_id}/items/{item_id}", response_model=AssignedItemResponse
)
async def toggle_item(
    checklist_id: str,
    item_id: str,
    data: AssignedItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    item = await crud.toggle_item(db, checklist_id, item_id, current_user.user_id, data)
    if not item:
        raise HTTPException(status_code=404, detail="Checklist or item not found")
    return item
