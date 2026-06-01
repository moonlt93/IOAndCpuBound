from __future__ import annotations

from contextlib import asynccontextmanager
from concurrent.futures import Executor, ProcessPoolExecutor
from typing import Callable

from fastapi import FastAPI

from app.adapters.mysql_adapter import MysqlAdapter
from app.adapters.postgres_adapter import PostgresAdapter
from app.adapters.redis_adapter import RedisAdapter
from app.api.cpu import router as cpu_router
from app.api.service import router as service_router
from app.core.settings import get_settings
from app.services.service_benchmark import ServiceBenchmark

settings = get_settings()
ExecutorFactory = Callable[[int], Executor]
ServiceBenchmarkFactory = Callable[[], ServiceBenchmark]


def create_app(
    executor_factory: ExecutorFactory | None = None,
    service_benchmark_factory: ServiceBenchmarkFactory | None = None,
) -> FastAPI:
    if executor_factory is None:
        executor_factory = lambda max_workers: ProcessPoolExecutor(max_workers=max_workers)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        mysql_adapter = None
        postgres_adapter = None
        redis_adapter = None
        if service_benchmark_factory is None:
            mysql_adapter = MysqlAdapter()
            postgres_adapter = PostgresAdapter()
            redis_adapter = RedisAdapter()
            service_benchmark = ServiceBenchmark(
                mysql_adapter=mysql_adapter,
                postgres_adapter=postgres_adapter,
                redis_adapter=redis_adapter,
            )
        else:
            service_benchmark = service_benchmark_factory()
        app.state.executor_factory = executor_factory
        app.state.process_pool = None
        app.state.process_pool_workers = settings.process_pool_workers
        app.state.service_benchmark = service_benchmark
        try:
            yield
        finally:
            if redis_adapter is not None:
                redis_adapter.close()
            if mysql_adapter is not None:
                mysql_adapter.close()
            if postgres_adapter is not None:
                postgres_adapter.close()
            process_pool = app.state.process_pool
            if process_pool is not None:
                process_pool.shutdown(wait=True, cancel_futures=True)

    app = FastAPI(
        title="FastAPI CPU Bound Benchmark",
        lifespan=lifespan,
    )
    app.include_router(cpu_router)
    app.include_router(service_router)
    return app


app = create_app()
