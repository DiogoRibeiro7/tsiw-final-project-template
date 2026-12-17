"""Input and output schemas of the API (they appear in the OpenAPI specification)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TokenRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class NewUser(BaseModel):
    email: str
    password: str = Field(min_length=8)
    role: Literal["admin", "user"] = "user"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    role: str


class NewTask(BaseModel):
    type: str
    parameters: dict = Field(default_factory=dict)
    idempotency_key: str | None = Field(default=None, max_length=100)


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    type: str
    parameters: dict
    status: str
    attempts: int
    result: dict | None
    error: str | None
    created_at: datetime
    updated_at: datetime
