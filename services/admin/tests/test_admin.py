"""Tests for admin service endpoints."""

import pytest

from tests.conftest import make_admin_token, make_recruit_token


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "admin-service"


@pytest.mark.asyncio
async def test_create_user(client):
    token = make_admin_token()
    response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "newuser@example.com",
            "password": "Password1",
            "name": "New User",
            "role": "recruit",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["name"] == "New User"
    assert data["role"] == "recruit"


@pytest.mark.asyncio
async def test_create_user_forbidden_for_recruit(client):
    token = make_recruit_token()
    response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "forbidden@example.com",
            "password": "Password1",
            "name": "Forbidden User",
            "role": "recruit",
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_users(client):
    token = make_admin_token()
    await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "listuser@example.com",
            "password": "Password1",
            "name": "List User",
        },
    )

    response = await client.get(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert "page" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_user(client):
    token = make_admin_token()
    create_response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "getuser@example.com",
            "password": "Password1",
            "name": "Get User",
        },
    )
    user_id = create_response.json()["id"]

    response = await client.get(
        f"/api/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "getuser@example.com"


@pytest.mark.asyncio
async def test_update_user(client):
    token = make_admin_token()
    create_response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "updateuser@example.com",
            "password": "Password1",
            "name": "Update User",
        },
    )
    user_id = create_response.json()["id"]

    response = await client.put(
        f"/api/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Updated Name",
            "role": "manager",
            "department": "Engineering",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["role"] == "manager"
    assert data["department"] == "Engineering"


@pytest.mark.asyncio
async def test_deactivate_user(client):
    token = make_admin_token()
    create_response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "deactivate@example.com",
            "password": "Password1",
            "name": "Deactivate User",
        },
    )
    user_id = create_response.json()["id"]

    response = await client.delete(
        f"/api/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


@pytest.mark.asyncio
async def test_cannot_deactivate_self(client):
    admin_id = "admin-user-id"
    token = make_admin_token(user_id=admin_id)

    response = await client.delete(
        f"/api/admin/users/{admin_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_duplicate_email(client):
    token = make_admin_token()
    await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "dup@example.com",
            "password": "Password1",
            "name": "First Dup",
        },
    )
    response = await client.post(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "dup@example.com",
            "password": "Password1",
            "name": "Second Dup",
        },
    )
    assert response.status_code == 409
