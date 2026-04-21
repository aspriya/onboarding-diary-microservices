import pytest
from httpx import AsyncClient


VALID_TASK = {
    "date": "2024-06-15",
    "title": "Set up development environment",
    "description": "Install all tools and configure IDE",
    "category": "Setup",
    "status": "NotStarted",
    "priority": "High",
}


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["service"] == "task-service"


@pytest.mark.asyncio
async def test_create_task_valid(client: AsyncClient):
    resp = await client.post("/api/tasks", json=VALID_TASK)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == VALID_TASK["title"]
    assert data["category"] == "Setup"
    assert data["status"] == "NotStarted"
    assert data["priority"] == "High"
    assert data["user_id"] == "user-123"
    assert data["is_deleted"] is False
    assert "id" in data


@pytest.mark.asyncio
async def test_create_task_missing_title(client: AsyncClient):
    task = {
        "date": "2024-06-15",
        "category": "Setup",
    }
    resp = await client.post("/api/tasks", json=task)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_create_task_invalid_category(client: AsyncClient):
    task = {
        "date": "2024-06-15",
        "title": "Some task",
        "category": "InvalidCategory",
    }
    resp = await client.post("/api/tasks", json=task)
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_default_pagination(client: AsyncClient):
    for i in range(3):
        await client.post("/api/tasks", json={
            "date": "2024-06-15",
            "title": f"Task {i}",
            "category": "Learning",
        })
    resp = await client.get("/api/tasks")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 3
    assert data["page"] == 1
    assert data["limit"] == 20
    assert len(data["data"]) == 3


@pytest.mark.asyncio
async def test_list_tasks_filter_by_status(client: AsyncClient):
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "In progress task",
        "category": "Development",
        "status": "InProgress",
    })
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Completed task",
        "category": "Development",
        "status": "Completed",
    })
    resp = await client.get("/api/tasks", params={"status": "InProgress"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["data"][0]["status"] == "InProgress"


@pytest.mark.asyncio
async def test_list_tasks_filter_by_category(client: AsyncClient):
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Meeting task",
        "category": "Meeting",
    })
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Learning task",
        "category": "Learning",
    })
    resp = await client.get("/api/tasks", params={"category": "Meeting"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["data"][0]["category"] == "Meeting"


@pytest.mark.asyncio
async def test_get_task_own(client: AsyncClient):
    create_resp = await client.post("/api/tasks", json=VALID_TASK)
    task_id = create_resp.json()["id"]

    resp = await client.get(f"/api/tasks/{task_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == task_id
    assert resp.json()["title"] == VALID_TASK["title"]


@pytest.mark.asyncio
async def test_update_task_own(client: AsyncClient):
    create_resp = await client.post("/api/tasks", json=VALID_TASK)
    task_id = create_resp.json()["id"]

    resp = await client.put(f"/api/tasks/{task_id}", json={
        "title": "Updated title",
        "status": "InProgress",
    })
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated title"
    assert resp.json()["status"] == "InProgress"


@pytest.mark.asyncio
async def test_delete_task_own(client: AsyncClient):
    create_resp = await client.post("/api/tasks", json=VALID_TASK)
    task_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/tasks/{task_id}")
    assert resp.status_code == 200
    assert resp.json()["message"] == "Task deleted"


@pytest.mark.asyncio
async def test_get_deleted_task_404(client: AsyncClient):
    create_resp = await client.post("/api/tasks", json=VALID_TASK)
    task_id = create_resp.json()["id"]

    await client.delete(f"/api/tasks/{task_id}")
    resp = await client.get(f"/api/tasks/{task_id}")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_stats_endpoint(client: AsyncClient):
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Task 1",
        "category": "Learning",
        "status": "Completed",
    })
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Task 2",
        "category": "Development",
        "status": "InProgress",
    })
    await client.post("/api/tasks", json={
        "date": "2024-06-15",
        "title": "Task 3",
        "category": "Setup",
        "status": "Blocked",
    })

    resp = await client.get("/api/tasks/stats/user-123")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 3
    assert data["completed"] == 1
    assert data["in_progress"] == 1
    assert data["blocked"] == 1


@pytest.mark.asyncio
async def test_get_task_forbidden_for_other_user(client: AsyncClient, admin_client: AsyncClient):
    create_resp = await admin_client.post("/api/tasks", json=VALID_TASK)
    task_id = create_resp.json()["id"]

    resp = await client.get(f"/api/tasks/{task_id}")
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_list_tasks_by_user_manager(manager_client: AsyncClient, client: AsyncClient):
    await client.post("/api/tasks", json=VALID_TASK)

    resp = await manager_client.get("/api/tasks/user/user-123")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1


@pytest.mark.asyncio
async def test_list_tasks_by_user_forbidden_for_recruit(client: AsyncClient):
    resp = await client.get("/api/tasks/user/admin-456")
    assert resp.status_code == 403
