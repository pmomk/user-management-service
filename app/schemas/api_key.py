from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class APIKeyCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    scopes: list[str] = Field(default_factory=list)
    expires_at: datetime | None = None


class APIKeyCreateResponse(BaseModel):
    id: uuid.UUID
    name: str
    scopes: list[str]
    is_active: bool
    expires_at: datetime | None
    created_at: datetime
    api_key: str


class APIKeyPublic(BaseModel):
    id: uuid.UUID
    name: str
    scopes: list[str]
    is_active: bool
    expires_at: datetime | None
    last_used_at: datetime | None
    created_at: datetime