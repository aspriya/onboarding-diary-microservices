"""Tests for auth service endpoints."""

import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "auth-service"


@pytest.mark.asyncio
async def test_register_success(client):
    response = await client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "Password1",
            "name": "Test User",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert "token" in data
    assert data["user"]["email"] == "test@example.com"
    assert data["user"]["name"] == "Test User"
    assert data["user"]["role"] == "recruit"
    assert data["user"]["is_active"] is True


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    await client.post(
        "/api/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "Password1",
            "name": "First User",
        },
    )
    response = await client.post(
        "/api/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "Password1",
            "name": "Second User",
        },
    )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_weak_password(client):
    response = await client.post(
        "/api/auth/register",
        json={
            "email": "weak@example.com",
            "password": "short",
            "name": "Weak Password",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_name(client):
    response = await client.post(
        "/api/auth/register",
        json={
            "email": "shortname@example.com",
            "password": "Password1",
            "name": "A",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post(
        "/api/auth/register",
        json={
            "email": "login@example.com",
            "password": "Password1",
            "name": "Login User",
        },
    )
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "Password1",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert data["user"]["email"] == "login@example.com"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post(
        "/api/auth/register",
        json={
            "email": "wrongpass@example.com",
            "password": "Password1",
            "name": "Wrong Pass",
        },
    )
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword1",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_email(client):
    response = await client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "Password1",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_profile(client):
    reg_response = await client.post(
        "/api/auth/register",
        json={
            "email": "profile@example.com",
            "password": "Password1",
            "name": "Profile User",
        },
    )
    token = reg_response.json()["token"]

    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "profile@example.com"
    assert data["name"] == "Profile User"


@pytest.mark.asyncio
async def test_get_profile_no_token(client):
    response = await client.get("/api/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_profile(client):
    reg_response = await client.post(
        "/api/auth/register",
        json={
            "email": "update@example.com",
            "password": "Password1",
            "name": "Update User",
        },
    )
    token = reg_response.json()["token"]

    response = await client.put(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Updated Name",
            "department": "Engineering",
            "theme_preference": "dark",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["department"] == "Engineering"
    assert data["theme_preference"] == "dark"


@pytest.mark.asyncio
async def test_login_inactive_user(client):
    reg_response = await client.post(
        "/api/auth/register",
        json={
            "email": "inactive@example.com",
            "password": "Password1",
            "name": "Inactive User",
        },
    )
    token = reg_response.json()["token"]
    user_id = reg_response.json()["user"]["id"]

    from sqlalchemy import update

    from app.models import User

    session_factory = client._transport.app.state.db_session_factory
    async with session_factory() as session:
        await session.execute(update(User).where(User.id == user_id).values(is_active=False))
        await session.commit()

    response = await client.post(
        "/api/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "Password1",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout(client):
    reg_response = await client.post(
        "/api/auth/register",
        json={
            "email": "logout@example.com",
            "password": "Password1",
            "name": "Logout User",
        },
    )
    token = reg_response.json()["token"]

    response = await client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully"
