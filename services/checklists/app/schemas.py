from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ---------- Template Items ----------

class TemplateItemCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    sort_order: int


class TemplateItemResponse(BaseModel):
    id: str
    template_id: str
    title: str
    description: Optional[str] = None
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Templates ----------

class TemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    items: list[TemplateItemCreate] = Field(..., min_length=1)


class TemplateUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    items: list[TemplateItemCreate] = Field(..., min_length=1)


class TemplateResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    created_by: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    items: list[TemplateItemResponse] = []

    model_config = {"from_attributes": True}


class TemplateListResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    created_by: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Assigned Checklist Items ----------

class AssignedItemResponse(BaseModel):
    id: str
    checklist_id: str
    title: str
    description: Optional[str] = None
    sort_order: int
    is_completed: bool
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AssignedItemUpdate(BaseModel):
    is_completed: bool
    notes: Optional[str] = None


# ---------- Assigned Checklists ----------

class AssignRequest(BaseModel):
    template_id: str
    user_id: str


class AssignedChecklistResponse(BaseModel):
    id: str
    user_id: str
    template_id: str
    name: str
    description: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    items: list[AssignedItemResponse] = []

    model_config = {"from_attributes": True}


class AssignedChecklistListResponse(BaseModel):
    id: str
    user_id: str
    template_id: str
    name: str
    description: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
