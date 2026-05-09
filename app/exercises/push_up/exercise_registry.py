from __future__ import annotations

from datetime import datetime
import re
import sqlite3
from threading import Lock

from app.exercises.push_up.auth_store import DB_PATH


DEFAULT_EXERCISES = [
    {
        "slug": "pushup",
        "title": "Hít đất",
        "description": "Phân tích kỹ thuật hít đất bằng video mẫu và rule engine hiện có.",
        "route": "/exercises/pushup",
        "is_available": True,
        "created_at": "",
        "created_by": "system",
    },
    {
        "slug": "taekwondo",
        "title": "Taekwondo",
        "description": "Phân tích chuỗi động tác Taekwondo/poomsae so với video mẫu cố định và các khoảnh khắc lệch nhiều.",
        "route": "/exercises/taekwondo",
        "is_available": True,
        "created_at": "",
        "created_by": "system",
    },
]

DEFAULT_EXERCISE_SLUG = "pushup"
BUILT_IN_EXERCISES = {item["slug"]: item for item in DEFAULT_EXERCISES}
BUILT_IN_ORDER = {item["slug"]: index for index, item in enumerate(DEFAULT_EXERCISES)}

_exercise_db_lock = Lock()
_exercise_db_initialized = False


def init_exercise_db() -> None:
    global _exercise_db_initialized

    if _exercise_db_initialized:
        return

    with _exercise_db_lock:
        if _exercise_db_initialized:
            return
        _create_exercise_schema()
        _exercise_db_initialized = True


def _create_exercise_schema() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS exercises (
                slug TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                route TEXT NOT NULL DEFAULT '',
                is_available INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT NOT NULL DEFAULT 'system'
            )
            """
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO exercises (
                slug, title, description, route, is_available, created_by
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    exercise["slug"],
                    exercise["title"],
                    exercise["description"],
                    exercise["route"],
                    1 if exercise["is_available"] else 0,
                    exercise["created_by"],
                )
                for exercise in DEFAULT_EXERCISES
            ],
        )
        conn.commit()


def list_exercises() -> list[dict]:
    init_exercise_db()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT slug, title, description, route, is_available, created_at, created_by
            FROM exercises
            ORDER BY is_available DESC, created_at DESC
            """
        ).fetchall()

    exercises = [_row_to_exercise(row) for row in rows]
    return sorted(
        exercises,
        key=lambda exercise: (
            0 if exercise["slug"] in BUILT_IN_ORDER else 1,
            BUILT_IN_ORDER.get(exercise["slug"], 999),
            0 if exercise["is_available"] else 1,
            exercise["slug"],
        ),
    )


def create_exercise(
    *,
    title: str,
    slug: str = "",
    description: str = "",
    created_by: str = "admin",
) -> dict:
    init_exercise_db()
    clean_title = title.strip()
    clean_slug = safe_exercise_slug(slug or clean_title)
    clean_description = description.strip()

    if len(clean_title) < 2:
        raise ValueError("Tên bài tập cần ít nhất 2 ký tự.")
    if clean_slug in BUILT_IN_EXERCISES:
        raise ValueError(f"Bài tập {BUILT_IN_EXERCISES[clean_slug]['title']} đã tồn tại.")

    exercise = {
        "slug": clean_slug,
        "title": clean_title,
        "description": clean_description or "Chưa có mô tả.",
        "route": "",
        "is_available": False,
        "created_at": datetime.utcnow().isoformat(timespec="seconds"),
        "created_by": created_by.strip() or "admin",
    }

    try:
        with _connect() as conn:
            conn.execute(
                """
                INSERT INTO exercises (
                    slug, title, description, route, is_available, created_at, created_by
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exercise["slug"],
                    exercise["title"],
                    exercise["description"],
                    exercise["route"],
                    0,
                    exercise["created_at"],
                    exercise["created_by"],
                ),
            )
            conn.commit()
    except sqlite3.IntegrityError as exc:
        raise ValueError("Mã bài tập đã tồn tại.") from exc

    return exercise


def safe_exercise_slug(value: str | None) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(value or "").strip().lower()).strip("-")
    return cleaned or "exercise"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_exercise(row: sqlite3.Row) -> dict:
    return {
        "slug": row["slug"],
        "title": row["title"],
        "description": row["description"],
        "route": row["route"],
        "is_available": bool(row["is_available"]),
        "created_at": row["created_at"],
        "created_by": row["created_by"],
    }
