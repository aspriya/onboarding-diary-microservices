"""Async SQLAlchemy engine/session factory and FastAPI dependency."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


def create_async_engine_from_url(url: str):
    """Create an async SQLAlchemy engine from a database URL."""
    return create_async_engine(url, echo=False, future=True)


def create_engine(url: str):
    """Alias for create_async_engine_from_url used by entry services."""
    return create_async_engine(url, echo=False, future=True)


def create_session_factory(engine):
    """Create an async session factory from an engine."""
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class AsyncSessionFactory:
    """Creates an async session maker bound to an engine."""

    def __init__(self, engine):
        self.session_maker = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    def __call__(self) -> AsyncSession:
        return self.session_maker()


async def get_db_session(request) -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding async database sessions."""
    session_factory: AsyncSessionFactory = request.app.state.db_session_factory
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
