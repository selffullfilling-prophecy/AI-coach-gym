from __future__ import annotations

from pydantic import BaseModel, Field


class AuthRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class UserCreateRequest(AuthRequest):
    role: str = "user"


class UserResponse(BaseModel):
    username: str
    role: str

