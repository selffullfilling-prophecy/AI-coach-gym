from __future__ import annotations

from pathlib import Path
import re
import time
import uuid

import reflex as rx

from push_up.analysis_service import (
    analyze_pushup,
    prepare_template_cache,
    template_cache_exists,
)


UPLOAD_ID = "student-upload"


def _safe_name(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", filename).strip("-")
    return cleaned or "student-video.mp4"


class AnalysisState(rx.State):
    template_ready: bool = False
    template_loading: bool = False
    template_status: str = "Đang chuẩn bị"

    student_video_name: str = ""
    student_video_temp_path: str = ""
    student_video_preview_relpath: str = ""
    analysis_artifact_relpaths: list[str] = []

    is_uploading: bool = False
    is_processing: bool = False
    progress_label: str = ""
    progress_value: int = 0
    analysis_error: str = ""

    overall_score_pct: float = 0.0
    student_reps: int = 0
    expert_reps: int = 0
    good_reps: int = 0
    serious_reps: int = 0
    summary: str = ""
    coach_feedback: str = ""

    main_errors: list[dict] = []
    rep_results: list[dict] = []

    @rx.var
    def has_student_video(self) -> bool:
        return bool(self.student_video_name)

    @rx.var
    def has_results(self) -> bool:
        return bool(self.rep_results)

    @rx.var
    def analysis_disabled(self) -> bool:
        return self.is_processing or self.is_uploading or not self.student_video_temp_path

    def load_pushup_page(self):
        _cleanup_stale_temp_files()
        if template_cache_exists():
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"
            return None

        if not self.template_loading:
            self.template_loading = True
            self.template_status = "Đang chuẩn bị"
            return AnalysisState.prepare_template_background
        return None

    @rx.event(background=True)
    async def prepare_template_background(self):
        await rx.run_in_thread(prepare_template_cache)
        async with self:
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"

    async def upload_student_video(self, files: list[rx.UploadFile]):
        if not files:
            return rx.toast("Chưa có video nào được chọn.", level="warning")

        self.is_uploading = True
        self.analysis_error = ""

        video = files[0]
        safe_name = _safe_name(video.filename or "student-video.mp4")
        self._delete_student_temp_file()

        upload_root = Path(rx.get_upload_dir())
        preview_dir = upload_root / "students"
        preview_dir.mkdir(parents=True, exist_ok=True)
        relpath = Path("students") / f"{uuid.uuid4().hex[:10]}-{safe_name}"
        temp_path = upload_root / relpath
        temp_path.write_bytes(await video.read())

        self.student_video_name = video.filename or safe_name
        self.student_video_temp_path = str(temp_path)
        self.student_video_preview_relpath = relpath.as_posix()
        self.analysis_artifact_relpaths = []
        self.overall_score_pct = 0.0
        self.student_reps = 0
        self.expert_reps = 0
        self.good_reps = 0
        self.serious_reps = 0
        self.summary = ""
        self.coach_feedback = ""
        self.main_errors = []
        self.rep_results = []
        self.is_uploading = False

        return [rx.clear_selected_files(UPLOAD_ID), rx.toast("Đã chọn video.", level="success")]

    def clear_student_video(self):
        self._delete_student_temp_file()
        self._delete_analysis_artifacts()
        self.student_video_name = ""
        self.student_video_temp_path = ""
        self.student_video_preview_relpath = ""
        self.analysis_artifact_relpaths = []
        self.analysis_error = ""
        self.overall_score_pct = 0.0
        self.student_reps = 0
        self.expert_reps = 0
        self.good_reps = 0
        self.serious_reps = 0
        self.summary = ""
        self.coach_feedback = ""
        self.main_errors = []
        self.rep_results = []

    def start_analysis(self):
        if not self.student_video_temp_path:
            return rx.toast("Vui lòng chọn video trước khi phân tích.", level="warning")

        self.analysis_error = ""
        self.is_processing = True
        self.progress_value = 15
        self.progress_label = "Đang kiểm tra video..."
        return AnalysisState.run_analysis

    @rx.event(background=True)
    async def run_analysis(self):
        async with self:
            student_temp_path = self.student_video_temp_path
            self.progress_value = 35
            self.progress_label = "Đang nhận diện tư thế..."

        async with self:
            self.progress_value = 65
            self.progress_label = "Đang so sánh từng rep..."

        upload_root = Path(rx.get_upload_dir())
        result = await rx.run_in_thread(
            lambda: analyze_pushup(student_temp_path, upload_root, save_artifacts=True)
        )

        if result.get("error"):
            async with self:
                self.analysis_error = result["error"]
                self.is_processing = False
                self.progress_label = ""
                self.progress_value = 0
                self.main_errors = []
                self.rep_results = []
                self.coach_feedback = ""
            return rx.toast(result["error"], level="error")

        rep_results = []
        artifact_paths = []
        for rep in result["rep_results"]:
            rep_results.append(dict(rep))
            for key in ("student_frame_path", "expert_frame_path"):
                path = rep.get(key, "")
                if path:
                    artifact_paths.append(path)

        async with self:
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"
            self.overall_score_pct = result["overall_score_pct"]
            self.student_reps = result["student_reps"]
            self.expert_reps = result["expert_reps"]
            self.good_reps = result["good_reps"]
            self.serious_reps = result["serious_reps"]
            self.summary = result["summary"]
            self.coach_feedback = result.get("coach_feedback", "")
            self.main_errors = result["main_errors"]
            self.rep_results = rep_results
            self.analysis_artifact_relpaths = artifact_paths
            self.progress_value = 100
            self.progress_label = "Đã hoàn tất phân tích."
            self.is_processing = False

        return rx.toast("Đã phân tích xong.", level="success")

    def _delete_student_temp_file(self):
        _delete_path(self.student_video_temp_path)

    def _delete_analysis_artifacts(self):
        upload_root = Path(rx.get_upload_dir())
        parents = set()
        for relpath in self.analysis_artifact_relpaths:
            path = upload_root / relpath
            parents.add(path.parent)
            _delete_path(str(path))
        for parent in parents:
            _delete_empty_dir(parent)


def _delete_path(path: str) -> None:
    if not path:
        return
    try:
        Path(path).unlink(missing_ok=True)
    except OSError:
        pass


def _cleanup_stale_temp_files(max_age_seconds: int = 6 * 60 * 60) -> None:
    try:
        upload_root = Path(rx.get_upload_dir())
    except OSError:
        return

    try:
        upload_root.mkdir(parents=True, exist_ok=True)
    except OSError:
        return

    _cleanup_stale_files(upload_root / "students", max_age_seconds)
    _cleanup_stale_files(upload_root / "analysis", max_age_seconds)


def _cleanup_stale_files(directory: Path, max_age_seconds: int) -> None:
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError:
        return

    cutoff = time.time() - max_age_seconds
    try:
        paths = list(directory.rglob("*"))
    except OSError:
        return

    for path in paths:
        try:
            if not path.is_file() or path.stat().st_mtime >= cutoff:
                continue
            parent = path.parent
            _delete_path(str(path))
            _delete_empty_dir(parent)
        except OSError:
            continue


def _delete_empty_dir(path: Path) -> None:
    try:
        path.rmdir()
    except OSError:
        pass
