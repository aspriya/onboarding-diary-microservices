"""Tests for the Feedback service endpoints."""

import pytest
from httpx import AsyncClient

from .conftest import (
    ADMIN_HEADERS,
    AUTH_HEADERS,
    MANAGER_HEADERS,
    OTHER_USER_HEADERS,
    make_feedback_payload,
)


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    """Health endpoint returns healthy status."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["service"] == "feedback-service"


@pytest.mark.asyncio
async def test_create_feedback_valid(client: AsyncClient) -> None:
    """Creating feedback with valid data returns 201."""
    resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["subject"] == "Great onboarding experience"
    assert data["type"] == "Positive"
    assert data["user_id"] == "user-1"
    assert data["is_deleted"] is False
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_feedback_missing_subject(client: AsyncClient) -> None:
    """Creating feedback without subject returns 422."""
    payload = make_feedback_payload(subject="")
    resp = await client.post(
        "/api/feedback",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_feedback_invalid_type(client: AsyncClient) -> None:
    """Creating feedback with invalid type returns 422."""
    payload = make_feedback_payload(type="InvalidType")
    resp = await client.post(
        "/api/feedback",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_feedback_no_auth(client: AsyncClient) -> None:
    """Creating feedback without auth headers returns 401."""
    resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_list_feedback_pagination(client: AsyncClient) -> None:
    """Listing feedback supports pagination."""
    # Create 3 entries
    for i in range(3):
        await client.post(
            "/api/feedback",
            json=make_feedback_payload(subject=f"Feedback {i}"),
            headers=AUTH_HEADERS,
        )

    # Get page 1 with limit 2
    resp = await client.get(
        "/api/feedback?page=1&limit=2",
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2
    assert data["total"] == 3
    assert data["page"] == 1
    assert data["limit"] == 2
    assert data["pages"] == 2

    # Get page 2
    resp = await client.get(
        "/api/feedback?page=2&limit=2",
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 1
    assert data["page"] == 2


@pytest.mark.asyncio
async def test_list_feedback_filter_by_type(client: AsyncClient) -> None:
    """Listing feedback supports type filtering."""
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(type="Positive"),
        headers=AUTH_HEADERS,
    )
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(type="Concern", subject="A concern"),
        headers=AUTH_HEADERS,
    )

    resp = await client.get(
        "/api/feedback?type=Positive",
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert all(item["type"] == "Positive" for item in data["items"])

    resp = await client.get(
        "/api/feedback?type=Concern",
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert all(item["type"] == "Concern" for item in data["items"])


@pytest.mark.asyncio
async def test_list_feedback_recruit_sees_own_only(client: AsyncClient) -> None:
    """Recruits only see their own feedback."""
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(subject="User 1 feedback"),
        headers=AUTH_HEADERS,
    )
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(subject="User 2 feedback"),
        headers=OTHER_USER_HEADERS,
    )

    resp = await client.get("/api/feedback", headers=AUTH_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["user_id"] == "user-1"


@pytest.mark.asyncio
async def test_list_feedback_manager_sees_all(client: AsyncClient) -> None:
    """Managers see all feedback."""
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(subject="User 1 feedback"),
        headers=AUTH_HEADERS,
    )
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(subject="User 2 feedback"),
        headers=OTHER_USER_HEADERS,
    )

    resp = await client.get("/api/feedback", headers=MANAGER_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2


@pytest.mark.asyncio
async def test_get_feedback_by_id(client: AsyncClient) -> None:
    """Get a single feedback entry by ID."""
    create_resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    feedback_id = create_resp.json()["id"]

    resp = await client.get(f"/api/feedback/{feedback_id}", headers=AUTH_HEADERS)
    assert resp.status_code == 200
    assert resp.json()["id"] == feedback_id


@pytest.mark.asyncio
async def test_get_feedback_not_found(client: AsyncClient) -> None:
    """Getting non-existent feedback returns 404."""
    resp = await client.get("/api/feedback/nonexistent-id", headers=AUTH_HEADERS)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_feedback_own(client: AsyncClient) -> None:
    """Owner can update their own feedback."""
    create_resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    feedback_id = create_resp.json()["id"]

    resp = await client.put(
        f"/api/feedback/{feedback_id}",
        json={"subject": "Updated subject", "type": "Suggestion"},
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["subject"] == "Updated subject"
    assert data["type"] == "Suggestion"


@pytest.mark.asyncio
async def test_update_feedback_not_owner(client: AsyncClient) -> None:
    """Non-owner cannot update feedback."""
    create_resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    feedback_id = create_resp.json()["id"]

    resp = await client.put(
        f"/api/feedback/{feedback_id}",
        json={"subject": "Hacked"},
        headers=OTHER_USER_HEADERS,
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_delete_feedback_soft(client: AsyncClient) -> None:
    """Soft-deleting feedback marks is_deleted=True and hides from list."""
    create_resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    feedback_id = create_resp.json()["id"]

    # Soft delete
    resp = await client.delete(f"/api/feedback/{feedback_id}", headers=AUTH_HEADERS)
    assert resp.status_code == 200
    assert resp.json()["is_deleted"] is True

    # Should not appear in list
    list_resp = await client.get("/api/feedback", headers=AUTH_HEADERS)
    assert list_resp.status_code == 200
    ids = [item["id"] for item in list_resp.json()["items"]]
    assert feedback_id not in ids

    # Should not be fetchable directly
    get_resp = await client.get(f"/api/feedback/{feedback_id}", headers=AUTH_HEADERS)
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_feedback_not_owner(client: AsyncClient) -> None:
    """Non-owner cannot delete feedback."""
    create_resp = await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    feedback_id = create_resp.json()["id"]

    resp = await client.delete(
        f"/api/feedback/{feedback_id}", headers=OTHER_USER_HEADERS
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_stats_endpoint(client: AsyncClient) -> None:
    """Stats endpoint returns total count for a user."""
    # Create 2 entries for user-1
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(subject="Second feedback"),
        headers=AUTH_HEADERS,
    )

    resp = await client.get("/api/feedback/stats/user-1")
    assert resp.status_code == 200
    assert resp.json()["total"] == 2

    # Different user should have 0
    resp = await client.get("/api/feedback/stats/user-999")
    assert resp.status_code == 200
    assert resp.json()["total"] == 0


@pytest.mark.asyncio
async def test_list_by_user_manager(client: AsyncClient) -> None:
    """Managers can list feedback by user ID."""
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )

    resp = await client.get(
        "/api/feedback/user/user-1",
        headers=MANAGER_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["user_id"] == "user-1"


@pytest.mark.asyncio
async def test_list_by_user_admin(client: AsyncClient) -> None:
    """Admins can list feedback by user ID."""
    await client.post(
        "/api/feedback",
        json=make_feedback_payload(),
        headers=AUTH_HEADERS,
    )

    resp = await client.get(
        "/api/feedback/user/user-1",
        headers=ADMIN_HEADERS,
    )
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


@pytest.mark.asyncio
async def test_list_by_user_recruit_forbidden(client: AsyncClient) -> None:
    """Recruits cannot list feedback by user ID."""
    resp = await client.get(
        "/api/feedback/user/user-1",
        headers=AUTH_HEADERS,
    )
    assert resp.status_code == 403
