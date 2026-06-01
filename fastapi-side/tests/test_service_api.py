from collections.abc import AsyncIterator
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from app.main import create_app
from app.schemas.service import ServiceBenchmarkResponse


class FakeServiceBenchmark:
    async def sync(self, start_month: int, end_month: int) -> ServiceBenchmarkResponse:
        return ServiceBenchmarkResponse(mode="sync", result=11, elapsedMs=10)

    async def async_mode(
        self,
        start_month: int,
        end_month: int,
    ) -> ServiceBenchmarkResponse:
        return ServiceBenchmarkResponse(mode="async", result=11, elapsedMs=11)

    async def stream(self, start_month: int, end_month: int) -> AsyncIterator[str]:
        yield 'event: message\ndata: {"step":"START","message":"async I/O started"}\n\n'
        yield 'event: message\ndata: {"step":"DONE","message":"all tasks completed","value":11}\n\n'


def build_test_app():
    return create_app(
        executor_factory=lambda max_workers: ThreadPoolExecutor(max_workers=max_workers),
        service_benchmark_factory=FakeServiceBenchmark,
    )


def test_service_sync_returns_expected_payload() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/service/sync", params={"startMonth": 1, "endMonth": 4})

    assert response.status_code == 200
    assert response.json() == {"mode": "sync", "result": 11, "elapsedMs": 10}


def test_service_async_returns_expected_payload() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get(
            "/service/async",
            params={"startMonth": 1, "endMonth": 4},
        )

    assert response.status_code == 200
    assert response.json() == {"mode": "async", "result": 11, "elapsedMs": 11}


def test_service_stream_returns_sse_body() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/service/stream", params={"startMonth": 1, "endMonth": 4})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert '"step":"START"' in response.text
    assert '"step":"DONE"' in response.text


def test_service_rejects_invalid_month_range() -> None:
    with TestClient(build_test_app()) as client:
        response = client.get("/service/sync", params={"startMonth": 4, "endMonth": 4})

    assert response.status_code == 400
    assert response.json()["detail"] == "startMonth must be less than endMonth"
