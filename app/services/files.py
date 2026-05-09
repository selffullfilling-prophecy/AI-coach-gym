from __future__ import annotations

from pathlib import Path
import re
import uuid

from fastapi import UploadFile


def safe_filename(filename: str | None, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", filename or "").strip("-")
    return cleaned or fallback


async def save_upload_file(
    *,
    file: UploadFile,
    directory: Path,
    fallback_name: str,
) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    name = safe_filename(file.filename, fallback_name)
    destination = directory / f"{uuid.uuid4().hex[:12]}-{name}"
    content = await file.read()
    destination.write_bytes(content)
    return destination

