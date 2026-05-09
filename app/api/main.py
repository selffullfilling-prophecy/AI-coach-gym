from __future__ import annotations

import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import analyses, auth, exercises, health, templates
from app.core.config import get_settings
from app.services.bootstrap import initialize_runtime


def create_app() -> FastAPI:
    settings = get_settings()
    initialize_runtime(settings)

    api = FastAPI(
        title=settings.app_name,
        version=settings.api_version,
        description="FastAPI backend for AI Coach Gym video analysis.",
    )
    api.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    api.mount(
        settings.upload_url_prefix,
        StaticFiles(directory=str(settings.upload_dir)),
        name="uploads",
    )
    api.include_router(health.router)
    api.include_router(auth.router, prefix="/auth", tags=["auth"])
    api.include_router(exercises.router, prefix="/exercises", tags=["exercises"])
    api.include_router(templates.router, prefix="/templates", tags=["templates"])
    api.include_router(analyses.router, prefix="/analyses", tags=["analyses"])
    return api


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.api.main:app", host="127.0.0.1", port=8000)
