from __future__ import annotations

from datetime import datetime

import pymysql

from app.adapters.pooling import SimpleConnectionPool
from app.core.settings import get_settings

settings = get_settings()


class MysqlAdapter:
    def __init__(self) -> None:
        self._pool = SimpleConnectionPool(
            self._create_connection,
            max_size=settings.mysql_pool_size,
        )

    def _create_connection(self) -> pymysql.Connection:
        return pymysql.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_db,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )

    def get_attractions(self, start_month: int, end_month: int) -> list[dict]:
        with self._pool.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT SLEEP(2)")
                cursor.execute(
                    """
                    SELECT id, counter, created_at
                    FROM attractions
                    WHERE created_at >= %s
                      AND created_at < %s
                    """,
                    (
                        datetime(2025, start_month, 1, 0, 0, 0),
                        datetime(2025, end_month, 1, 0, 0, 0),
                    ),
                )
                return list(cursor.fetchall())

    def close(self) -> None:
        self._pool.close()
