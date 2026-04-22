from datetime import date as date_type
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TaskCategory(str, Enum):
    LEARNING = "Learning"
    SETUP = "Setup"
    MEETING = "Meeting"
    DOCUMENTATION = "Documentation"
    DEVELOPMENT = "Development"
    OTHER = "Other"


class TaskStatus(str, Enum):
    NOT_STARTED = "NotStarted"
    IN_PROGRESS = "InProgress"
    COMPLETED = "Completed"
    BLOCKED = "Blocked"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TaskCreate(BaseModel):
    date: date_type
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    category: TaskCategory
    status: TaskStatus = TaskStatus.NOT_STARTED
    priority: Priority = Priority.MEDIUM


class TaskUpdate(BaseModel):
    date: Optional[date_type] = None
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[TaskCategory] = None
    status: Optional[TaskStatus] = None
    priority: Optional[Priority] = None


class TaskResponse(BaseModel):
    id: str
    user_id: str
    date: date_type
    title: str
    description: Optional[str]
    category: str
    status: str
    priority: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskStats(BaseModel):
    total: int
    completed: int
    in_progress: int
    blocked: int
