from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.settings import Settings


def create_postgres_session_factory(
    settings: Settings,
) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(
        settings.postgres_url,
        pool_size=settings.postgres_pool_size,
        max_overflow=settings.postgres_max_overflow,
        pool_pre_ping=True,
        pool_recycle=1800,
    )
    return async_sessionmaker(
        engine,
        expire_on_commit=False,
        autoflush=False,
    )
