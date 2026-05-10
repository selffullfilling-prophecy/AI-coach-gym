from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Any
import traceback
import uuid

from app.core.config import get_settings
from app.schemas.analysis import AnalysisJobResponse, TaekwondoMomentsResponse


TERMINAL_STATUSES = {"succeeded", "failed"}


def _now() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")


@dataclass
class AnalysisJob:
    job_id: str
    exercise: str
    source_video_path: Path
    options: dict[str, Any]
    status: str = "queued"
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)
    result: dict[str, Any] | None = None
    error: str = ""

    def to_response(self) -> AnalysisJobResponse:
        return AnalysisJobResponse(
            job_id=self.job_id,
            exercise=self.exercise,
            status=self.status,
            created_at=self.created_at,
            updated_at=self.updated_at,
            source_video_path=str(self.source_video_path),
            artifact_urls=_artifact_urls(self.result or {}),
            result=self.result,
            error=self.error,
        )


class AnalysisJobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, AnalysisJob] = {}
        self._lock = Lock()

    def create(
        self,
        *,
        exercise: str,
        source_video_path: Path,
        options: dict[str, Any],
    ) -> AnalysisJob:
        job = AnalysisJob(
            job_id=uuid.uuid4().hex,
            exercise=exercise,
            source_video_path=source_video_path,
            options=options,
        )
        with self._lock:
            self._jobs[job.job_id] = job
        return job

    def get(self, job_id: str) -> AnalysisJob | None:
        with self._lock:
            return self._jobs.get(job_id)

    def refresh_taekwondo_moments(
        self,
        *,
        job_id: str,
        target_pct: int,
    ) -> TaekwondoMomentsResponse:
        job = self.get(job_id)
        if job is None:
            raise KeyError(job_id)
        if job.exercise != "taekwondo":
            raise ValueError("Moment refresh is only available for taekwondo jobs.")
        if job.status != "succeeded" or not job.result:
            raise ValueError("Taekwondo analysis result is not ready.")

        snapshot_relpath = str(job.result.get("snapshot_relpath") or "")
        if not snapshot_relpath:
            raise ValueError("Taekwondo analysis snapshot is missing.")

        from app.exercises.taekwondo.analysis_service import render_taekwondo_moments

        settings = get_settings()
        payload = render_taekwondo_moments(
            snapshot_path=snapshot_relpath,
            upload_root=settings.upload_dir,
            target_pct=target_pct,
            language=str((job.result or {}).get("language") or job.options.get("language") or "vi"),
        )

        with self._lock:
            current_job = self._jobs[job_id]
            current_result = dict(current_job.result or {})
            current_result["target_pct"] = int(payload["target_pct"])
            current_result["moment_results"] = list(payload["moment_results"])
            current_result["artifact_relpaths"] = _merge_relpaths(
                list(current_result.get("artifact_relpaths", []) or []),
                list(payload.get("artifact_relpaths", []) or []),
            )
            current_job.result = current_result
            current_job.updated_at = _now()

        return TaekwondoMomentsResponse(
            job_id=job_id,
            target_pct=int(payload["target_pct"]),
            moment_results=list(payload["moment_results"]),
            artifact_urls=_artifact_urls(current_result),
        )

    def run(self, job_id: str) -> None:
        job = self.get(job_id)
        if job is None or job.status in TERMINAL_STATUSES:
            return

        self._update(job_id, status="running", error="")
        settings = get_settings()
        try:
            if job.exercise == "pushup":
                from app.exercises.push_up.analysis_service import analyze_pushup

                result = analyze_pushup(
                    job.source_video_path,
                    settings.upload_dir,
                    save_artifacts=bool(job.options.get("save_artifacts", True)),
                    enable_vlm_feedback=bool(job.options.get("enable_vlm_feedback", False)),
                    template_id=job.options.get("template_id"),
                    language=str(job.options.get("language") or "vi"),
                )
            elif job.exercise == "taekwondo":
                from app.exercises.taekwondo.analysis_service import analyze_taekwondo

                result = analyze_taekwondo(
                    job.source_video_path,
                    settings.upload_dir,
                    language=str(job.options.get("language") or "vi"),
                )
            else:
                raise ValueError(f"Unsupported exercise: {job.exercise}")

            if result.get("error"):
                self._update(job_id, status="failed", error=str(result["error"]), result=result)
            else:
                self._update(job_id, status="succeeded", result=result)
        except Exception as exc:
            self._update(
                job_id,
                status="failed",
                error=f"{type(exc).__name__}: {exc}",
                result={"traceback": traceback.format_exc(limit=5)},
            )

    def _update(
        self,
        job_id: str,
        *,
        status: str,
        result: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            job.status = status
            job.updated_at = _now()
            if result is not None:
                job.result = result
            if error is not None:
                job.error = error


def _artifact_urls(result: dict[str, Any]) -> list[str]:
    settings = get_settings()
    relpaths: list[str] = []

    for path in result.get("artifact_relpaths", []) or []:
        relpaths.append(str(path))

    for rep in result.get("rep_results", []) or []:
        for key in ("student_frame_path", "expert_frame_path"):
            path = rep.get(key)
            if path:
                relpaths.append(str(path))

    urls = []
    seen = set()
    for relpath in relpaths:
        normalized = relpath.replace("\\", "/").lstrip("/")
        if normalized in seen:
            continue
        seen.add(normalized)
        urls.append(f"{settings.upload_url_prefix.rstrip('/')}/{normalized}")
    return urls


def _merge_relpaths(existing: list[str], new_paths: list[str]) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()
    for path in [*existing, *new_paths]:
        if path and path not in seen:
            ordered.append(path)
            seen.add(path)
    return ordered

job_store = AnalysisJobStore()
