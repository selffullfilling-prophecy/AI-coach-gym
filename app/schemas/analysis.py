from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AnalysisStartResponse(BaseModel):
    job_id: str
    status: str
    status_url: str


class AnalysisJobResponse(BaseModel):
    job_id: str
    exercise: str
    status: str
    created_at: str
    updated_at: str
    source_video_path: str
    artifact_urls: list[str] = Field(default_factory=list)
    result: dict[str, Any] | None = None
    error: str = ""


class TaekwondoMomentsRequest(BaseModel):
    target_pct: int = Field(ge=5, le=50)


class TaekwondoMomentsResponse(BaseModel):
    job_id: str
    target_pct: int
    moment_results: list[dict[str, Any]]
    artifact_urls: list[str] = Field(default_factory=list)
