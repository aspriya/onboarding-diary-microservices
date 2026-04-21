from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from tests.conftest import (
    ADMIN_HEADERS,
    MANAGER_HEADERS,
    OTHER_RECRUIT_HEADERS,
    RECRUIT_HEADERS,
)

pytestmark = pytest.mark.asyncio


async def _create_template(client: AsyncClient) -> dict:
    payload = {
        "name": "Week 1 Onboarding",
        "description": "First week tasks",
        "items": [
            {"title": "Set up laptop", "description": "Get IT setup done", "sort_order": 1},
            {"title": "Meet team", "description": "Team introductions", "sort_order": 2},
        ],
    }
    resp = await client.post("/api/checklists/templates", json=payload, headers=ADMIN_HEADERS)
    return resp.json()


# ---- Template Tests ----


async def test_create_template(client: AsyncClient):
    payload = {
        "name": "Week 1 Onboarding",
        "description": "First week tasks",
        "items": [
            {"title": "Set up laptop", "description": "Get IT setup done", "sort_order": 1},
            {"title": "Meet team", "description": "Team introductions", "sort_order": 2},
        ],
    }
    resp = await client.post("/api/checklists/templates", json=payload, headers=ADMIN_HEADERS)
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Week 1 Onboarding"
    assert len(data["items"]) == 2
    assert data["created_by"] == "admin-001"


async def test_create_template_non_admin(client: AsyncClient):
    payload = {
        "name": "Forbidden Template",
        "description": "Should fail",
        "items": [{"title": "Item 1", "sort_order": 1}],
    }
    resp = await client.post("/api/checklists/templates", json=payload, headers=RECRUIT_HEADERS)
    assert resp.status_code == 403


async def test_create_template_no_items(client: AsyncClient):
    payload = {
        "name": "Empty Template",
        "description": "No items",
        "items": [],
    }
    resp = await client.post("/api/checklists/templates", json=payload, headers=ADMIN_HEADERS)
    assert resp.status_code == 422


async def test_list_templates(client: AsyncClient):
    await _create_template(client)
    resp = await client.get("/api/checklists/templates", headers=ADMIN_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 1


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_assign_checklist(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    resp = await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)
    assert resp.status_code == 201
    data = resp.json()
    assert data["user_id"] == "recruit-001"
    assert data["name"] == template["name"]
    assert len(data["items"]) == 2


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_get_my_checklists(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)

    resp = await client.get("/api/checklists/mine", headers=RECRUIT_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 1


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_toggle_item_complete(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    assign_resp = await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)
    checklist = assign_resp.json()

    item = checklist["items"][0]
    resp = await client.patch(
        f"/api/checklists/{checklist['id']}/items/{item['id']}",
        json={"is_completed": True, "notes": "Done!"},
        headers=RECRUIT_HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_completed"] is True
    assert data["completed_at"] is not None
    assert data["notes"] == "Done!"


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_auto_complete_checklist(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    assign_resp = await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)
    checklist = assign_resp.json()

    # Complete all items
    for item in checklist["items"]:
        await client.patch(
            f"/api/checklists/{checklist['id']}/items/{item['id']}",
            json={"is_completed": True},
            headers=RECRUIT_HEADERS,
        )

    # Check checklist is auto-completed
    resp = await client.get(
        f"/api/checklists/mine/{checklist['id']}", headers=RECRUIT_HEADERS
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["completed_at"] is not None


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_uncheck_clears_completion(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    assign_resp = await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)
    checklist = assign_resp.json()

    # Complete all items
    for item in checklist["items"]:
        await client.patch(
            f"/api/checklists/{checklist['id']}/items/{item['id']}",
            json={"is_completed": True},
            headers=RECRUIT_HEADERS,
        )

    # Uncheck first item
    first_item = checklist["items"][0]
    await client.patch(
        f"/api/checklists/{checklist['id']}/items/{first_item['id']}",
        json={"is_completed": False},
        headers=RECRUIT_HEADERS,
    )

    # Checklist should no longer be completed
    resp = await client.get(
        f"/api/checklists/mine/{checklist['id']}", headers=RECRUIT_HEADERS
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["completed_at"] is None


@patch("app.crud.validate_recruit", new_callable=AsyncMock, return_value=True)
async def test_cannot_update_others_checklist(mock_validate, client: AsyncClient):
    template = await _create_template(client)
    payload = {"template_id": template["id"], "user_id": "recruit-001"}
    assign_resp = await client.post("/api/checklists/assign", json=payload, headers=MANAGER_HEADERS)
    checklist = assign_resp.json()
    item = checklist["items"][0]

    # Other recruit tries to toggle
    resp = await client.patch(
        f"/api/checklists/{checklist['id']}/items/{item['id']}",
        json={"is_completed": True},
        headers=OTHER_RECRUIT_HEADERS,
    )
    assert resp.status_code == 404
