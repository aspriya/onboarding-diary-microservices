"""Async SQLAlchemy engine, session factory, and DeclarativeBase."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""


def create_engine(database_url: str):
    """Create an async SQLAlchemy engine."""
    return create_async_engine(database_url, echo=False, future=True)


def create_session_factory(engine) -> async_sessionmaker[AsyncSession]:
    """Create an async session factory bound to the given engine."""
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
