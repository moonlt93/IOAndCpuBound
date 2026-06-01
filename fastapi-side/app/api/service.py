from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from app.schemas.service import ServiceBenchmarkResponse
from app.services.service_benchmark import ServiceBenchmark

router = APIRouter(prefix="/service", tags=["service"])


def validate_months(start_month: int, end_month: int) -> None:
    if start_month < 1 or start_month > 12:
        raise HTTPException(status_code=400, detail="startMonth must be 1..12")
    if end_month < 1 or end_month > 12:
        raise HTTPException(status_code=400, detail="endMonth must be 1..12")
    if start_month >= end_month:
        raise HTTPException(
            status_code=400,
            detail="startMonth must be less than endMonth",
        )


def get_service_benchmark(request: Request) -> ServiceBenchmark:
    return request.app.state.service_benchmark


@router.get("/sync", response_model=ServiceBenchmarkResponse)
async def service_sync(
    request: Request,
    start_month: int = Query(alias="startMonth"),
    end_month: int = Query(alias="endMonth"),
) -> ServiceBenchmarkResponse:
    validate_months(start_month, end_month)
    service_benchmark = get_service_benchmark(request)
    return await service_benchmark.sync(start_month, end_month)


@router.get("/async", response_model=ServiceBenchmarkResponse)
async def service_async(
    request: Request,
    start_month: int = Query(alias="startMonth"),
    end_month: int = Query(alias="endMonth"),
) -> ServiceBenchmarkResponse:
    validate_months(start_month, end_month)
    service_benchmark = get_service_benchmark(request)
    return await service_benchmark.async_mode(start_month, end_month)


@router.get("/stream")
async def service_stream(
    request: Request,
    start_month: int = Query(alias="startMonth"),
    end_month: int = Query(alias="endMonth"),
) -> StreamingResponse:
    validate_months(start_month, end_month)
    service_benchmark = get_service_benchmark(request)
    return StreamingResponse(
        service_benchmark.stream(start_month, end_month),
        media_type="text/event-stream",
    )
