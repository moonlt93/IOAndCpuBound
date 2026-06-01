import asyncio
import json

from app.services.service_benchmark import ServiceBenchmark


class FakeMysqlAdapter:
    def __init__(self, attractions: list[dict] | None = None) -> None:
        self._attractions = attractions or [
            {"id": 1, "counter": 100, "created_at": "2025-01-03T00:00:00"},
            {"id": 2, "counter": 99, "created_at": "2025-01-04T00:00:00"},
        ]

    async def get_attractions(self, start_month: int, end_month: int) -> list[dict]:
        return self._attractions


class FakePostgresAdapter:
    async def count_by_month(self, start_month: int, end_month: int) -> int:
        return 5


class FakeRedisAdapter:
    async def get_user(self, user_id: int) -> str:
        return "name-1"


class SyncMysqlAdapter:
    def get_attractions(self, start_month: int, end_month: int) -> list[dict]:
        return [
            {"id": 1, "counter": 100, "created_at": "2025-01-03T00:00:00"},
            {"id": 2, "counter": 99, "created_at": "2025-01-04T00:00:00"},
        ]


class SyncPostgresAdapter:
    def count_by_month(self, start_month: int, end_month: int) -> int:
        return 5


class SyncRedisAdapter:
    def get_user(self, user_id: int) -> str:
        return "name-1"


def build_service(attractions: list[dict] | None = None) -> ServiceBenchmark:
    return ServiceBenchmark(
        mysql_adapter=FakeMysqlAdapter(attractions),
        postgres_adapter=FakePostgresAdapter(),
        redis_adapter=FakeRedisAdapter(),
    )


def test_sync_returns_expected_result() -> None:
    response = asyncio.run(build_service().sync(1, 4))

    assert response.mode == "sync"
    assert response.result == 8
    assert response.elapsedMs >= 0


def test_async_returns_expected_result() -> None:
    response = asyncio.run(build_service().async_mode(1, 4))

    assert response.mode == "async"
    assert response.result == 8
    assert response.elapsedMs >= 0


def test_sync_decrements_counter_like_webflux() -> None:
    attractions = [
        {"id": 1, "counter": 100, "created_at": "2025-01-03T00:00:00"},
        {"id": 2, "counter": 99, "created_at": "2025-01-04T00:00:00"},
    ]

    response = asyncio.run(build_service(attractions).sync(1, 4))

    assert response.result == 8
    assert [attraction["counter"] for attraction in attractions] == [99, 98]


def test_stream_emits_progress_and_done_events() -> None:
    async def collect() -> list[str]:
        events: list[str] = []
        async for chunk in build_service().stream(1, 4):
            events.append(chunk)
        return events

    chunks = asyncio.run(collect())

    parsed = []
    for chunk in chunks:
        data_line = next(line for line in chunk.splitlines() if line.startswith("data: "))
        parsed.append(json.loads(data_line.removeprefix("data: ")))

    steps = [event["step"] for event in parsed]
    assert steps[0] == "START"
    assert set(steps[1:4]) == {"MYSQL_DONE", "REDIS_DONE", "POSTGRES_DONE"}
    assert steps[-1] == "DONE"
    assert parsed[-1]["value"] == 8


def test_sync_adapters_are_supported_via_thread_offload() -> None:
    service = ServiceBenchmark(
        mysql_adapter=SyncMysqlAdapter(),
        postgres_adapter=SyncPostgresAdapter(),
        redis_adapter=SyncRedisAdapter(),
    )

    sync_response = asyncio.run(service.sync(1, 4))
    async_response = asyncio.run(service.async_mode(1, 4))

    assert sync_response.result == 8
    assert async_response.result == 8
