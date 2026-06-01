from __future__ import annotations

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


class MysqlRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def get_attractions(self, start_month: int, end_month: int) -> list[dict]:
        async with self._session_factory() as session:
            await session.execute(text("SELECT SLEEP(2)"))
            result = await session.execute(
                text(
                    """
                    SELECT id, counter, created_at
                    FROM attractions
                    WHERE created_at >= :start
                      AND created_at < :end
                    """
                ),
                {
                    "start": datetime(2025, start_month, 1, 0, 0, 0),
                    "end": datetime(2025, end_month, 1, 0, 0, 0),
                },
            )
            return [dict(row) for row in result.mappings().all()]
