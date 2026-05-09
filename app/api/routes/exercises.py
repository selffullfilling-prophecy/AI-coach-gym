from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, status

from app.schemas.exercises import ExerciseCreateRequest, ExerciseResponse
from app.exercises.push_up.exercise_registry import create_exercise, list_exercises


router = APIRouter()


@router.get("", response_model=list[ExerciseResponse])
def get_exercises() -> list[ExerciseResponse]:
    return [ExerciseResponse(**item) for item in list_exercises()]


@router.post("", response_model=ExerciseResponse, status_code=status.HTTP_201_CREATED)
def add_exercise(
    payload: ExerciseCreateRequest,
    x_ai_coach_role: str = Header(""),
) -> ExerciseResponse:
    if x_ai_coach_role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can quyen admin.")
    try:
        exercise = create_exercise(
            title=payload.title,
            slug=payload.slug,
            description=payload.description,
            created_by=payload.created_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ExerciseResponse(**exercise)
