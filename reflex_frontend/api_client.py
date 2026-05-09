from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv


load_dotenv()

DEFAULT_API_BASE_URL = "http://127.0.0.1:8000"
UPLOAD_PREFIX = "/uploads"
REQUEST_TIMEOUT = 60.0


class ApiClientError(RuntimeError):
    pass


def api_base_url() -> str:
    return os.getenv("AI_COACH_API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/")


def start_analysis_job(
    *,
    video_path: str | Path,
    exercise: str,
    template_id: str | None = None,
    save_artifacts: bool = True,
    enable_vlm_feedback: bool = False,
) -> dict[str, Any]:
    video_path = Path(video_path)
    if not video_path.exists():
        raise ApiClientError(f"Không tìm thấy video upload: {video_path}")

    data = {
        "exercise": exercise,
        "save_artifacts": str(save_artifacts).lower(),
        "enable_vlm_feedback": str(enable_vlm_feedback).lower(),
    }
    if template_id:
        data["template_id"] = template_id

    try:
        with video_path.open("rb") as file:
            response = httpx.post(
                f"{api_base_url()}/analyses",
                data=data,
                files={"file": (video_path.name, file, _media_type_for(video_path))},
                timeout=REQUEST_TIMEOUT,
            )
    except httpx.HTTPError as exc:
        raise ApiClientError(f"Không kết nối được FastAPI backend: {exc}") from exc
    return _json_or_error(response)


def get_analysis_job(job_id: str) -> dict[str, Any]:
    try:
        response = httpx.get(f"{api_base_url()}/analyses/{job_id}", timeout=REQUEST_TIMEOUT)
    except httpx.HTTPError as exc:
        raise ApiClientError(f"Không kết nối được FastAPI backend: {exc}") from exc
    return _json_or_error(response)


def refresh_taekwondo_moments_job(*, job_id: str, target_pct: int) -> dict[str, Any]:
    try:
        response = httpx.post(
            f"{api_base_url()}/analyses/{job_id}/moments",
            json={"target_pct": int(target_pct)},
            timeout=REQUEST_TIMEOUT,
        )
    except httpx.HTTPError as exc:
        raise ApiClientError(f"Không kết nối được FastAPI backend: {exc}") from exc
    return _json_or_error(response)


def normalize_result_artifact_urls(result: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(result)

    if "rep_results" in normalized:
        reps = []
        for rep in normalized.get("rep_results", []) or []:
            item = dict(rep)
            for key in ("student_frame_path", "expert_frame_path"):
                if item.get(key):
                    item[key] = artifact_url(str(item[key]))
            reps.append(item)
        normalized["rep_results"] = reps

    if "moment_results" in normalized:
        normalized["moment_results"] = normalize_moment_artifact_urls(
            list(normalized.get("moment_results", []) or [])
        )

    return normalized


def normalize_moment_artifact_urls(moment_results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    moments = []
    for moment in moment_results:
        item = dict(moment)
        for key in ("sample_frame_path", "practice_frame_path"):
            if item.get(key):
                item[key] = artifact_url(str(item[key]))
        moments.append(item)
    return moments


def artifact_url(path: str) -> str:
    if path.startswith(("http://", "https://", "/")):
        return path
    normalized = path.replace("\\", "/").lstrip("/")
    return f"{api_base_url()}{UPLOAD_PREFIX}/{normalized}"


def _json_or_error(response: httpx.Response) -> dict[str, Any]:
    try:
        payload = response.json()
    except ValueError as exc:
        raise ApiClientError(f"FastAPI trả về dữ liệu không hợp lệ: HTTP {response.status_code}") from exc

    if response.is_error:
        detail = payload.get("detail") if isinstance(payload, dict) else None
        raise ApiClientError(str(detail or f"FastAPI error HTTP {response.status_code}"))
    if not isinstance(payload, dict):
        raise ApiClientError("FastAPI trả về response không đúng dạng object.")
    return payload


def _media_type_for(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".mov":
        return "video/quicktime"
    if suffix == ".webm":
        return "video/webm"
    return "video/mp4"
