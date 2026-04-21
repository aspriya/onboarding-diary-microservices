"""Test fixtures for the Feedback service."""

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from shared.database import Base
from app.dependencies import get_db
from app.main import app

# Use SQLite async for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_feedback.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Create tables before each test and drop after."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """Override the get_db dependency for tests."""
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db

AUTH_HEADERS: dict[str, str] = {
    "X-User-Id": "user-1",
    "X-User-Email": "test@example.com",
    "X-User-Role": "recruit",
}

MANAGER_HEADERS: dict[str, str] = {
    "X-User-Id": "manager-1",
    "X-User-Email": "manager@example.com",
    "X-User-Role": "manager",
}

ADMIN_HEADERS: dict[str, str] = {
    "X-User-Id": "admin-1",
    "X-User-Email": "admin@example.com",
    "X-User-Role": "admin",
}

OTHER_USER_HEADERS: dict[str, str] = {
    "X-User-Id": "user-2",
    "X-User-Email": "other@example.com",
    "X-User-Role": "recruit",
}


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


def make_feedback_payload(**overrides: Any) -> dict[str, Any]:
    """Create a valid feedback payload with optional overrides."""
    payload: dict[str, Any] = {
        "date": "2024-06-15",
        "subject": "Great onboarding experience",
        "type": "Positive",
        "details": "The onboarding process was smooth and well-organized.",
    }
    payload.update(overrides)
    return payload
