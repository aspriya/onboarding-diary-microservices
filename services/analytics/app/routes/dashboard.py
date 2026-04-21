import asyncio
from typing import Any

from fastapi import APIRouter, Depends, Query

from ..clients import (
    get_all_stats,
    get_feedback_list,
    get_issues_list,
    get_notes_list,
    get_tasks_list,
)
from ..dependencies import (
    CurrentUser,
    build_forwarding_headers,
    get_current_user,
    resolve_user_id,
)
from ..schemas import ActivityItem, ActivityResponse, DashboardSummary, DashboardSummaryResponse

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
async def dashboard_summary(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> DashboardSummaryResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    stats = await get_all_stats(effective_user_id)
    return DashboardSummaryResponse(data=DashboardSummary(**stats))


@router.get("/activity", response_model=ActivityResponse)
async def dashboard_activity(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> ActivityResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = build_forwarding_headers(current_user)
    headers["X-User-Id"] = effective_user_id

    tasks, issues, feedback_items, notes = await asyncio.gather(
        get_tasks_list(headers, limit=5),
        get_issues_list(headers, limit=5),
        get_feedback_list(headers, limit=5),
        get_notes_list(headers, limit=5),
    )

    activity: list[ActivityItem] = []

    for t in tasks:
        activity.append(
            ActivityItem(
                type="task",
                id=t.get("id", t.get("_id", "")),
                title=t.get("title", ""),
                meta=t.get("status", ""),
                updated_at=t.get("updated_at", t.get("updatedAt", "")),
            )
        )

    for i in issues:
        severity = i.get("severity", "")
        status = i.get("status", "")
        activity.append(
            ActivityItem(
                type="issue",
                id=i.get("id", i.get("_id", "")),
                title=i.get("title", ""),
                meta=f"{severity} - {status}" if severity and status else severity or status,
                updated_at=i.get("updated_at", i.get("updatedAt", "")),
            )
        )

    for f in feedback_items:
        activity.append(
            ActivityItem(
                type="feedback",
                id=f.get("id", f.get("_id", "")),
                title=f.get("title", ""),
                meta=f.get("type", ""),
                updated_at=f.get("updated_at", f.get("updatedAt", "")),
            )
        )

    for n in notes:
        activity.append(
            ActivityItem(
                type="note",
                id=n.get("id", n.get("_id", "")),
                title=n.get("title", ""),
                meta=n.get("category", ""),
                updated_at=n.get("updated_at", n.get("updatedAt", "")),
            )
        )

    activity.sort(key=lambda x: x.updated_at, reverse=True)
    return ActivityResponse(data=activity[:10])
