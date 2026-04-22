from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class IssueSeverity(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class IssueStatus(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "InProgress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class IssueCreate(BaseModel):
    date: date
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    severity: IssueSeverity
    status: IssueStatus = IssueStatus.OPEN
    resolution_notes: Optional[str] = None


class IssueUpdate(BaseModel):
    date: Optional[date] = None
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    severity: Optional[IssueSeverity] = None
    status: Optional[IssueStatus] = None
    resolution_notes: Optional[str] = None


class IssueResponse(BaseModel):
    id: str
    user_id: str
    date: date
    title: str
    description: str
    severity: str
    status: str
    resolution_notes: Optional[str]
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IssueStats(BaseModel):
    total: int
    open: int
    resolved: int
