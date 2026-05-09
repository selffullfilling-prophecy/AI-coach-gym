from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.templates import TemplateCreateResponse, TemplateResponse
from app.services.files import save_upload_file
from app.exercises.push_up.template_registry import create_template, list_templates


router = APIRouter()


@router.get("", response_model=list[TemplateResponse])
def get_templates(exercise: str | None = None, active_only: bool = True) -> list[TemplateResponse]:
    return [
        TemplateResponse(**item)
        for item in list_templates(exercise=exercise, active_only=active_only)
    ]


@router.post("", response_model=TemplateCreateResponse, status_code=status.HTTP_201_CREATED)
async def upload_template(
    file: UploadFile = File(...),
    title: str = Form(""),
    description: str = Form(""),
    exercise: str = Form("pushup"),
    created_by: str = Form("admin"),
    x_ai_coach_role: str = Header(""),
) -> TemplateCreateResponse:
    if x_ai_coach_role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can quyen admin.")

    settings = get_settings()
    suffix = Path(file.filename or "sample.mp4").suffix.lower()
    if suffix not in {".mp4", ".mov"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chi ho tro video MP4 hoac MOV.",
        )

    temp_path = await save_upload_file(
        file=file,
        directory=settings.upload_dir / "admin-samples",
        fallback_name="sample-video.mp4",
    )
    try:
        template = create_template(
            title=title or Path(file.filename or temp_path.name).stem,
            description=description,
            source_path=temp_path,
            original_filename=file.filename or temp_path.name,
            exercise=exercise,
            created_by=created_by,
        )
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    finally:
        temp_path.unlink(missing_ok=True)

    return TemplateCreateResponse(**template)
