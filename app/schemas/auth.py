from __future__ import annotations

from pydantic import BaseModel, Field


class AuthRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class UserCreateRequest(AuthRequest):
    role: str = "user"
    email: str = ""


class GoogleAuthRequest(BaseModel):
    credential: str = Field(min_length=1)


class GoogleAccessTokenRequest(BaseModel):
    access_token: str = Field(min_length=1)


class UserResponse(BaseModel):
    username: str
    role: str
    email: str = ""
    display_name: str = ""
    avatar_url: str = ""
    auth_provider: str = "password"


class AuthSessionResponse(BaseModel):
    user: UserResponse
    access_token: str
    token_type: str = "bearer"
