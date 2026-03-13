from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=255)
    max_users: int = Field(default=100, ge=1, le=100000)


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    slug: str | None = Field(default=None, min_length=2, max_length=255)
    max_users: int | None = Field(default=None, ge=1, le=100000)
    is_active: bool | None = None


class OrganizationPublic(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    max_users: int
    is_active: bool
    created_at: datetime
    updated_at: datetime