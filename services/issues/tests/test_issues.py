import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_issue_valid(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Test Issue",
            "description": "A test issue description",
            "severity": "High",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Issue"
    assert data["severity"] == "High"
    assert data["status"] == "Open"
    assert data["user_id"] == "user-123"
    assert data["is_deleted"] is False


@pytest.mark.asyncio
async def test_create_issue_missing_description(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Test Issue",
            "severity": "High",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_issue_invalid_severity(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Test Issue",
            "description": "A test issue description",
            "severity": "SuperHigh",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_issues_pagination(client: AsyncClient, auth_headers: dict):
    for i in range(5):
        await client.post(
            "/api/issues",
            json={
                "date": "2024-06-15",
                "title": f"Issue {i}",
                "description": f"Description {i}",
                "severity": "Low",
            },
            headers=auth_headers,
        )

    response = await client.get(
        "/api/issues?page=1&limit=2",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["limit"] == 2
    assert data["pages"] == 3


@pytest.mark.asyncio
async def test_list_issues_filter_by_status(client: AsyncClient, auth_headers: dict):
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Open Issue",
            "description": "Open desc",
            "severity": "Low",
            "status": "Open",
        },
        headers=auth_headers,
    )
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Resolved Issue",
            "description": "Resolved desc",
            "severity": "Low",
            "status": "Resolved",
        },
        headers=auth_headers,
    )

    response = await client.get(
        "/api/issues?status=Resolved",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["status"] == "Resolved"


@pytest.mark.asyncio
async def test_list_issues_filter_by_severity(client: AsyncClient, auth_headers: dict):
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Critical Issue",
            "description": "Critical desc",
            "severity": "Critical",
        },
        headers=auth_headers,
    )
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Low Issue",
            "description": "Low desc",
            "severity": "Low",
        },
        headers=auth_headers,
    )

    response = await client.get(
        "/api/issues?severity=Critical",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["severity"] == "Critical"


@pytest.mark.asyncio
async def test_get_issue_own(client: AsyncClient, auth_headers: dict):
    create_response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "My Issue",
            "description": "My issue description",
            "severity": "Medium",
        },
        headers=auth_headers,
    )
    issue_id = create_response.json()["id"]

    response = await client.get(
        f"/api/issues/{issue_id}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["id"] == issue_id
    assert response.json()["title"] == "My Issue"


@pytest.mark.asyncio
async def test_update_issue_add_resolution(client: AsyncClient, auth_headers: dict):
    create_response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Issue to Update",
            "description": "Needs resolution",
            "severity": "High",
        },
        headers=auth_headers,
    )
    issue_id = create_response.json()["id"]

    response = await client.put(
        f"/api/issues/{issue_id}",
        json={
            "status": "Resolved",
            "resolution_notes": "Fixed by restarting the service",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Resolved"
    assert data["resolution_notes"] == "Fixed by restarting the service"


@pytest.mark.asyncio
async def test_delete_issue_soft(client: AsyncClient, auth_headers: dict):
    create_response = await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Issue to Delete",
            "description": "Will be soft deleted",
            "severity": "Low",
        },
        headers=auth_headers,
    )
    issue_id = create_response.json()["id"]

    delete_response = await client.delete(
        f"/api/issues/{issue_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == 204

    get_response = await client.get(
        f"/api/issues/{issue_id}",
        headers=auth_headers,
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_stats_endpoint(client: AsyncClient, auth_headers: dict):
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Open Issue",
            "description": "Open",
            "severity": "Low",
            "status": "Open",
        },
        headers=auth_headers,
    )
    await client.post(
        "/api/issues",
        json={
            "date": "2024-06-15",
            "title": "Resolved Issue",
            "description": "Resolved",
            "severity": "Medium",
            "status": "Resolved",
        },
        headers=auth_headers,
    )

    response = await client.get("/api/issues/stats/user-123")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    assert data["open"] >= 1
    assert data["resolved"] >= 1
