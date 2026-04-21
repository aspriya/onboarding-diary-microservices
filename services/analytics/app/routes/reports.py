import asyncio
import csv
import io
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from ..clients import (
    get_feedback_list,
    get_issues_list,
    get_notes_list,
    get_tasks_list,
    get_user_by_id,
)
from ..dependencies import (
    CurrentUser,
    build_forwarding_headers,
    get_current_user,
    resolve_user_id,
)
from ..schemas import FullReportResponse

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/tasks/csv")
async def export_tasks_csv(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> StreamingResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = build_forwarding_headers(current_user)
    headers["X-User-Id"] = effective_user_id

    tasks = await get_tasks_list(headers)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "status", "category", "created_at", "updated_at"])
    for t in tasks:
        writer.writerow([
            t.get("id", t.get("_id", "")),
            t.get("title", ""),
            t.get("status", ""),
            t.get("category", ""),
            t.get("created_at", t.get("createdAt", "")),
            t.get("updated_at", t.get("updatedAt", "")),
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=tasks.csv"},
    )


@router.get("/issues/csv")
async def export_issues_csv(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> StreamingResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = build_forwarding_headers(current_user)
    headers["X-User-Id"] = effective_user_id

    issues = await get_issues_list(headers)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "severity", "status", "created_at", "updated_at"])
    for i in issues:
        writer.writerow([
            i.get("id", i.get("_id", "")),
            i.get("title", ""),
            i.get("severity", ""),
            i.get("status", ""),
            i.get("created_at", i.get("createdAt", "")),
            i.get("updated_at", i.get("updatedAt", "")),
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=issues.csv"},
    )


@router.get("/full", response_model=FullReportResponse)
async def full_report(
    user_id: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
) -> FullReportResponse:
    effective_user_id = resolve_user_id(current_user, user_id)
    headers = build_forwarding_headers(current_user)
    headers["X-User-Id"] = effective_user_id

    user_info, tasks, issues, feedback_items, notes = await asyncio.gather(
        get_user_by_id(effective_user_id, headers),
        get_tasks_list(headers),
        get_issues_list(headers),
        get_feedback_list(headers),
        get_notes_list(headers),
    )

    completed_tasks = [t for t in tasks if t.get("status") == "Completed"]
    open_issues = [i for i in issues if i.get("status") == "Open"]

    return FullReportResponse(
        data={
            "user": user_info or {},
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "tasks": {
                "total": len(tasks),
                "completed": len(completed_tasks),
                "entries": tasks,
            },
            "issues": {
                "total": len(issues),
                "open": len(open_issues),
                "entries": issues,
            },
            "feedback": {
                "total": len(feedback_items),
                "entries": feedback_items,
            },
            "notes": {
                "total": len(notes),
                "entries": notes,
            },
        }
    )
