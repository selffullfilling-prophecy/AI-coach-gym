from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parents[2]


def _csv_env(name: str, default: str) -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str
    api_version: str
    base_dir: Path
    upload_dir: Path
    upload_url_prefix: str
    cors_origins: list[str]
    auth_secret_key: str
    google_client_id: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    upload_dir = Path(
        os.getenv(
            "AI_COACH_UPLOAD_DIR",
            str(Path(tempfile.gettempdir()) / "a20_app_fastapi_uploads"),
        )
    )
    if not upload_dir.is_absolute():
        upload_dir = BASE_DIR / upload_dir

    return Settings(
        app_name=os.getenv("AI_COACH_APP_NAME", "AI Coach Gym API"),
        api_version=os.getenv("AI_COACH_API_VERSION", "0.1.0"),
        base_dir=BASE_DIR,
        upload_dir=upload_dir,
        upload_url_prefix=os.getenv("AI_COACH_UPLOAD_URL_PREFIX", "/uploads"),
        cors_origins=_csv_env(
            "AI_COACH_CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000",
        ),
        auth_secret_key=os.getenv("AI_COACH_AUTH_SECRET_KEY", "dev-only-change-me"),
        google_client_id=os.getenv("GOOGLE_CLIENT_ID", "").strip(),
    )
