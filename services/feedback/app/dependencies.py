"""FastAPI dependencies for the Feedback service."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import create_engine, create_session_factory

from .config import settings

engine = create_engine(settings.DATABASE_URL)
async_session_factory = create_session_factory(engine)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session."""
    async with async_session_factory() as session:
        yield session
