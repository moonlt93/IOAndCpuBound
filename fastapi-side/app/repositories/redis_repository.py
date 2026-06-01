from __future__ import annotations

import redis.asyncio as redis


class RedisRepository:
    def __init__(self, client: redis.Redis) -> None:
        self._client = client

    async def get_user(self, user_id: int) -> str:
        value = await self._client.get(f"user:{user_id}")
        return value or "NOT_FOUND"
