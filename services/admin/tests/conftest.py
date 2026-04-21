"""Test fixtures for admin service."""

import asyncio
from collections.abc import AsyncGenerator
from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models import Base

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_admin.db"
TEST_JWT_SECRET = "test-secret"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    session_maker = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_engine) -> AsyncGenerator[AsyncClient, None]:
    from shared.database import AsyncSessionFactory

    from app.main import app

    app.state.db_session_factory = AsyncSessionFactory(db_engine)
    app.state.jwt_secret = TEST_JWT_SECRET

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


def make_admin_token(user_id: str = "admin-user-id") -> str:
    payload = {
        "user_id": user_id,
        "email": "admin@example.com",
        "role": "admin",
        "exp": datetime.now(timezone.utc) + timedelta(days=1),
    }
    return jwt.encode(payload, TEST_JWT_SECRET, algorithm="HS256")


def make_recruit_token(user_id: str = "recruit-user-id") -> str:
    payload = {
        "user_id": user_id,
        "email": "recruit@example.com",
        "role": "recruit",
        "exp": datetime.now(timezone.utc) + timedelta(days=1),
    }
    return jwt.encode(payload, TEST_JWT_SECRET, algorithm="HS256")
