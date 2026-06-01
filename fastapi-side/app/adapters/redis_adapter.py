from __future__ import annotations

import redis

from app.core.settings import get_settings

settings = get_settings()


class RedisAdapter:
    def __init__(self) -> None:
        self._client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            decode_responses=True,
        )

    def get_user(self, user_id: int) -> str:
        value = self._client.get(f"user:{user_id}")
        return value or "NOT_FOUND"

    def close(self) -> None:
        self._client.close()
