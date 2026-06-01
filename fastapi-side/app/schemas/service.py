from __future__ import annotations

from pydantic import BaseModel


class ServiceBenchmarkResponse(BaseModel):
    mode: str
    result: int
    elapsedMs: int


class StreamEvent(BaseModel):
    step: str
    message: str
    value: int | str | None = None
