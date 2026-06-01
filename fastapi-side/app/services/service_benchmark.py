from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import suppress
import inspect
import json
import time
from typing import Protocol

from app.schemas.service import ServiceBenchmarkResponse, StreamEvent


class MysqlAdapterProtocol(Protocol):
    def get_attractions(
        self,
        start_month: int,
        end_month: int,
    ) -> list[dict] | Awaitable[list[dict]]: ...


class PostgresAdapterProtocol(Protocol):
    def count_by_month(
        self,
        start_month: int,
        end_month: int,
    ) -> int | Awaitable[int]: ...


class RedisAdapterProtocol(Protocol):
    def get_user(self, user_id: int) -> str | Awaitable[str]: ...


class ServiceBenchmark:
    def __init__(
        self,
        mysql_adapter: MysqlAdapterProtocol,
        postgres_adapter: PostgresAdapterProtocol,
        redis_adapter: RedisAdapterProtocol,
    ) -> None:
        self.mysql_adapter = mysql_adapter
        self.postgres_adapter = postgres_adapter
        self.redis_adapter = redis_adapter

    async def _call_adapter(self, method: Callable[..., object], *args: object) -> object:
        if inspect.iscoroutinefunction(method):
            return await method(*args)
        result = await asyncio.to_thread(method, *args)
        if inspect.isawaitable(result):
            return await result
        return result

    def _build_response(
        self,
        mode: str,
        started_at: float,
        result: int,
    ) -> ServiceBenchmarkResponse:
        return ServiceBenchmarkResponse(
            mode=mode,
            result=result,
            elapsedMs=int((time.perf_counter() - started_at) * 1000),
        )

    def _count_mysql_business_logic(self, attractions: list[dict]) -> int:
        count = 0
        for attraction in attractions:
            counter = int(attraction["counter"])
            if counter <= 0:
                raise ValueError("counter must be positive")
            attraction["counter"] = counter - 1
            count += 1
        return count

    async def _aggregate_sync(self, start_month: int, end_month: int) -> int:
        attractions = await self._call_adapter(
            self.mysql_adapter.get_attractions,
            start_month,
            end_month,
        )
        mysql_counter = self._count_mysql_business_logic(attractions)
        redis_value = await self._call_adapter(self.redis_adapter.get_user, 1)
        postgres_count = await self._call_adapter(
            self.postgres_adapter.count_by_month,
            start_month,
            end_month,
        )

        return mysql_counter + postgres_count + (1 if redis_value.strip() else 0)

    async def sync(self, start_month: int, end_month: int) -> ServiceBenchmarkResponse:
        started_at = time.perf_counter()
        result = await self._aggregate_sync(start_month, end_month)
        return self._build_response("sync", started_at, result)

    async def async_mode(
        self,
        start_month: int,
        end_month: int,
    ) -> ServiceBenchmarkResponse:
        started_at = time.perf_counter()
        mysql_task = self._call_adapter(
            self.mysql_adapter.get_attractions,
            start_month,
            end_month,
        )
        redis_task = self._call_adapter(self.redis_adapter.get_user, 1)
        postgres_task = self._call_adapter(
            self.postgres_adapter.count_by_month,
            start_month,
            end_month,
        )

        attractions, redis_value, postgres_count = await asyncio.gather(
            mysql_task,
            redis_task,
            postgres_task,
        )

        mysql_counter = self._count_mysql_business_logic(attractions)
        result = mysql_counter + postgres_count + (1 if redis_value.strip() else 0)
        return self._build_response("async", started_at, result)

    async def stream(
        self,
        start_month: int,
        end_month: int,
    ) -> AsyncIterator[str]:
        queue: asyncio.Queue[StreamEvent | None] = asyncio.Queue()
        results: dict[str, int | str] = {}

        def serialize_event(event: StreamEvent) -> str:
            return f"event: message\ndata: {json.dumps(event.model_dump())}\n\n"

        async def run_mysql() -> None:
            attractions = await self._call_adapter(
                self.mysql_adapter.get_attractions,
                start_month,
                end_month,
            )
            counter = self._count_mysql_business_logic(attractions)
            results["mysql"] = counter
            await queue.put(
                StreamEvent(
                    step="MYSQL_DONE",
                    message="MySQL lookup and counter processing done",
                    value=counter,
                )
            )

        async def run_redis() -> None:
            value = await self._call_adapter(self.redis_adapter.get_user, 1)
            results["redis"] = value
            await queue.put(
                StreamEvent(
                    step="REDIS_DONE",
                    message="Redis lookup done",
                    value=value,
                )
            )

        async def run_postgres() -> None:
            count = await self._call_adapter(
                self.postgres_adapter.count_by_month,
                start_month,
                end_month,
            )
            results["postgres"] = count
            await queue.put(
                StreamEvent(
                    step="POSTGRES_DONE",
                    message="PostgreSQL count done",
                    value=count,
                )
            )

        async def producer() -> None:
            try:
                await queue.put(StreamEvent(step="START", message="async I/O started"))
                await asyncio.gather(run_mysql(), run_redis(), run_postgres())

                total = (
                    int(results["mysql"])
                    + int(results["postgres"])
                    + (1 if str(results["redis"]).strip() else 0)
                )
                await queue.put(
                    StreamEvent(
                        step="DONE",
                        message="all tasks completed",
                        value=total,
                    )
                )
            except Exception as exc:
                await queue.put(
                    StreamEvent(
                        step="ERROR",
                        message=str(exc),
                    )
                )
            finally:
                await queue.put(None)

        producer_task = asyncio.create_task(producer())

        try:
            while True:
                event = await queue.get()
                if event is None:
                    break
                yield serialize_event(event)
        finally:
            if not producer_task.done():
                producer_task.cancel()
                with suppress(asyncio.CancelledError):
                    await producer_task
