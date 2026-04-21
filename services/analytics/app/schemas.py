from datetime import datetime
from typing import Any

from pydantic import BaseModel


# --------------- Dashboard ---------------

class TaskStats(BaseModel):
    total: int = 0
    completed: int = 0
    in_progress: int = 0
    blocked: int = 0


class IssueStats(BaseModel):
    total: int = 0
    open: int = 0
    resolved: int = 0


class FeedbackStats(BaseModel):
    total: int = 0


class NoteStats(BaseModel):
    total: int = 0


class DashboardSummary(BaseModel):
    tasks: TaskStats = TaskStats()
    issues: IssueStats = IssueStats()
    feedback: FeedbackStats = FeedbackStats()
    notes: NoteStats = NoteStats()


class DashboardSummaryResponse(BaseModel):
    data: DashboardSummary


class ActivityItem(BaseModel):
    type: str
    id: str
    title: str
    meta: str = ""
    updated_at: str


class ActivityResponse(BaseModel):
    data: list[ActivityItem]


# --------------- Analytics Charts ---------------

class ChartDataPoint(BaseModel):
    label: str
    count: int


class ChartResponse(BaseModel):
    data: list[dict[str, Any]]


class WeeklyProgressPoint(BaseModel):
    week: str
    total: int
    completed: int


class WeeklyProgressResponse(BaseModel):
    data: list[WeeklyProgressPoint]


# --------------- Search ---------------

class SearchResultItem(BaseModel):
    type: str
    id: str
    title: str
    description: str = ""
    meta: dict[str, Any] = {}
    updated_at: str = ""


class SearchResponse(BaseModel):
    data: list[SearchResultItem]
    total: int
    page: int
    limit: int
    total_pages: int


# --------------- Reports ---------------

class FullReportData(BaseModel):
    user: dict[str, Any] = {}
    generated_at: str = ""
    tasks: dict[str, Any] = {}
    issues: dict[str, Any] = {}
    feedback: dict[str, Any] = {}
    notes: dict[str, Any] = {}


class FullReportResponse(BaseModel):
    data: FullReportData


# --------------- Manager ---------------

class RecruitListResponse(BaseModel):
    data: list[dict[str, Any]]


class RecruitDashboardResponse(BaseModel):
    data: dict[str, Any]
