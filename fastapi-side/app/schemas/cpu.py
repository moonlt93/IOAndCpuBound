from __future__ import annotations

from pydantic import BaseModel


class CpuBenchmarkResponse(BaseModel):
    mode: str
    n: int
    chunks: int | None = None
    workers: int | None = None
    count: int
    elapsedMs: int
    pid: int


class HealthResponse(BaseModel):
    status: str
