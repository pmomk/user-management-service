from __future__ import annotations

from pydantic import BaseModel
from typing import Any


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []


class ErrorResponse(BaseModel):
    error: ErrorBody


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str = "1.0.0"
    extra: dict[str, Any] = {}