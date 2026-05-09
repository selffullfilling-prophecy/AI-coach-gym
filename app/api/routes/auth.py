from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.schemas.auth import AuthRequest, UserCreateRequest, UserResponse
from app.exercises.push_up.auth_store import authenticate, create_user


router = APIRouter()


@router.post("/login", response_model=UserResponse)
def login(payload: AuthRequest) -> UserResponse:
    user = authenticate(payload.username, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ten dang nhap hoac mat khau khong dung.",
        )
    return UserResponse(**user)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreateRequest) -> UserResponse:
    try:
        user = create_user(payload.username, payload.password, role="user")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return UserResponse(**user)
