import asyncio
import math

from fastapi import APIRouter, Depends, Query

from ..clients import get_feedback_list, get_issues_list, get_notes_list, get_tasks_list
from ..dependencies import (
    CurrentUser,
    build_forwarding_headers,
    get_current_user,
)
from ..schemas import SearchResponse, SearchResultItem

router = APIRouter(prefix="/api/search", tags=["search"])

ENTRY_TYPES = ("task", "issue", "feedback", "note")


@router.get("", response_model=SearchResponse)
async def global_search(
    q: str = Query(""),
    type: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: CurrentUser = Depends(get_current_user),
) -> SearchResponse:
    if not q.strip():
        return SearchResponse(data=[], total=0, page=page, limit=limit, total_pages=0)

    headers = build_forwarding_headers(current_user)
    query_lower = q.lower()

    types_to_search = [type] if type and type in ENTRY_TYPES else list(ENTRY_TYPES)

    fetchers = []
    fetcher_types: list[str] = []
    for t in types_to_search:
        if t == "task":
            fetchers.append(get_tasks_list(headers, limit=100))
        elif t == "issue":
            fetchers.append(get_issues_list(headers, limit=100))
        elif t == "feedback":
            fetchers.append(get_feedback_list(headers, limit=100))
        elif t == "note":
            fetchers.append(get_notes_list(headers, limit=100))
        fetcher_types.append(t)

    results_lists = await asyncio.gather(*fetchers)

    merged: list[SearchResultItem] = []
    for entry_type, entries in zip(fetcher_types, results_lists):
        for entry in entries:
            title = entry.get("title", "")
            description = entry.get("description", "")
            if query_lower in title.lower() or query_lower in description.lower():
                merged.append(
                    SearchResultItem(
                        type=entry_type,
                        id=entry.get("id", entry.get("_id", "")),
                        title=title,
                        description=description,
                        meta={
                            k: v
                            for k, v in entry.items()
                            if k not in ("title", "description", "id", "_id")
                        },
                        updated_at=entry.get(
                            "updated_at", entry.get("updatedAt", "")
                        ),
                    )
                )

    merged.sort(key=lambda x: x.updated_at, reverse=True)

    total = len(merged)
    total_pages = math.ceil(total / limit) if total > 0 else 0
    start = (page - 1) * limit
    end = start + limit

    return SearchResponse(
        data=merged[start:end],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages,
    )
