from __future__ import annotations

import asyncio
from pathlib import Path
import re
import time
import uuid

import reflex as rx

from push_up.auth_store import authenticate, create_user, init_auth_db
from push_up.exercise_registry import create_exercise, init_exercise_db, list_exercises
from push_up.analysis_service import (
    analyze_pushup,
    prepare_template_cache,
    template_cache_exists,
)
from push_up.template_registry import (
    DEFAULT_TEMPLATE_ID,
    create_template,
    list_templates,
    template_public_url,
)


UPLOAD_ID = "student-upload"
ADMIN_TEMPLATE_UPLOAD_ID = "admin-template-upload"


def _safe_name(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", filename).strip("-")
    return cleaned or "student-video.mp4"


def _fake_analysis_progress(elapsed_seconds: float) -> tuple[int, str]:
    """Return perceived progress capped at 92 until real analysis finishes."""
    schedule = [
        (0.0, 8, "Đang chuẩn bị phân tích..."),
        (1.5, 15, "Đang kiểm tra video..."),
        (3.0, 24, "Đang đọc khung hình từ video..."),
        (5.5, 36, "Đang nhận diện tư thế người tập..."),
        (8.5, 50, "Đang tách từng rep hít đất..."),
        (12.0, 64, "Đang so sánh chuyển động với video mẫu..."),
        (17.0, 78, "Đang phát hiện lỗi kỹ thuật..."),
        (24.0, 86, "Đang tổng hợp nhận xét..."),
        (34.0, 92, "Đang tạo kết quả hiển thị..."),
    ]

    if elapsed_seconds <= schedule[0][0]:
        return schedule[0][1], schedule[0][2]

    for index in range(1, len(schedule)):
        prev_time, prev_value, _ = schedule[index - 1]
        next_time, next_value, next_label = schedule[index]
        if elapsed_seconds <= next_time:
            ratio = (elapsed_seconds - prev_time) / max(next_time - prev_time, 0.001)
            value = int(prev_value + (next_value - prev_value) * ratio)
            return min(value, 92), next_label

    return 92, "Đang hoàn thiện kết quả phân tích..."


class AnalysisState(rx.State):
    current_username: str = ""
    current_role: str = "user"
    auth_username: str = ""
    auth_password: str = ""
    auth_error: str = ""

    exercise_options: list[dict] = []

    template_options: list[dict] = []
    selected_template_id: str = DEFAULT_TEMPLATE_ID
    selected_template_title: str = "Hít đất chuẩn"
    selected_template_public_url: str = "/push_up_template.mp4"

    admin_template_title: str = ""
    admin_template_description: str = ""
    admin_uploading_template: bool = False
    admin_template_error: str = ""
    admin_exercise_title: str = ""
    admin_exercise_slug: str = ""
    admin_exercise_description: str = ""
    admin_exercise_error: str = ""

    template_ready: bool = False
    template_loading: bool = False
    template_status: str = "Đang chuẩn bị"

    student_video_name: str = ""
    student_video_temp_path: str = ""
    student_video_preview_relpath: str = ""
    analysis_artifact_relpaths: list[str] = []
    analysis_owner_username: str = ""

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
    def is_authenticated(self) -> bool:
        return bool(self.current_username)

    @rx.var
    def is_admin(self) -> bool:
        return self.current_role == "admin"

    @rx.var
    def analysis_disabled(self) -> bool:
        return (
            self.is_processing
            or self.is_uploading
            or not self.current_username
            or not self.student_video_temp_path
        )

    def load_app_state(self):
        init_auth_db()
        init_exercise_db()
        self._refresh_exercises()
        self._refresh_templates()

    def load_pushup_page(self):
        init_auth_db()
        init_exercise_db()
        self._refresh_exercises()
        self._refresh_templates()
        _cleanup_stale_temp_files()
        if template_cache_exists(self.selected_template_id):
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
        async with self:
            selected_template_id = self.selected_template_id
        await rx.run_in_thread(lambda: prepare_template_cache(selected_template_id))
        async with self:
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"

    def set_auth_username(self, value: str):
        self.auth_username = value
        self.auth_error = ""

    def set_auth_password(self, value: str):
        self.auth_password = value
        self.auth_error = ""

    def login(self):
        user = authenticate(self.auth_username, self.auth_password)
        if not user:
            self.auth_error = "Tên đăng nhập hoặc mật khẩu không đúng."
            return rx.toast(self.auth_error, level="error")

        if self.current_username != user["username"]:
            self._clear_account_scoped_state()
        self.current_username = user["username"]
        self.current_role = user["role"]
        self.auth_password = ""
        self.auth_error = ""
        self._refresh_templates()
        return [rx.toast("Đã đăng nhập.", level="success"), rx.redirect("/")]

    def register_user(self):
        try:
            user = create_user(self.auth_username, self.auth_password, role="user")
        except ValueError as exc:
            self.auth_error = str(exc)
            return rx.toast(self.auth_error, level="error")

        if self.current_username != user["username"]:
            self._clear_account_scoped_state()
        self.current_username = user["username"]
        self.current_role = user["role"]
        self.auth_password = ""
        self.auth_error = ""
        self._refresh_templates()
        return [rx.toast("Đã tạo tài khoản user.", level="success"), rx.redirect("/")]

    def logout(self):
        self._clear_account_scoped_state()
        self.current_username = ""
        self.current_role = "user"
        self.auth_username = ""
        self.auth_password = ""
        self.auth_error = ""
        return rx.toast("Đã đăng xuất.", level="info")

    def set_admin_template_title(self, value: str):
        self.admin_template_title = value
        self.admin_template_error = ""

    def set_admin_template_description(self, value: str):
        self.admin_template_description = value
        self.admin_template_error = ""

    def set_admin_exercise_title(self, value: str):
        self.admin_exercise_title = value
        self.admin_exercise_error = ""

    def set_admin_exercise_slug(self, value: str):
        self.admin_exercise_slug = value
        self.admin_exercise_error = ""

    def set_admin_exercise_description(self, value: str):
        self.admin_exercise_description = value
        self.admin_exercise_error = ""

    def create_admin_exercise(self):
        if self.current_role != "admin":
            return rx.toast("Chỉ admin mới được thêm bài tập.", level="error")

        try:
            create_exercise(
                title=self.admin_exercise_title,
                slug=self.admin_exercise_slug,
                description=self.admin_exercise_description,
                created_by=self.current_username or "admin",
            )
        except ValueError as exc:
            self.admin_exercise_error = str(exc)
            return rx.toast(self.admin_exercise_error, level="error")

        self.admin_exercise_title = ""
        self.admin_exercise_slug = ""
        self.admin_exercise_description = ""
        self.admin_exercise_error = ""
        self._refresh_exercises()
        return rx.toast("Đã thêm bài tập. Core phân tích sẽ được nối sau.", level="success")

    async def upload_admin_template(self, files: list[rx.UploadFile]):
        if self.current_role != "admin":
            return rx.toast("Chỉ admin mới được thêm video mẫu.", level="error")
        if not files:
            return rx.toast("Chưa có video mẫu nào được chọn.", level="warning")

        self.admin_uploading_template = True
        self.admin_template_error = ""
        video = files[0]
        safe_name = _safe_name(video.filename or "sample-video.mp4")

        upload_root = Path(rx.get_upload_dir())
        temp_dir = upload_root / "admin-samples"
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_path = temp_dir / f"{uuid.uuid4().hex[:10]}-{safe_name}"
        temp_path.write_bytes(await video.read())

        try:
            title = self.admin_template_title.strip() or Path(safe_name).stem.replace("-", " ")
            template = create_template(
                title=title,
                description=self.admin_template_description,
                source_path=temp_path,
                original_filename=video.filename or safe_name,
                created_by=self.current_username or "admin",
            )
        except (OSError, ValueError) as exc:
            self.admin_template_error = str(exc)
            self.admin_uploading_template = False
            _delete_path(str(temp_path))
            return rx.toast(self.admin_template_error, level="error")

        _delete_path(str(temp_path))
        self.admin_template_title = ""
        self.admin_template_description = ""
        self.admin_uploading_template = False
        self._refresh_templates()
        self._apply_selected_template(template["id"])

        return [
            rx.clear_selected_files(ADMIN_TEMPLATE_UPLOAD_ID),
            rx.toast("Đã thêm video mẫu.", level="success"),
        ]

    def select_template(self, template_id: str):
        self._apply_selected_template(template_id)
        self._clear_results()
        if template_cache_exists(self.selected_template_id):
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"
            return rx.toast("Đã chọn video mẫu.", level="success")

        self.template_ready = False
        self.template_loading = True
        self.template_status = "Đang chuẩn bị"
        return [AnalysisState.prepare_template_background, rx.toast("Đã chọn video mẫu.", level="success")]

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
        self.analysis_owner_username = self.current_username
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
        self.analysis_owner_username = ""
        self.analysis_artifact_relpaths = []
        self.is_processing = False
        self.progress_label = ""
        self.progress_value = 0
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
        if not self.current_username:
            return rx.toast("Vui lòng đăng nhập trước khi phân tích.", level="warning")
        if not self.student_video_temp_path:
            return rx.toast("Vui lòng chọn video trước khi phân tích.", level="warning")

        self.analysis_error = ""
        self.is_processing = True
        self.progress_value = 8
        self.progress_label = "Đang chuẩn bị phân tích..."
        return AnalysisState.run_analysis

    @rx.event(background=True)
    async def run_analysis(self):
        async with self:
            student_temp_path = self.student_video_temp_path
            selected_template_id = self.selected_template_id
            analysis_owner_username = self.current_username
            self.progress_value = 8
            self.progress_label = "Đang chuẩn bị phân tích..."

        upload_root = Path(rx.get_upload_dir())
        analysis_task = asyncio.create_task(
            rx.run_in_thread(
                lambda: analyze_pushup(
                    student_temp_path,
                    upload_root,
                    save_artifacts=True,
                    enable_vlm_feedback=False,
                    template_id=selected_template_id,
                )
            )
        )
        started_at = time.monotonic()

        while not analysis_task.done():
            elapsed = time.monotonic() - started_at
            fake_value, fake_label = _fake_analysis_progress(elapsed)

            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.student_video_temp_path != student_temp_path
                    or not self.is_processing
                ):
                    break

                self.progress_value = max(self.progress_value, fake_value)
                self.progress_label = fake_label

            await asyncio.sleep(0.7)

        result = await analysis_task

        if result.get("error"):
            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.student_video_temp_path != student_temp_path
                ):
                    return None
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
            if (
                self.current_username != analysis_owner_username
                or self.student_video_temp_path != student_temp_path
            ):
                upload_root = Path(rx.get_upload_dir())
                for relpath in artifact_paths:
                    _delete_path(str(upload_root / relpath))
                return None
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
            self.analysis_owner_username = analysis_owner_username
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

    def _refresh_exercises(self):
        self.exercise_options = list_exercises()

    def _refresh_templates(self):
        templates = list_templates(exercise="pushup", active_only=True)
        self.template_options = templates
        if not any(template["id"] == self.selected_template_id for template in templates):
            self.selected_template_id = templates[0]["id"] if templates else DEFAULT_TEMPLATE_ID
        self._apply_selected_template(self.selected_template_id)

    def _apply_selected_template(self, template_id: str):
        templates = self.template_options or list_templates(exercise="pushup", active_only=True)
        template = next((item for item in templates if item["id"] == template_id), None)
        if template is None:
            template = templates[0] if templates else {}
        self.selected_template_id = template.get("id", DEFAULT_TEMPLATE_ID)
        self.selected_template_title = template.get("title", "Hít đất chuẩn")
        self.selected_template_public_url = template_public_url(template)

    def _clear_results(self):
        self._delete_analysis_artifacts()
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

    def _clear_account_scoped_state(self):
        self._delete_student_temp_file()
        self._delete_analysis_artifacts()
        self.student_video_name = ""
        self.student_video_temp_path = ""
        self.student_video_preview_relpath = ""
        self.analysis_artifact_relpaths = []
        self.analysis_owner_username = ""
        self.is_uploading = False
        self.is_processing = False
        self.progress_label = ""
        self.progress_value = 0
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
        self.admin_template_title = ""
        self.admin_template_description = ""
        self.admin_uploading_template = False
        self.admin_template_error = ""
        self.admin_exercise_title = ""
        self.admin_exercise_slug = ""
        self.admin_exercise_description = ""
        self.admin_exercise_error = ""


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
