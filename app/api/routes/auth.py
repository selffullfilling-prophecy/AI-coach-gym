from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.core.config import get_settings
from app.core.security import create_access_token
from app.schemas.auth import (
    AuthRequest,
    AuthSessionResponse,
    GoogleAccessTokenRequest,
    GoogleAuthRequest,
    UserCreateRequest,
    UserResponse,
)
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


@router.post("/google/access-token", response_model=AuthSessionResponse)
def google_access_token_login(payload: GoogleAccessTokenRequest) -> AuthSessionResponse:
    settings = get_settings()
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GOOGLE_CLIENT_ID chua duoc cau hinh tren backend.",
        )

    token_info = _fetch_google_json(
        "https://oauth2.googleapis.com/tokeninfo?"
        + urlencode({"access_token": payload.access_token})
    )
    audience = str(token_info.get("aud") or token_info.get("azp") or "")
    if audience != settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google access token khong dung OAuth client.",
        )

    user_info = _fetch_google_json(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        access_token=payload.access_token,
    )
    email_verified = user_info.get("email_verified", False)
    if str(email_verified).lower() not in {"true", "1"}:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google email chua duoc xac thuc.",
        )

    try:
        user = get_or_create_google_user(
            google_sub=str(user_info.get("sub", "")),
            email=str(user_info.get("email", "")),
            display_name=str(user_info.get("name", "")),
            avatar_url=str(user_info.get("picture", "")),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return _session_response(user)


def _session_response(user: dict) -> AuthSessionResponse:
    return AuthSessionResponse(
        user=UserResponse(**user),
        access_token=create_access_token(user),
    )


def _fetch_google_json(url: str, access_token: str = "") -> dict:
    headers = {"Accept": "application/json"}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        request = Request(url, headers=headers)
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google token khong hop le hoac da het han.",
        ) from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend khong kiem tra duoc Google token luc nay.",
        ) from exc
