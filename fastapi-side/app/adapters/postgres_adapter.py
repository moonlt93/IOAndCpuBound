from __future__ import annotations

from datetime import datetime

import psycopg

from app.adapters.pooling import SimpleConnectionPool
from app.core.settings import get_settings

settings = get_settings()


class PostgresAdapter:
    def __init__(self) -> None:
        self._pool = SimpleConnectionPool(
            self._create_connection,
            max_size=settings.postgres_pool_size,
        )

    def _create_connection(self) -> psycopg.Connection:
        return psycopg.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            user=settings.postgres_user,
            password=settings.postgres_password,
            dbname=settings.postgres_db,
            autocommit=True,
        )

    def count_by_month(self, start_month: int, end_month: int) -> int:
        with self._pool.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_sleep(2)")
                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM attractions
                    WHERE created_at >= %s
                      AND created_at < %s
                    """,
                    (
                        datetime(2025, start_month, 1, 0, 0, 0),
                        datetime(2025, end_month, 1, 0, 0, 0),
                    ),
                )
                row = cursor.fetchone()
                return int(row[0] if row else 0)

    def close(self) -> None:
        self._pool.close()
