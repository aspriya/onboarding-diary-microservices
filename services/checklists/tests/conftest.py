import asyncio
import sys
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Ensure app and shared are importable
services_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(services_dir))
sys.path.insert(0, str(services_dir.parent.parent / "shared"))

from app.dependencies import get_db
from app.main import app
from app.models import Base

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_checklists.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


ADMIN_HEADERS = {
    "X-User-Id": "admin-001",
    "X-User-Email": "admin@example.com",
    "X-User-Role": "admin",
}

MANAGER_HEADERS = {
    "X-User-Id": "manager-001",
    "X-User-Email": "manager@example.com",
    "X-User-Role": "manager",
}

RECRUIT_HEADERS = {
    "X-User-Id": "recruit-001",
    "X-User-Email": "recruit@example.com",
    "X-User-Role": "recruit",
}

OTHER_RECRUIT_HEADERS = {
    "X-User-Id": "recruit-002",
    "X-User-Email": "other@example.com",
    "X-User-Role": "recruit",
}
