from __future__ import annotations

import asyncio
import os
import time
from concurrent.futures import ProcessPoolExecutor

from fastapi import APIRouter, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from app.core.settings import get_settings
from app.schemas.cpu import CpuBenchmarkResponse, HealthResponse
from app.services.prime_service import build_ranges, count_primes

router = APIRouter()
settings = get_settings()


def get_process_pool(request: Request) -> ProcessPoolExecutor:
    process_pool = request.app.state.process_pool
    if process_pool is None:
        process_pool = request.app.state.executor_factory(settings.process_pool_workers)
        request.app.state.process_pool = process_pool
    return process_pool


def validate_cpu_inputs(n: int, chunks: int | None = None) -> None:
    if n < 2:
        raise HTTPException(status_code=400, detail="n must be greater than or equal to 2")
    if chunks is None:
        return
    if chunks < 1:
        raise HTTPException(status_code=400, detail="chunks must be greater than or equal to 1")
    if chunks > n:
        raise HTTPException(status_code=400, detail="chunks must be less than or equal to n")


def build_response(
    mode: str,
    n: int,
    started_at: float,
    count: int,
    *,
    chunks: int | None = None,
    workers: int | None = None,
) -> CpuBenchmarkResponse:
    return CpuBenchmarkResponse(
        mode=mode,
        n=n,
        chunks=chunks,
        workers=workers,
        count=count,
        elapsedMs=int((time.perf_counter() - started_at) * 1000),
        pid=os.getpid(),
    )


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/cpu/single", response_model=CpuBenchmarkResponse)
def cpu_single(
    n: int = Query(default=settings.default_n, description="Inclusive upper bound"),
) -> CpuBenchmarkResponse:
    validate_cpu_inputs(n)
    started_at = time.perf_counter()
    count = count_primes(1, n)
    return build_response("single", n, started_at, count)


@router.get("/cpu/async-blocking", response_model=CpuBenchmarkResponse)
async def cpu_async_blocking(
    n: int = Query(default=settings.default_n, description="Inclusive upper bound"),
) -> CpuBenchmarkResponse:
    validate_cpu_inputs(n)
    started_at = time.perf_counter()
    count = count_primes(1, n)
    return build_response("async-blocking", n, started_at, count)


@router.get("/cpu/threadpool", response_model=CpuBenchmarkResponse)
async def cpu_threadpool(
    n: int = Query(default=settings.default_n, description="Inclusive upper bound"),
) -> CpuBenchmarkResponse:
    validate_cpu_inputs(n)
    started_at = time.perf_counter()
    count = await run_in_threadpool(count_primes, 1, n)
    return build_response("threadpool", n, started_at, count)


@router.get("/cpu/process", response_model=CpuBenchmarkResponse)
async def cpu_process(
    request: Request,
    n: int = Query(default=settings.default_n, description="Inclusive upper bound"),
    chunks: int = Query(default=settings.default_chunks, description="Number of work splits"),
) -> CpuBenchmarkResponse:
    validate_cpu_inputs(n, chunks)

    process_pool = get_process_pool(request)
    process_pool_workers: int = request.app.state.process_pool_workers

    started_at = time.perf_counter()
    loop = asyncio.get_running_loop()
    tasks = [
        loop.run_in_executor(process_pool, count_primes, start, end)
        for start, end in build_ranges(n, chunks)
    ]
    results = await asyncio.gather(*tasks)

    return build_response(
        "process",
        n,
        started_at,
        sum(results),
        chunks=chunks,
        workers=process_pool_workers,
    )
