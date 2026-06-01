from concurrent.futures import ThreadPoolExecutor
from collections.abc import AsyncIterator

from fastapi.testclient import TestClient

from app.main import create_app
from app.schemas.service import ServiceBenchmarkResponse


class FakeServiceBenchmark:
    async def sync(self, start_month: int, end_month: int) -> ServiceBenchmarkResponse:
        return ServiceBenchmarkResponse(mode="sync", result=0, elapsedMs=0)

    async def async_mode(
        self,
        start_month: int,
        end_month: int,
    ) -> ServiceBenchmarkResponse:
        return ServiceBenchmarkResponse(mode="async", result=0, elapsedMs=0)

    async def stream(self, start_month: int, end_month: int) -> AsyncIterator[str]:
        yield 'event: message\ndata: {"step":"DONE","message":"all tasks completed","value":0}\n\n'


def build_test_app():
    return create_app(
        executor_factory=lambda max_workers: ThreadPoolExecutor(max_workers=max_workers),
        service_benchmark_factory=FakeServiceBenchmark,
    )


def test_non_process_endpoints_do_not_create_process_pool() -> None:
    executor_factory_calls = 0

    def executor_factory(max_workers: int) -> ThreadPoolExecutor:
        nonlocal executor_factory_calls
        executor_factory_calls += 1
        return ThreadPoolExecutor(max_workers=max_workers)

    app = create_app(
        executor_factory=executor_factory,
        service_benchmark_factory=FakeServiceBenchmark,
    )

    with TestClient(app) as client:
        health = client.get("/health")
        service = client.get("/service/sync", params={"startMonth": 1, "endMonth": 4})

    assert health.status_code == 200
    assert service.status_code == 200
    assert executor_factory_calls == 0


def test_cpu_process_creates_process_pool_lazily() -> None:
    executor_factory_calls = 0

    def executor_factory(max_workers: int) -> ThreadPoolExecutor:
        nonlocal executor_factory_calls
        executor_factory_calls += 1
        return ThreadPoolExecutor(max_workers=max_workers)

    app = create_app(
        executor_factory=executor_factory,
        service_benchmark_factory=FakeServiceBenchmark,
    )

    with TestClient(app) as client:
        response = client.get("/cpu/process", params={"n": 100, "chunks": 4})

    assert response.status_code == 200
    assert executor_factory_calls == 1


def test_health_returns_ok() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cpu_modes_return_same_prime_count() -> None:
    with TestClient(build_test_app()) as client:
        single = client.get("/cpu/single", params={"n": 100})
        async_blocking = client.get("/cpu/async-blocking", params={"n": 100})
        threadpool = client.get("/cpu/threadpool", params={"n": 100})
        process = client.get("/cpu/process", params={"n": 100, "chunks": 4})

    assert single.status_code == 200
    assert async_blocking.status_code == 200
    assert threadpool.status_code == 200
    assert process.status_code == 200

    counts = {
        single.json()["count"],
        async_blocking.json()["count"],
        threadpool.json()["count"],
        process.json()["count"],
    }
    assert counts == {25}

    process_payload = process.json()
    assert process_payload["chunks"] == 4
    assert process_payload["workers"] >= 1


def test_cpu_process_rejects_invalid_chunks() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/cpu/process", params={"n": 10, "chunks": 11})

    assert response.status_code == 400
    assert response.json()["detail"] == "chunks must be less than or equal to n"


def test_cpu_single_rejects_invalid_n() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/cpu/single", params={"n": 1})

    assert response.status_code == 400
    assert response.json()["detail"] == "n must be greater than or equal to 2"
