from __future__ import annotations

from pydantic import BaseModel


class TemplateResponse(BaseModel):
    id: str
    exercise: str
    title: str
    description: str
    video_path: str
    public_url: str
    is_active: bool
    created_at: str
    created_by: str
    original_filename: str


class TemplateCreateResponse(TemplateResponse):
    pass

