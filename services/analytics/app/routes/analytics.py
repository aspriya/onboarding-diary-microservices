import asyncio
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query

from ..clients import get_feedback_list, get_issues_list, get_tasks_list
from ..dependencies import (
    CurrentUser,
    build_forwarding_headers,
    get_current_user,
    resolve_user_id,
)
from ..schemas import ChartResponse, WeeklyProgressResponse

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _build_headers(current_user: CurrentUser, effective_user_id: str) -> dict[str, str]:
    headers = build_forwarding_headers(current_user)
    headers["X-User-Id"] = effective_user_id
    return headers


@router.get("/tasks/status", response_model=ChartResponse)
async def tasks_by_status(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> ChartResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = _build_headers(current_user, effective_user_id)
    tasks = await get_tasks_list(headers)
    counts = Counter(t.get("status", "Unknown") for t in tasks)
    return ChartResponse(
        data=[{"status": k, "count": v} for k, v in counts.items()]
    )


@router.get("/tasks/category", response_model=ChartResponse)
async def tasks_by_category(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> ChartResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = _build_headers(current_user, effective_user_id)
    tasks = await get_tasks_list(headers)
    counts = Counter(t.get("category", "Uncategorized") for t in tasks)
    return ChartResponse(
        data=[{"category": k, "count": v} for k, v in counts.items()]
    )


@router.get("/issues/severity", response_model=ChartResponse)
async def issues_by_severity(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> ChartResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = _build_headers(current_user, effective_user_id)
    issues = await get_issues_list(headers)
    counts = Counter(i.get("severity", "Unknown") for i in issues)
    return ChartResponse(
        data=[{"severity": k, "count": v} for k, v in counts.items()]
    )


@router.get("/feedback/type", response_model=ChartResponse)
async def feedback_by_type(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> ChartResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = _build_headers(current_user, effective_user_id)
    feedback_items = await get_feedback_list(headers)
    counts = Counter(f.get("type", "Unknown") for f in feedback_items)
    return ChartResponse(
        data=[{"type": k, "count": v} for k, v in counts.items()]
    )


@router.get("/weekly-progress", response_model=WeeklyProgressResponse)
async def weekly_progress(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> WeeklyProgressResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = _build_headers(current_user, effective_user_id)
    tasks = await get_tasks_list(headers)

    now = datetime.now(timezone.utc)
    four_weeks_ago = now - timedelta(days=28)

    weekly: dict[str, dict[str, int]] = {}
    for i in range(4):
        week_start = four_weeks_ago + timedelta(weeks=i)
        week_key = week_start.strftime("%Y-%m-%d")
        weekly[week_key] = {"total": 0, "completed": 0}

    for task in tasks:
        created_str = task.get("created_at", task.get("createdAt", ""))
        if not created_str:
            continue
        try:
            created = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            continue
        if created < four_weeks_ago:
            continue

        days_since = (created - four_weeks_ago).days
        week_index = min(days_since // 7, 3)
        week_start = four_weeks_ago + timedelta(weeks=week_index)
        week_key = week_start.strftime("%Y-%m-%d")
        if week_key in weekly:
            weekly[week_key]["total"] += 1
            if task.get("status") == "Completed":
                weekly[week_key]["completed"] += 1

    data = [
        {"week": k, "total": v["total"], "completed": v["completed"]}
        for k, v in weekly.items()
    ]
    return WeeklyProgressResponse(data=data)
