"""Pydantic schemas for the Feedback service."""

from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FeedbackType(str, Enum):
    """Allowed feedback types."""

    Positive = "Positive"
    Suggestion = "Suggestion"
    Concern = "Concern"


class FeedbackCreate(BaseModel):
    """Schema for creating a feedback entry."""

    date: date
    subject: str = Field(min_length=1, max_length=200)
    type: FeedbackType
    details: str = Field(min_length=1)


class FeedbackUpdate(BaseModel):
    """Schema for updating a feedback entry."""

    date: Optional[date] = None
    subject: Optional[str] = Field(default=None, min_length=1, max_length=200)
    type: Optional[FeedbackType] = None
    details: Optional[str] = None


class FeedbackResponse(BaseModel):
    """Schema for feedback entry response."""

    id: str
    user_id: str
    date: date
    subject: str
    type: str
    details: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeedbackStats(BaseModel):
    """Schema for feedback statistics."""

    total: int
