from __future__ import annotations

import asyncio
from pathlib import Path
import re
import time
import uuid

import reflex as rx

from app.exercises.push_up.auth_store import authenticate, create_user, init_auth_db
from app.exercises.push_up.exercise_registry import create_exercise, init_exercise_db, list_exercises
from app.exercises.push_up.template_registry import (
    DEFAULT_TEMPLATE_ID,
    create_template,
    list_templates,
    template_public_url,
)
from reflex_frontend.api_client import (
    ApiClientError,
    get_analysis_job,
    normalize_moment_artifact_urls,
    normalize_result_artifact_urls,
    refresh_taekwondo_moments_job,
    start_analysis_job,
)


UPLOAD_ID = "student-upload"
TK_UPLOAD_ID = "taekwondo-student-upload"
ADMIN_TEMPLATE_UPLOAD_ID = "admin-template-upload"
DEFAULT_TARGET_PCT = 5


def _safe_name(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", filename).strip("-")
    return cleaned or "student-video.mp4"


def _fake_analysis_progress(elapsed_seconds: float) -> tuple[int, str]:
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


def _fake_taekwondo_progress(elapsed_seconds: float) -> tuple[int, str]:
    schedule = [
        (0.0, 8, "Đang chuẩn bị phân tích Taekwondo..."),
        (1.5, 16, "Đang kiểm tra video học viên..."),
        (4.0, 28, "Đang đọc toàn bộ khung hình..."),
        (8.0, 44, "Đang nhận diện khớp và tư thế..."),
        (14.0, 60, "Đang so sánh chuỗi động tác với video mẫu..."),
        (22.0, 74, "Đang chọn các khoảnh khắc lệch nhiều..."),
        (30.0, 86, "Đang tổng hợp nhận xét của coach..."),
        (38.0, 92, "Đang dựng kết quả hiển thị..."),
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

    return 92, "Đang hoàn thiện kết quả Taekwondo..."


def _pushup_template_cache_exists(template_id: str | None) -> bool:
    try:
        from app.exercises.push_up.analysis_service import template_cache_exists
    except ModuleNotFoundError:
        return True
    return template_cache_exists(template_id)


def _prepare_pushup_template_cache(template_id: str | None) -> None:
    try:
        from app.exercises.push_up.analysis_service import prepare_template_cache
    except ModuleNotFoundError:
        return
    prepare_template_cache(template_id)


def _taekwondo_template_cache_exists() -> bool:
    try:
        from taekwondo.analysis_service import taekwondo_template_cache_exists
    except ModuleNotFoundError:
        return True
    return taekwondo_template_cache_exists()


def _prepare_taekwondo_template_cache() -> None:
    try:
        from taekwondo.analysis_service import prepare_taekwondo_template_cache
    except ModuleNotFoundError:
        return
    prepare_taekwondo_template_cache()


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
    analysis_job_id: str = ""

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

    tk_template_ready: bool = False
    tk_template_loading: bool = False
    tk_template_status: str = "Đang chuẩn bị"
    tk_student_video_name: str = ""
    tk_student_video_temp_path: str = ""
    tk_student_video_preview_relpath: str = ""
    tk_snapshot_relpath: str = ""
    tk_artifact_relpaths: list[str] = []
    tk_analysis_owner_username: str = ""
    tk_analysis_job_id: str = ""
    tk_is_uploading: bool = False
    tk_is_processing: bool = False
    tk_progress_label: str = ""
    tk_progress_value: int = 0
    tk_analysis_error: str = ""
    tk_overall_similarity_pct: float = 0.0
    tk_avg_js_distance: float = 0.0
    tk_summary: str = ""
    tk_coach_feedback: str = ""
    tk_target_pct: int = DEFAULT_TARGET_PCT
    tk_moment_results: list[dict] = []
    tk_is_loading_moments: bool = False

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

    @rx.var
    def tk_has_student_video(self) -> bool:
        return bool(self.tk_student_video_name)

    @rx.var
    def tk_has_results(self) -> bool:
        return bool(self.tk_snapshot_relpath and self.tk_moment_results)

    @rx.var
    def tk_analysis_disabled(self) -> bool:
        return (
            self.tk_is_processing
            or self.tk_is_uploading
            or not self.current_username
            or not self.tk_student_video_temp_path
        )

    @rx.var
    def tk_moments_disabled(self) -> bool:
        return (
            self.tk_is_processing
            or self.tk_is_loading_moments
            or not self.tk_snapshot_relpath
            or not self.tk_analysis_job_id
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
        if _pushup_template_cache_exists(self.selected_template_id):
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"
            return None

        if not self.template_loading:
            self.template_loading = True
            self.template_status = "Đang chuẩn bị"
            return AnalysisState.prepare_template_background
        return None

    def load_taekwondo_page(self):
        init_auth_db()
        init_exercise_db()
        self._refresh_exercises()
        self._refresh_templates()
        _cleanup_stale_temp_files()
        if _taekwondo_template_cache_exists():
            self.tk_template_ready = True
            self.tk_template_loading = False
            self.tk_template_status = "Sẵn sàng"
            return None

        if not self.tk_template_loading:
            self.tk_template_loading = True
            self.tk_template_status = "Đang chuẩn bị"
            return AnalysisState.prepare_taekwondo_template_background
        return None

    @rx.event(background=True)
    async def prepare_template_background(self):
        async with self:
            selected_template_id = self.selected_template_id
        await rx.run_in_thread(lambda: _prepare_pushup_template_cache(selected_template_id))
        async with self:
            self.template_ready = True
            self.template_loading = False
            self.template_status = "Sẵn sàng"

    @rx.event(background=True)
    async def prepare_taekwondo_template_background(self):
        await rx.run_in_thread(_prepare_taekwondo_template_cache)
        async with self:
            self.tk_template_ready = True
            self.tk_template_loading = False
            self.tk_template_status = "Sẵn sàng"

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
        if _pushup_template_cache_exists(self.selected_template_id):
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
        self._clear_results()
        self.is_uploading = False

        return [rx.clear_selected_files(UPLOAD_ID), rx.toast("Đã chọn video.", level="success")]

    def clear_student_video(self):
        self._delete_student_temp_file()
        self._reset_pushup_state()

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

        started_at = time.monotonic()
        try:
            started_job = await rx.run_in_thread(
                lambda: start_analysis_job(
                    video_path=student_temp_path,
                    exercise="pushup",
                    template_id=selected_template_id,
                    save_artifacts=True,
                    enable_vlm_feedback=False,
                )
            )
            job_id = str(started_job["job_id"])
            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.student_video_temp_path != student_temp_path
                    or not self.is_processing
                ):
                    return None
                self.analysis_job_id = job_id

            job_payload = {}
            while True:
                elapsed = time.monotonic() - started_at
                fake_value, fake_label = _fake_analysis_progress(elapsed)
                job_payload = await rx.run_in_thread(lambda: get_analysis_job(job_id))

                async with self:
                    if (
                        self.current_username != analysis_owner_username
                        or self.student_video_temp_path != student_temp_path
                        or not self.is_processing
                    ):
                        return None
                    self.progress_value = max(self.progress_value, fake_value)
                    self.progress_label = fake_label

                if job_payload.get("status") in {"succeeded", "failed"}:
                    break
                await asyncio.sleep(0.8)

            if job_payload.get("status") == "failed":
                result = job_payload.get("result") or {}
                message = str(job_payload.get("error") or result.get("error") or "Phân tích thất bại.")
                async with self:
                    if (
                        self.current_username != analysis_owner_username
                        or self.student_video_temp_path != student_temp_path
                    ):
                        return None
                    self.analysis_error = message
                    self.is_processing = False
                    self.progress_label = ""
                    self.progress_value = 0
                    self.main_errors = []
                    self.rep_results = []
                    self.coach_feedback = ""
                return rx.toast(message, level="error")

            result = normalize_result_artifact_urls(job_payload.get("result") or {})
        except ApiClientError as exc:
            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.student_video_temp_path != student_temp_path
                ):
                    return None
                self.analysis_error = str(exc)
                self.is_processing = False
                self.progress_label = ""
                self.progress_value = 0
                self.main_errors = []
                self.rep_results = []
                self.coach_feedback = ""
            return rx.toast(str(exc), level="error")

        rep_results = []
        for rep in result["rep_results"]:
            rep_results.append(dict(rep))

        async with self:
            if (
                self.current_username != analysis_owner_username
                or self.student_video_temp_path != student_temp_path
            ):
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
            self.analysis_artifact_relpaths = []
            self.analysis_owner_username = analysis_owner_username
            self.progress_value = 100
            self.progress_label = "Đã hoàn tất phân tích."
            self.is_processing = False

        return rx.toast("Đã phân tích xong.", level="success")

    async def upload_taekwondo_video(self, files: list[rx.UploadFile]):
        if not files:
            return rx.toast("Chưa có video nào được chọn.", level="warning")

        self.tk_is_uploading = True
        self.tk_analysis_error = ""

        video = files[0]
        safe_name = _safe_name(video.filename or "taekwondo-video.mp4")
        self._delete_tk_student_temp_file()

        upload_root = Path(rx.get_upload_dir())
        preview_dir = upload_root / "students" / "taekwondo"
        preview_dir.mkdir(parents=True, exist_ok=True)
        relpath = Path("students") / "taekwondo" / f"{uuid.uuid4().hex[:10]}-{safe_name}"
        temp_path = upload_root / relpath
        temp_path.write_bytes(await video.read())

        self.tk_student_video_name = video.filename or safe_name
        self.tk_student_video_temp_path = str(temp_path)
        self.tk_student_video_preview_relpath = relpath.as_posix()
        self.tk_analysis_owner_username = self.current_username
        self._clear_taekwondo_results()
        self.tk_is_uploading = False

        return [rx.clear_selected_files(TK_UPLOAD_ID), rx.toast("Đã chọn video Taekwondo.", level="success")]

    def clear_taekwondo_video(self):
        self._delete_tk_student_temp_file()
        self._reset_taekwondo_state()

    def start_taekwondo_analysis(self):
        if not self.current_username:
            return rx.toast("Vui lòng đăng nhập trước khi phân tích.", level="warning")
        if not self.tk_student_video_temp_path:
            return rx.toast("Vui lòng chọn video trước khi phân tích.", level="warning")

        self.tk_analysis_error = ""
        self.tk_is_processing = True
        self.tk_progress_value = 8
        self.tk_progress_label = "Đang chuẩn bị phân tích Taekwondo..."
        return AnalysisState.run_taekwondo_analysis

    @rx.event(background=True)
    async def run_taekwondo_analysis(self):
        async with self:
            student_temp_path = self.tk_student_video_temp_path
            analysis_owner_username = self.current_username
            self.tk_progress_value = 8
            self.tk_progress_label = "Đang chuẩn bị phân tích Taekwondo..."

        started_at = time.monotonic()
        try:
            started_job = await rx.run_in_thread(
                lambda: start_analysis_job(
                    video_path=student_temp_path,
                    exercise="taekwondo",
                    save_artifacts=True,
                    enable_vlm_feedback=False,
                )
            )
            job_id = str(started_job["job_id"])
            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.tk_student_video_temp_path != student_temp_path
                    or not self.tk_is_processing
                ):
                    return None
                self.tk_analysis_job_id = job_id

            job_payload = {}
            while True:
                elapsed = time.monotonic() - started_at
                fake_value, fake_label = _fake_taekwondo_progress(elapsed)
                job_payload = await rx.run_in_thread(lambda: get_analysis_job(job_id))

                async with self:
                    if (
                        self.current_username != analysis_owner_username
                        or self.tk_student_video_temp_path != student_temp_path
                        or not self.tk_is_processing
                    ):
                        return None
                    self.tk_progress_value = max(self.tk_progress_value, fake_value)
                    self.tk_progress_label = fake_label

                if job_payload.get("status") in {"succeeded", "failed"}:
                    break
                await asyncio.sleep(0.8)

            if job_payload.get("status") == "failed":
                result = job_payload.get("result") or {}
                message = str(job_payload.get("error") or result.get("error") or "Phân tích Taekwondo thất bại.")
                async with self:
                    if (
                        self.current_username != analysis_owner_username
                        or self.tk_student_video_temp_path != student_temp_path
                    ):
                        return None
                    self.tk_analysis_error = message
                    self.tk_is_processing = False
                    self.tk_progress_label = ""
                    self.tk_progress_value = 0
                    self.tk_moment_results = []
                    self.tk_coach_feedback = ""
                    self.tk_snapshot_relpath = ""
                    self.tk_is_loading_moments = False
                return rx.toast(message, level="error")

            result = normalize_result_artifact_urls(job_payload.get("result") or {})
        except ApiClientError as exc:
            async with self:
                if (
                    self.current_username != analysis_owner_username
                    or self.tk_student_video_temp_path != student_temp_path
                ):
                    return None
                self.tk_analysis_error = str(exc)
                self.tk_is_processing = False
                self.tk_progress_label = ""
                self.tk_progress_value = 0
                self.tk_moment_results = []
                self.tk_coach_feedback = ""
                self.tk_snapshot_relpath = ""
                self.tk_is_loading_moments = False
            return rx.toast(str(exc), level="error")

        async with self:
            if (
                self.current_username != analysis_owner_username
                or self.tk_student_video_temp_path != student_temp_path
            ):
                return None

            self.tk_template_ready = True
            self.tk_template_loading = False
            self.tk_template_status = "Sẵn sàng"
            self.tk_overall_similarity_pct = result["overall_similarity_pct"]
            self.tk_avg_js_distance = result["avg_js_distance"]
            self.tk_summary = result["summary"]
            self.tk_coach_feedback = result.get("coach_feedback", "")
            self.tk_target_pct = int(result.get("target_pct", DEFAULT_TARGET_PCT))
            self.tk_moment_results = list(result.get("moment_results", []))
            self.tk_snapshot_relpath = result.get("snapshot_relpath", "")
            self.tk_artifact_relpaths = []
            self.tk_analysis_owner_username = analysis_owner_username
            self.tk_is_loading_moments = False
            self.tk_progress_value = 100
            self.tk_progress_label = "Đã hoàn tất phân tích."
            self.tk_is_processing = False

        return rx.toast("Đã phân tích Taekwondo xong.", level="success")

    def set_taekwondo_target_pct(self, value):
        if isinstance(value, (list, tuple)):
            next_value = int(round(float(value[0]))) if value else self.tk_target_pct
        else:
            next_value = int(round(float(value)))

        next_value = min(max(next_value, 5), 50)
        if next_value == self.tk_target_pct and self.tk_moment_results:
            return None

        self.tk_target_pct = next_value
        self.tk_analysis_error = ""
        if not self.tk_snapshot_relpath or not self.tk_analysis_job_id or self.tk_is_processing or self.tk_is_loading_moments:
            return None
        self.tk_is_loading_moments = True
        return AnalysisState.refresh_taekwondo_moments

    @rx.event(background=True)
    async def refresh_taekwondo_moments(self):
        async with self:
            snapshot_relpath = self.tk_snapshot_relpath
            job_id = self.tk_analysis_job_id
            target_pct = self.tk_target_pct
            analysis_owner_username = self.current_username
            student_temp_path = self.tk_student_video_temp_path

        if not snapshot_relpath or not job_id:
            async with self:
                self.tk_is_loading_moments = False
            return None

        try:
            result = await rx.run_in_thread(
                lambda: refresh_taekwondo_moments_job(
                    job_id=job_id,
                    target_pct=target_pct,
                )
            )
        except Exception as exc:
            async with self:
                if (
                    self.current_username == analysis_owner_username
                    and self.tk_snapshot_relpath == snapshot_relpath
                    and self.tk_student_video_temp_path == student_temp_path
                ):
                    self.tk_analysis_error = str(exc)
                    self.tk_is_loading_moments = False
            return None

        async with self:
            if (
                self.current_username != analysis_owner_username
                or self.tk_snapshot_relpath != snapshot_relpath
                or self.tk_student_video_temp_path != student_temp_path
            ):
                self.tk_is_loading_moments = False
                return None
                self.tk_target_pct = int(result["target_pct"])
            self.tk_moment_results = normalize_moment_artifact_urls(list(result["moment_results"]))
            self.tk_artifact_relpaths = []
            self.tk_is_loading_moments = False

    def _delete_student_temp_file(self):
        _delete_path(self.student_video_temp_path)

    def _delete_analysis_artifacts(self):
        _delete_relpaths(self.analysis_artifact_relpaths)

    def _delete_tk_student_temp_file(self):
        _delete_path(self.tk_student_video_temp_path)

    def _delete_tk_analysis_artifacts(self):
        _delete_relpaths(self.tk_artifact_relpaths)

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
        self.progress_label = ""
        self.progress_value = 0
        self.is_processing = False

    def _clear_taekwondo_results(self):
        self._delete_tk_analysis_artifacts()
        self.tk_snapshot_relpath = ""
        self.tk_artifact_relpaths = []
        self.tk_analysis_error = ""
        self.tk_overall_similarity_pct = 0.0
        self.tk_avg_js_distance = 0.0
        self.tk_summary = ""
        self.tk_coach_feedback = ""
        self.tk_target_pct = DEFAULT_TARGET_PCT
        self.tk_moment_results = []
        self.tk_is_loading_moments = False
        self.tk_progress_label = ""
        self.tk_progress_value = 0
        self.tk_is_processing = False

    def _reset_pushup_state(self):
        self.student_video_name = ""
        self.student_video_temp_path = ""
        self.student_video_preview_relpath = ""
        self.analysis_owner_username = ""
        self.analysis_job_id = ""
        self.is_uploading = False
        self._clear_results()

    def _reset_taekwondo_state(self):
        self.tk_student_video_name = ""
        self.tk_student_video_temp_path = ""
        self.tk_student_video_preview_relpath = ""
        self.tk_analysis_owner_username = ""
        self.tk_analysis_job_id = ""
        self.tk_is_uploading = False
        self._clear_taekwondo_results()

    def _clear_account_scoped_state(self):
        self._delete_student_temp_file()
        self._delete_tk_student_temp_file()
        self._reset_pushup_state()
        self._reset_taekwondo_state()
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


def _delete_relpaths(relpaths: list[str]) -> None:
    if not relpaths:
        return
    upload_root = Path(rx.get_upload_dir())
    parents = set()
    for relpath in relpaths:
        path = upload_root / relpath
        parents.add(path.parent)
        _delete_path(str(path))
    for parent in sorted(parents, key=lambda item: len(item.parts), reverse=True):
        _delete_empty_dir(parent)


def _merge_relpaths(existing: list[str], new_paths: list[str]) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()
    for path in [*existing, *new_paths]:
        if path and path not in seen:
            ordered.append(path)
            seen.add(path)
    return ordered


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
            if path.is_file() and path.stat().st_mtime < cutoff:
                path.unlink(missing_ok=True)
        except OSError:
            continue

    for path in sorted(paths, key=lambda item: len(item.parts), reverse=True):
        if path.is_dir():
            _delete_empty_dir(path)


def _delete_empty_dir(directory: Path) -> None:
    try:
        directory.rmdir()
    except OSError:
        pass
