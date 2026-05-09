from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.config import get_settings
from app.core.security import create_access_token
from app.schemas.auth import AuthRequest, AuthSessionResponse, GoogleAuthRequest, UserCreateRequest, UserResponse
from app.exercises.push_up.auth_store import authenticate, create_user, get_or_create_google_user


router = APIRouter()


@router.post("/login", response_model=AuthSessionResponse)
def login(payload: AuthRequest) -> AuthSessionResponse:
    user = authenticate(payload.username, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ten dang nhap hoac mat khau khong dung.",
        )
    return _session_response(user)


@router.post("/register", response_model=AuthSessionResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreateRequest) -> AuthSessionResponse:
    try:
        user = create_user(payload.username, payload.password, role="user", email=payload.email)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _session_response(user)


@router.post("/google", response_model=AuthSessionResponse)
def google_login(payload: GoogleAuthRequest) -> AuthSessionResponse:
    settings = get_settings()
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GOOGLE_CLIENT_ID chua duoc cau hinh tren backend.",
        )

    try:
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend chua cai dependency google-auth.",
        ) from exc

    try:
        claims = id_token.verify_oauth2_token(
            payload.credential,
            google_requests.Request(),
            settings.google_client_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google credential khong hop le.",
        ) from exc

    if not claims.get("email_verified", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google email chua duoc xac thuc.",
        )

    try:
        user = get_or_create_google_user(
            google_sub=str(claims.get("sub", "")),
            email=str(claims.get("email", "")),
            display_name=str(claims.get("name", "")),
            avatar_url=str(claims.get("picture", "")),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return _session_response(user)


def _session_response(user: dict) -> AuthSessionResponse:
    return AuthSessionResponse(
        user=UserResponse(**user),
        access_token=create_access_token(user),
    )
