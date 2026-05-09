from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil
import sqlite3

from app.exercises.push_up.auth_store import DB_PATH


BASE_DIR = Path(__file__).resolve().parents[3]
ADMIN_TEMPLATE_DIR = BASE_DIR / "data" / "templates" / "admin"
ADMIN_ASSET_DIR = BASE_DIR / "assets" / "templates" / "admin"
DEFAULT_TEMPLATE_ID = "pushup-default"
ALLOWED_VIDEO_SUFFIXES = {".mp4", ".mov"}

DEFAULT_TEMPLATE = {
    "id": DEFAULT_TEMPLATE_ID,
    "exercise": "pushup",
    "title": "Hít đất chuẩn",
    "description": "Video mẫu mặc định dùng để so sánh kỹ thuật hít đất.",
    "video_path": "data/templates/push_up_template.mp4",
    "public_url": "/push_up_template.mp4",
    "is_active": True,
    "created_at": "",
    "created_by": "system",
    "original_filename": "push_up_template.mp4",
}


def init_template_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sample_videos (
                id TEXT PRIMARY KEY,
                exercise TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                video_path TEXT NOT NULL,
                public_url TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT NOT NULL DEFAULT 'system',
                original_filename TEXT NOT NULL DEFAULT ''
            )
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO sample_videos (
                id, exercise, title, description, video_path, public_url,
                is_active, created_by, original_filename
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEFAULT_TEMPLATE["id"],
                DEFAULT_TEMPLATE["exercise"],
                DEFAULT_TEMPLATE["title"],
                DEFAULT_TEMPLATE["description"],
                DEFAULT_TEMPLATE["video_path"],
                DEFAULT_TEMPLATE["public_url"],
                1,
                DEFAULT_TEMPLATE["created_by"],
                DEFAULT_TEMPLATE["original_filename"],
            ),
        )
        conn.commit()


def list_templates(
    *,
    exercise: str | None = None,
    active_only: bool = True,
) -> list[dict]:
    init_template_db()
    clauses = []
    params: list[object] = []
    if exercise:
        clauses.append("exercise = ?")
        params.append(exercise)
    if active_only:
        clauses.append("is_active = 1")
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT id, exercise, title, description, video_path, public_url,
               is_active, created_at, created_by, original_filename
        FROM sample_videos
        {where}
        ORDER BY id = ? DESC, created_at DESC
    """
    params.append(DEFAULT_TEMPLATE_ID)
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_template(row) for row in rows] or [dict(DEFAULT_TEMPLATE)]


def get_template(template_id: str | None = None) -> dict:
    init_template_db()
    target_id = safe_template_id(template_id or DEFAULT_TEMPLATE_ID)
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT id, exercise, title, description, video_path, public_url,
                   is_active, created_at, created_by, original_filename
            FROM sample_videos
            WHERE id = ?
            """,
            (target_id,),
        ).fetchone()
    return _row_to_template(row) if row else dict(DEFAULT_TEMPLATE)


def create_template(
    *,
    title: str,
    description: str,
    source_path: Path,
    original_filename: str,
    exercise: str = "pushup",
    created_by: str = "admin",
) -> dict:
    init_template_db()
    suffix = Path(original_filename or source_path.name).suffix.lower()
    if suffix not in ALLOWED_VIDEO_SUFFIXES:
        raise ValueError("Chỉ hỗ trợ video MP4 hoặc MOV.")

    template_id = _unique_template_id(title or Path(original_filename).stem or "template")
    data_path = ADMIN_TEMPLATE_DIR / f"{template_id}{suffix}"
    asset_path = ADMIN_ASSET_DIR / f"{template_id}{suffix}"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    asset_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        shutil.copyfile(source_path, data_path)
        shutil.copyfile(source_path, asset_path)
    except OSError:
        data_path.unlink(missing_ok=True)
        asset_path.unlink(missing_ok=True)
        raise

    template = {
        "id": template_id,
        "exercise": exercise,
        "title": title.strip() or template_id,
        "description": description.strip(),
        "video_path": _project_relative_path(data_path),
        "public_url": f"/templates/admin/{asset_path.name}",
        "is_active": True,
        "created_at": datetime.utcnow().isoformat(timespec="seconds"),
        "created_by": created_by.strip() or "admin",
        "original_filename": original_filename,
    }

    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO sample_videos (
                id, exercise, title, description, video_path, public_url,
                is_active, created_at, created_by, original_filename
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                template["id"],
                template["exercise"],
                template["title"],
                template["description"],
                template["video_path"],
                template["public_url"],
                1,
                template["created_at"],
                template["created_by"],
                template["original_filename"],
            ),
        )
        conn.commit()
    return template


def resolve_template_video_path(template: dict | str | None = None) -> Path:
    if not isinstance(template, dict):
        template = get_template(template)

    video_path = Path(str(template.get("video_path") or ""))
    if not video_path.is_absolute():
        video_path = BASE_DIR / video_path
    return video_path


def template_public_url(template: dict | str | None = None) -> str:
    if not isinstance(template, dict):
        template = get_template(template)
    return str(template.get("public_url") or DEFAULT_TEMPLATE["public_url"])


def safe_template_id(value: str | None) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(value or "").strip().lower()).strip("-")
    return cleaned or DEFAULT_TEMPLATE_ID


def _unique_template_id(value: str) -> str:
    base_id = safe_template_id(value)
    existing_ids = {template["id"] for template in list_templates(active_only=False)}
    if base_id not in existing_ids:
        return base_id

    index = 2
    while f"{base_id}-{index}" in existing_ids:
        index += 1
    return f"{base_id}-{index}"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_template(row: sqlite3.Row | None) -> dict:
    if row is None:
        return dict(DEFAULT_TEMPLATE)
    return {
        "id": row["id"],
        "exercise": row["exercise"],
        "title": row["title"],
        "description": row["description"],
        "video_path": row["video_path"],
        "public_url": row["public_url"],
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
        "created_by": row["created_by"],
        "original_filename": row["original_filename"],
    }


def _project_relative_path(path: Path) -> str:
    try:
        return path.relative_to(BASE_DIR).as_posix()
    except ValueError:
        return path.as_posix()
