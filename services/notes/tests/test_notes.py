import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_create_note_with_tags(client: AsyncClient):
    response = await client.post(
        "/api/notes",
        json={
            "date": "2024-06-01",
            "title": "My First Note",
            "content": "Some content here",
            "tags": ["python", "fastapi"],
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My First Note"
    assert data["content"] == "Some content here"
    assert data["tags"] == ["python", "fastapi"]
    assert data["is_deleted"] is False
    assert data["user_id"] == "user-1"


@pytest.mark.asyncio
async def test_create_note_without_content(client: AsyncClient):
    response = await client.post(
        "/api/notes",
        json={
            "date": "2024-06-02",
            "title": "Note Without Content",
            "tags": [],
        },
        headers=auth_headers(),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Note Without Content"
    assert data["content"] is None


@pytest.mark.asyncio
async def test_list_notes_pagination(client: AsyncClient):
    headers = auth_headers(user_id="paginate-user")
    for i in range(5):
        await client.post(
            "/api/notes",
            json={"date": "2024-06-01", "title": f"Note {i}", "tags": []},
            headers=headers,
        )

    response = await client.get(
        "/api/notes", params={"page": 1, "limit": 2}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["limit"] == 2
    assert data["pages"] == 3


@pytest.mark.asyncio
async def test_list_notes_filter_by_tags(client: AsyncClient):
    headers = auth_headers(user_id="tag-filter-user")
    await client.post(
        "/api/notes",
        json={"date": "2024-06-01", "title": "Tagged A", "tags": ["alpha", "beta"]},
        headers=headers,
    )
    await client.post(
        "/api/notes",
        json={"date": "2024-06-01", "title": "Tagged B", "tags": ["gamma"]},
        headers=headers,
    )
    await client.post(
        "/api/notes",
        json={"date": "2024-06-01", "title": "Tagged C", "tags": ["alpha"]},
        headers=headers,
    )

    response = await client.get(
        "/api/notes", params={"tags": "alpha"}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    titles = {item["title"] for item in data["items"]}
    assert titles == {"Tagged A", "Tagged C"}


@pytest.mark.asyncio
async def test_update_note_tags(client: AsyncClient):
    headers = auth_headers(user_id="update-user")
    create_resp = await client.post(
        "/api/notes",
        json={
            "date": "2024-06-01",
            "title": "Update Me",
            "tags": ["old-tag"],
        },
        headers=headers,
    )
    note_id = create_resp.json()["id"]

    update_resp = await client.put(
        f"/api/notes/{note_id}",
        json={"tags": ["new-tag-1", "new-tag-2"]},
        headers=headers,
    )
    assert update_resp.status_code == 200
    data = update_resp.json()
    assert data["tags"] == ["new-tag-1", "new-tag-2"]


@pytest.mark.asyncio
async def test_delete_note_soft(client: AsyncClient):
    headers = auth_headers(user_id="delete-user")
    create_resp = await client.post(
        "/api/notes",
        json={"date": "2024-06-01", "title": "Delete Me", "tags": []},
        headers=headers,
    )
    note_id = create_resp.json()["id"]

    delete_resp = await client.delete(f"/api/notes/{note_id}", headers=headers)
    assert delete_resp.status_code == 200
    assert delete_resp.json()["is_deleted"] is True

    get_resp = await client.get(f"/api/notes/{note_id}", headers=headers)
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_stats_endpoint(client: AsyncClient):
    headers = auth_headers(user_id="stats-user")
    for i in range(3):
        await client.post(
            "/api/notes",
            json={"date": "2024-06-01", "title": f"Stats Note {i}", "tags": []},
            headers=headers,
        )

    response = await client.get("/api/notes/stats/stats-user")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "note-service"
