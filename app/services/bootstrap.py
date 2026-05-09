from __future__ import annotations

from app.core.config import Settings
from app.exercises.push_up.auth_store import init_auth_db
from app.exercises.push_up.exercise_registry import init_exercise_db
from app.exercises.push_up.template_registry import init_template_db


def initialize_runtime(settings: Settings) -> None:
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    init_auth_db()
    init_exercise_db()
    init_template_db()
