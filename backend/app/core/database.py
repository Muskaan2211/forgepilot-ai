from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.models.db import Base

_engine: Any | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def _database_runtime() -> tuple[Any | None, async_sessionmaker[AsyncSession] | None]:
    global _engine, _session_factory
    if _engine is not None:
        return _engine, _session_factory
    try:
        _engine = create_async_engine(settings.database_url, pool_pre_ping=True)
        _session_factory = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)
    except (ImportError, ModuleNotFoundError):
        # The dashboard demo remains usable before aiosqlite/asyncpg is installed.
        _engine = None
        _session_factory = None
    return _engine, _session_factory


async def init_db() -> None:
    engine, _ = _database_runtime()
    if engine is None:
        return
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncIterator[AsyncSession]:
    _, factory = _database_runtime()
    if factory is None:
        raise RuntimeError("Database driver is unavailable. Install backend requirements first.")
    async with factory() as session:
        yield session
