import asyncio
from typing import Any

import httpx

from .config import get_settings

TIMEOUT = 10.0


async def _get_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    """Generic GET request that returns JSON."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()


# --------------- Stats endpoints (for dashboard summary) ---------------

async def get_task_stats(user_id: str) -> dict[str, Any]:
    settings = get_settings()
    return await _get_json(f"{settings.TASK_SERVICE_URL}/api/tasks/stats/{user_id}")


async def get_issue_stats(user_id: str) -> dict[str, Any]:
    settings = get_settings()
    return await _get_json(f"{settings.ISSUE_SERVICE_URL}/api/issues/stats/{user_id}")


async def get_feedback_stats(user_id: str) -> dict[str, Any]:
    settings = get_settings()
    return await _get_json(f"{settings.FEEDBACK_SERVICE_URL}/api/feedback/stats/{user_id}")


async def get_note_stats(user_id: str) -> dict[str, Any]:
    settings = get_settings()
    return await _get_json(f"{settings.NOTE_SERVICE_URL}/api/notes/stats/{user_id}")


async def get_all_stats(user_id: str) -> dict[str, Any]:
    """Fetch stats from all services in parallel with graceful degradation."""
    defaults = {
        "tasks": {"total": 0, "completed": 0, "in_progress": 0, "blocked": 0},
        "issues": {"total": 0, "open": 0, "resolved": 0},
        "feedback": {"total": 0},
        "notes": {"total": 0},
    }
    results = await asyncio.gather(
        get_task_stats(user_id),
        get_issue_stats(user_id),
        get_feedback_stats(user_id),
        get_note_stats(user_id),
        return_exceptions=True,
    )
    keys = ["tasks", "issues", "feedback", "notes"]
    for key, result in zip(keys, results):
        if not isinstance(result, BaseException):
            defaults[key] = result
    return defaults


# --------------- List endpoints (for analytics / search / reports) ---------------

async def get_tasks_list(
    headers: dict[str, str], limit: int = 1000
) -> list[dict[str, Any]]:
    settings = get_settings()
    try:
        data = await _get_json(
            f"{settings.TASK_SERVICE_URL}/api/tasks?limit={limit}", headers=headers
        )
        return data.get("data", data) if isinstance(data, dict) else data
    except Exception:
        return []


async def get_issues_list(
    headers: dict[str, str], limit: int = 1000
) -> list[dict[str, Any]]:
    settings = get_settings()
    try:
        data = await _get_json(
            f"{settings.ISSUE_SERVICE_URL}/api/issues?limit={limit}", headers=headers
        )
        return data.get("data", data) if isinstance(data, dict) else data
    except Exception:
        return []


async def get_feedback_list(
    headers: dict[str, str], limit: int = 1000
) -> list[dict[str, Any]]:
    settings = get_settings()
    try:
        data = await _get_json(
            f"{settings.FEEDBACK_SERVICE_URL}/api/feedback?limit={limit}",
            headers=headers,
        )
        return data.get("data", data) if isinstance(data, dict) else data
    except Exception:
        return []


async def get_notes_list(
    headers: dict[str, str], limit: int = 1000
) -> list[dict[str, Any]]:
    settings = get_settings()
    try:
        data = await _get_json(
            f"{settings.NOTE_SERVICE_URL}/api/notes?limit={limit}", headers=headers
        )
        return data.get("data", data) if isinstance(data, dict) else data
    except Exception:
        return []


# --------------- Auth service helpers ---------------

async def get_users(
    headers: dict[str, str],
    role: str = "recruit",
    is_active: bool = True,
    limit: int = 100,
) -> list[dict[str, Any]]:
    settings = get_settings()
    try:
        data = await _get_json(
            f"{settings.AUTH_SERVICE_URL}/api/admin/users"
            f"?role={role}&is_active={str(is_active).lower()}&limit={limit}",
            headers=headers,
        )
        return data.get("data", data) if isinstance(data, dict) else data
    except Exception:
        return []


async def get_user_by_id(
    user_id: str, headers: dict[str, str]
) -> dict[str, Any] | None:
    settings = get_settings()
    try:
        return await _get_json(
            f"{settings.AUTH_SERVICE_URL}/api/admin/users/{user_id}", headers=headers
        )
    except Exception:
        return None
