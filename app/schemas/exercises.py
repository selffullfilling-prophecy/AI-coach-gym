from __future__ import annotations

from pydantic import BaseModel, Field


class ExerciseResponse(BaseModel):
    slug: str
    title: str
    description: str
    route: str
    is_available: bool
    created_at: str
    created_by: str


class ExerciseCreateRequest(BaseModel):
    title: str = Field(min_length=2)
    slug: str = ""
    description: str = ""
    created_by: str = "admin"

