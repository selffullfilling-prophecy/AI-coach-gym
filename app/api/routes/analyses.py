from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.analysis import (
    AnalysisJobResponse,
    AnalysisStartResponse,
    TaekwondoMomentsRequest,
    TaekwondoMomentsResponse,
)
from app.services.analysis_jobs import job_store
from app.services.files import save_upload_file


router = APIRouter()


@router.post("", response_model=AnalysisStartResponse, status_code=status.HTTP_202_ACCEPTED)
async def start_analysis(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    exercise: str = Form("pushup"),
    template_id: str | None = Form(None),
    save_artifacts: bool = Form(True),
    enable_vlm_feedback: bool = Form(False),
    language: str = Form("vi"),
) -> AnalysisStartResponse:
    settings = get_settings()
    exercise_slug = exercise.strip().lower()
    if exercise_slug not in {"pushup", "taekwondo"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Bai tap '{exercise}' chua co analyzer.",
        )

    video_path = await save_upload_file(
        file=file,
        directory=settings.upload_dir / "students" / exercise_slug,
        fallback_name="student-video.mp4",
    )
    job = job_store.create(
        exercise=exercise_slug,
        source_video_path=video_path,
        options={
            "template_id": template_id,
            "save_artifacts": save_artifacts,
            "enable_vlm_feedback": enable_vlm_feedback,
            "language": language,
        },
    )
    background_tasks.add_task(job_store.run, job.job_id)
    return AnalysisStartResponse(
        job_id=job.job_id,
        status=job.status,
        status_url=f"/analyses/{job.job_id}",
    )


@router.get("/{job_id}", response_model=AnalysisJobResponse)
def get_analysis(job_id: str) -> AnalysisJobResponse:
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Khong tim thay job.")
    return job.to_response()


@router.post("/{job_id}/moments", response_model=TaekwondoMomentsResponse)
def refresh_taekwondo_moments(
    job_id: str,
    payload: TaekwondoMomentsRequest,
) -> TaekwondoMomentsResponse:
    try:
        return job_store.refresh_taekwondo_moments(
            job_id=job_id,
            target_pct=payload.target_pct,
        )
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Khong tim thay job.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
