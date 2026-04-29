from __future__ import annotations

import reflex as rx

from reflex_frontend.state import AnalysisState, ADMIN_TEMPLATE_UPLOAD_ID, UPLOAD_ID


TEMPLATE_VIDEO_PATH = "/push_up_template.mp4"

COLORS = {
    "bg": "#f7f9fb",
    "surface": "#ffffff",
    "surface_soft": "#f1f5f9",
    "border": "#dbe3ea",
    "text": "#111827",
    "muted": "#64748b",
    "primary": "#16a34a",
    "primary_dark": "#15803d",
    "primary_soft": "#dcfce7",
    "blue": "#2563eb",
    "blue_soft": "#dbeafe",
    "warning": "#b45309",
    "warning_soft": "#fef3c7",
    "danger": "#dc2626",
    "danger_soft": "#fee2e2",
}


def shell(*children) -> rx.Component:
    return rx.box(
        navbar(),
        rx.box(
            *children,
            max_width="1120px",
            margin="0 auto",
            padding="32px 20px 56px",
        ),
        min_height="100vh",
        background=COLORS["bg"],
        color=COLORS["text"],
    )


def navbar() -> rx.Component:
    link_style = {
        "color": COLORS["muted"],
        "font_weight": "600",
        "text_decoration": "none",
    }
    return rx.box(
        rx.hstack(
            rx.link(
                rx.hstack(
                    rx.box(
                        rx.icon("activity", size=18, color="white"),
                        width="36px",
                        height="36px",
                        border_radius="10px",
                        display="flex",
                        align_items="center",
                        justify_content="center",
                        background=COLORS["primary"],
                    ),
                    rx.text("AI Coach", font_weight="800",
                            font_size="1.05rem"),
                    spacing="3",
                    align="center",
                ),
                href="/",
                color=COLORS["text"],
                text_decoration="none",
            ),
            rx.spacer(),
            rx.hstack(
                rx.link("Trang chủ", href="/", style=link_style),
                rx.link("Bài tập", href="/exercises", style=link_style),
                rx.cond(
                    AnalysisState.is_admin,
                    rx.link("Admin", href="/admin/templates", style=link_style),
                    rx.fragment(),
                ),
                spacing="5",
            ),
            rx.cond(
                AnalysisState.is_authenticated,
                rx.hstack(
                    user_identity(),
                    rx.button(
                        rx.icon("log-out", size=16),
                        "Đăng xuất",
                        variant="soft",
                        color_scheme="gray",
                        border_radius="10px",
                        height="40px",
                        on_click=AnalysisState.logout,
                    ),
                    spacing="2",
                    align="center",
                ),
                rx.link(
                    rx.button(
                        rx.icon("log-in", size=16),
                        "Đăng nhập",
                        background=COLORS["primary"],
                        color="white",
                        border_radius="10px",
                        height="40px",
                    ),
                    href="/login",
                ),
            ),
            width="100%",
            align="center",
        ),
        position="sticky",
        top="0",
        z_index="20",
        background="rgba(247, 249, 251, 0.94)",
        backdrop_filter="blur(14px)",
        border_bottom=f"1px solid {COLORS['border']}",
        padding="12px 20px",
    )


def user_identity() -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.icon("circle-user-round", size=17, color=COLORS["primary_dark"]),
            width="34px",
            height="34px",
            border_radius="10px",
            display="flex",
            align_items="center",
            justify_content="center",
            background=COLORS["primary_soft"],
        ),
        rx.vstack(
            rx.text(
                AnalysisState.current_username,
                font_weight="800",
                font_size="0.92rem",
                line_height="1.1",
                max_width="150px",
                overflow="hidden",
                text_overflow="ellipsis",
                white_space="nowrap",
            ),
            badge(AnalysisState.current_role, "success"),
            spacing="1",
            align="start",
        ),
        spacing="2",
        align="center",
    )


def badge(text, tone: str = "neutral") -> rx.Component:
    styles = {
        "neutral": (COLORS["surface_soft"], COLORS["muted"]),
        "success": (COLORS["primary_soft"], COLORS["primary_dark"]),
        "info": (COLORS["blue_soft"], COLORS["blue"]),
        "warning": (COLORS["warning_soft"], COLORS["warning"]),
        "danger": (COLORS["danger_soft"], COLORS["danger"]),
    }
    bg, color = styles[tone]
    return rx.box(
        text,
        background=bg,
        color=color,
        border_radius="999px",
        padding="4px 10px",
        font_size="0.78rem",
        font_weight="700",
        line_height="1.2",
        display="inline-flex",
        align_items="center",
    )


def primary_button(label: str, icon: str, **props) -> rx.Component:
    height = props.pop("height", "52px")
    return rx.button(
        rx.icon(icon, size=18),
        label,
        background=COLORS["primary"],
        color="white",
        border_radius="12px",
        height=height,
        padding="0 22px",
        font_weight="800",
        box_shadow="0 12px 24px rgba(22, 163, 74, 0.26)",
        _hover={"background": COLORS["primary_dark"]},
        **props,
    )


def secondary_button(label: str, icon: str, **props) -> rx.Component:
    return rx.button(
        rx.icon(icon, size=17),
        label,
        variant="soft",
        color_scheme="gray",
        border_radius="12px",
        height="44px",
        font_weight="700",
        **props,
    )


def soft_action_button(label: str, icon: str, **props) -> rx.Component:
    height = props.pop("height", "42px")
    return rx.button(
        rx.icon(icon, size=17),
        label,
        background=COLORS["blue_soft"],
        color=COLORS["blue"],
        border=f"1px solid {COLORS['blue']}",
        border_radius="12px",
        height=height,
        font_weight="800",
        _hover={"background": "#bfdbfe"},
        **props,
    )


def home_page_content() -> rx.Component:
    return shell(
        rx.grid(
            rx.vstack(
                badge("AI Coach", "success"),
                rx.heading(
                    "Phân tích động tác tập luyện bằng AI",
                    font_size=["2.2rem", "3.4rem"],
                    line_height="1.05",
                    letter_spacing="0",
                    max_width="720px",
                ),
                rx.hstack(
                    rx.link(primary_button("Bắt đầu phân tích",
                            "arrow-right"), href="/exercises/pushup"),
                    rx.link(secondary_button("Xem bài tập", "dumbbell"), href="/exercises"),
                    spacing="3",
                    wrap="wrap",
                    padding_top="10px",
                ),
                spacing="6",
                align="start",
                justify="center",
                min_height="460px",
            ),
            hero_visual(),
            columns="repeat(auto-fit, minmax(320px, 1fr))",
            gap="48px",
            align_items="center",
            padding_top="24px",
        ),
    )


def login_page_content() -> rx.Component:
    return shell(
        rx.grid(
            rx.vstack(
                badge("Tài khoản", "info"),
                rx.heading("Đăng nhập", font_size="2.15rem", line_height="1.12"),
                rx.text(
                    "User dùng app để phân tích video. Admin có thêm quyền quản lý video mẫu.",
                    color=COLORS["muted"],
                    line_height="1.6",
                    max_width="520px",
                ),
                spacing="3",
                align="start",
            ),
            auth_panel(),
            columns="repeat(auto-fit, minmax(320px, 1fr))",
            gap="32px",
            align_items="start",
            padding_top="36px",
        )
    )


def auth_panel() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Thông tin đăng nhập", font_weight="800", font_size="1.08rem"),
            rx.input(
                placeholder="Tên đăng nhập",
                value=AnalysisState.auth_username,
                on_change=AnalysisState.set_auth_username,
                height="44px",
                width="100%",
            ),
            rx.input(
                placeholder="Mật khẩu",
                type="password",
                value=AnalysisState.auth_password,
                on_change=AnalysisState.set_auth_password,
                height="44px",
                width="100%",
            ),
            rx.cond(
                AnalysisState.auth_error != "",
                rx.box(
                    AnalysisState.auth_error,
                    background=COLORS["danger_soft"],
                    color=COLORS["danger"],
                    border_radius="10px",
                    padding="10px 12px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                primary_button("Đăng nhập", "log-in", on_click=AnalysisState.login),
                secondary_button("Tạo user", "user-plus", on_click=AnalysisState.register_user),
                spacing="3",
                width="100%",
            ),
            rx.box(
                rx.text("Tài khoản admin được seed từ ADMIN_USERNAME và ADMIN_PASSWORD trong .env.", color=COLORS["muted"], font_size="0.88rem"),
                background=COLORS["surface_soft"],
                border=f"1px solid {COLORS['border']}",
                border_radius="12px",
                padding="12px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def hero_visual() -> rx.Component:
    return rx.box(
        rx.image(
            src="/homepage_01.png",
            alt="AI Coach homepage",
            width="100%",
            height="100%",
            object_fit="contain",
            object_position="center",
            display="block",
        ),
        rx.box(
            position="absolute",
            inset="0",
            background="linear-gradient(180deg, rgba(17, 24, 39, 0.02), rgba(17, 24, 39, 0.20))",
        ),
        position="relative",
        width="100%",
        aspect_ratio="2816 / 1536",
        min_height="260px",
        max_height="460px",
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        background="#eef2f7",
        overflow="hidden",
    )


def exercises_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    badge("Bài tập", "info"),
                    rx.heading("Chọn bài tập", font_size="2.15rem", line_height="1.12"),
                    spacing="2",
                    align="start",
                ),
                rx.spacer(),
                width="100%",
                align="center",
            ),
            rx.cond(
                AnalysisState.is_admin,
                exercise_quick_add_panel(),
                rx.fragment(),
            ),
            rx.grid(
                rx.foreach(AnalysisState.exercise_options, exercise_list_card),
                columns="repeat(auto-fill, minmax(min(100%, 280px), 320px))",
                gap="18px",
                width="100%",
                justify_content="start",
                align_items="stretch",
            ),
            spacing="6",
            align="start",
            width="100%",
        )
    )


def pushup_analysis_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    badge("Hít đất", "success"),
                    rx.heading("Phân tích hít đất", font_size="2.1rem", line_height="1.12"),
                    spacing="2",
                    align="start",
                ),
                rx.spacer(),
                rx.cond(
                    AnalysisState.has_results,
                    secondary_button("Video khác", "rotate-ccw", on_click=AnalysisState.clear_student_video),
                    rx.fragment(),
                ),
                width="100%",
                align="center",
            ),
            rx.grid(
                sample_video_card(),
                upload_video_card(),
                columns="repeat(auto-fit, minmax(340px, 1fr))",
                gap="22px",
                width="100%",
                align_items="stretch",
            ),
            action_bar(),
            tips_card(),
            rx.cond(AnalysisState.has_results, results_panel(), rx.fragment()),
            spacing="6",
            align="start",
            width="100%",
        )
    )


def exercise_list_card(exercise: dict) -> rx.Component:
    return rx.box(
        rx.cond(
            exercise["is_available"],
            rx.link(
                exercise_card_body(exercise),
                href=exercise["route"],
                text_decoration="none",
                color=COLORS["text"],
            ),
            exercise_card_body(exercise),
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="16px",
        width="100%",
        max_width="320px",
        box_shadow="0 16px 34px rgba(15, 23, 42, 0.06)",
        _hover={
            "transform": "translateY(-2px)",
            "box_shadow": "0 22px 44px rgba(15, 23, 42, 0.10)",
        },
        transition="all 160ms ease",
    )


def exercise_card_body(exercise: dict) -> rx.Component:
    return rx.vstack(
        exercise_thumbnail(exercise["is_available"]),
        rx.hstack(
            rx.text(exercise["title"], font_weight="800", font_size="1.16rem"),
            rx.cond(
                exercise["is_available"],
                badge("Đang hỗ trợ", "success"),
                badge("Chưa có core", "warning"),
            ),
            spacing="2",
            align="center",
            wrap="wrap",
        ),
        rx.text(
            exercise["description"],
            color=COLORS["muted"],
            font_size="0.9rem",
            line_height="1.5",
            min_height="44px",
        ),
        rx.cond(
            exercise["is_available"],
            primary_button("Phân tích", "arrow-right", width="100%"),
            secondary_button("Đang chuẩn bị", "clock", width="100%", disabled=True),
        ),
        spacing="4",
        width="100%",
        align="start",
    )


def exercise_thumbnail(is_available) -> rx.Component:
    return rx.box(
        rx.cond(
            is_available,
            rx.video(
                src=TEMPLATE_VIDEO_PATH,
                width="100%",
                height="100%",
                muted=True,
                plays_inline=True,
                controls=False,
                border_radius="14px",
                object_fit="cover",
                object_position="center",
            ),
            rx.box(
                rx.icon("dumbbell", size=34, color=COLORS["muted"]),
                width="100%",
                height="100%",
                display="flex",
                align_items="center",
                justify_content="center",
                background=COLORS["surface_soft"],
            ),
        ),
        width="100%",
        aspect_ratio="16 / 10",
        border_radius="14px",
        background=COLORS["surface_soft"],
        overflow="hidden",
    )


def exercise_quick_add_panel() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.hstack(
                    rx.box(
                        rx.icon("plus", size=18, color=COLORS["primary_dark"]),
                        width="36px",
                        height="36px",
                        border_radius="10px",
                        display="flex",
                        align_items="center",
                        justify_content="center",
                        background=COLORS["primary_soft"],
                    ),
                    rx.vstack(
                        rx.text("Thêm bài tập", font_weight="800", font_size="1rem"),
                        rx.text(
                            "Tạo mục bài tập trước, core phân tích có thể nối sau.",
                            color=COLORS["muted"],
                            font_size="0.88rem",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    spacing="3",
                    align="center",
                ),
                rx.spacer(),
                badge("Admin", "success"),
                width="100%",
                align="center",
            ),
            rx.grid(
                rx.input(
                    placeholder="Tên bài tập",
                    value=AnalysisState.admin_exercise_title,
                    on_change=AnalysisState.set_admin_exercise_title,
                    height="42px",
                    width="100%",
                ),
                rx.input(
                    placeholder="Mã bài tập, ví dụ: pull-up",
                    value=AnalysisState.admin_exercise_slug,
                    on_change=AnalysisState.set_admin_exercise_slug,
                    height="42px",
                    width="100%",
                ),
                columns="repeat(auto-fit, minmax(220px, 1fr))",
                gap="12px",
                width="100%",
            ),
            rx.text_area(
                placeholder="Mô tả ngắn",
                value=AnalysisState.admin_exercise_description,
                on_change=AnalysisState.set_admin_exercise_description,
                min_height="82px",
                width="100%",
            ),
            rx.cond(
                AnalysisState.admin_exercise_error != "",
                rx.box(
                    AnalysisState.admin_exercise_error,
                    background=COLORS["danger_soft"],
                    color=COLORS["danger"],
                    border_radius="12px",
                    padding="10px 12px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.hstack(
                rx.spacer(),
                primary_button(
                    "Thêm bài tập",
                    "plus",
                    height="44px",
                    on_click=AnalysisState.create_admin_exercise,
                ),
                width="100%",
                align="center",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="16px",
        width="100%",
        box_shadow="0 12px 28px rgba(15, 23, 42, 0.05)",
    )


def video_shell(title: str, subtitle: str, right=None, *children) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(title, font_weight="800", font_size="1.08rem"),
                    rx.cond(
                        subtitle != "",
                        rx.text(subtitle, color=COLORS["muted"], font_size="0.9rem"),
                        rx.fragment(),
                    ),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                right if right is not None else rx.fragment(),
                width="100%",
                align="start",
            ),
            *children,
            spacing="5",
            align="start",
            height="100%",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        min_height="390px",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def sample_video_card() -> rx.Component:
    return video_shell(
        AnalysisState.selected_template_title,
        "",
        badge(AnalysisState.template_status, "success"),
        rx.video(
            src=AnalysisState.selected_template_public_url,
            controls=True,
            width="100%",
            height="300px",
            border_radius="12px",
        ),
        template_picker(),
    )


def template_picker() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.icon("list-video", size=17, color=COLORS["primary"]),
            rx.text("Chọn video mẫu", font_weight="800", font_size="0.95rem"),
            rx.spacer(),
            rx.cond(
                AnalysisState.is_admin,
                rx.link(
                    soft_action_button("Thêm mẫu", "plus", height="36px"),
                    href="/admin/templates",
                ),
                rx.fragment(),
            ),
            width="100%",
            align="center",
        ),
        rx.vstack(
            rx.foreach(AnalysisState.template_options, template_choice_item),
            spacing="2",
            width="100%",
            align="start",
        ),
        spacing="3",
        width="100%",
        align="start",
    )


def template_choice_item(template: dict) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(template["title"], font_weight="800", font_size="0.92rem"),
                rx.text(template["description"], color=COLORS["muted"], font_size="0.82rem"),
                spacing="1",
                align="start",
            ),
            rx.spacer(),
            rx.cond(
                AnalysisState.selected_template_id == template["id"],
                badge("Đang dùng", "success"),
                rx.button(
                    rx.icon("check", size=15),
                    "Dùng",
                    height="34px",
                    border_radius="10px",
                    variant="soft",
                    on_click=AnalysisState.select_template(template["id"]),
                ),
            ),
            width="100%",
            align="center",
        ),
        background=rx.cond(
            AnalysisState.selected_template_id == template["id"],
            COLORS["primary_soft"],
            COLORS["surface_soft"],
        ),
        border=f"1px solid {COLORS['border']}",
        border_radius="12px",
        padding="10px 12px",
        width="100%",
    )


def upload_video_card() -> rx.Component:
    return video_shell(
        "Video của bạn",
        "",
        rx.cond(AnalysisState.has_student_video, badge(
            "Đã tải lên", "success"), badge("Chưa có video", "neutral")),
        rx.cond(
            AnalysisState.has_student_video,
            uploaded_video_preview(),
            upload_dropzone(),
        ),
    )


def upload_dropzone() -> rx.Component:
    return rx.upload(
        rx.vstack(
            rx.box(
                rx.icon("cloud_upload", size=32, color=COLORS["primary"]),
                width="64px",
                height="64px",
                border_radius="16px",
                background=COLORS["primary_soft"],
                display="flex",
                align_items="center",
                justify_content="center",
            ),
            rx.text("Chọn video", font_weight="800", font_size="1rem"),
            rx.text("MP4 hoặc MOV", color=COLORS["muted"], font_size="0.92rem"),
            rx.text("Bấm để chọn hoặc kéo thả", color=COLORS["muted"], font_size="0.88rem"),
            spacing="4",
            align="center",
            justify="center",
            min_height="300px",
            width="100%",
        ),
        id=UPLOAD_ID,
        accept={"video/mp4": [".mp4"], "video/quicktime": [".mov"]},
        max_files=1,
        multiple=False,
        on_drop=AnalysisState.upload_student_video(
            rx.upload_files(upload_id=UPLOAD_ID)),
        border=f"2px dashed {COLORS['border']}",
        border_radius="14px",
        background=COLORS["surface_soft"],
        padding="0",
        width="100%",
        cursor="pointer",
        drag_active_style={
            "border_color": COLORS["primary"], "background": COLORS["primary_soft"]},
    )


def uploaded_video_preview() -> rx.Component:
    return rx.vstack(
        rx.video(
            src=rx.get_upload_url(AnalysisState.student_video_preview_relpath),
            controls=True,
            width="100%",
            height="300px",
            border_radius="12px",
            object_fit="cover",
        ),
        rx.hstack(
            rx.icon("shield-check", size=17, color=COLORS["primary"]),
            rx.text("Video tạm, không lưu trong repo",
                    color=COLORS["muted"], font_size="0.92rem"),
            rx.spacer(),
            soft_action_button("Đổi video", "refresh-cw", on_click=AnalysisState.clear_student_video),
            width="100%",
            align="center",
        ),
        spacing="3",
        width="100%",
        align="start",
    )


def action_bar() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(
                        rx.cond(
                            AnalysisState.is_authenticated,
                            "Sẵn sàng phân tích?",
                            "Đăng nhập để phân tích",
                        ),
                        font_weight="800",
                        font_size="1.05rem",
                    ),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.cond(
                    AnalysisState.is_authenticated,
                    primary_button(
                        "Phân tích",
                        "scan-line",
                        on_click=AnalysisState.start_analysis,
                        disabled=AnalysisState.analysis_disabled,
                        loading=AnalysisState.is_processing,
                    ),
                    rx.link(primary_button("Đăng nhập", "log-in"), href="/login"),
                ),
                width="100%",
                align="center",
            ),
            rx.cond(
                AnalysisState.is_processing,
                rx.box(
                    rx.text(AnalysisState.progress_label,
                            color=COLORS["muted"], font_size="0.92rem", margin_bottom="8px"),
                    rx.progress(value=AnalysisState.progress_value,
                                width="100%"),
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.cond(
                AnalysisState.analysis_error != "",
                rx.box(
                    AnalysisState.analysis_error,
                    background=COLORS["danger_soft"],
                    color=COLORS["danger"],
                    border_radius="12px",
                    padding="12px 14px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            spacing="3",
            width="100%",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
    )


def tips_card() -> rx.Component:
    tips = [
        ("camera", "Đặt camera ngang thân người"),
        ("maximize", "Quay rõ toàn thân"),
        ("sun", "Đủ sáng, ít rung"),
        ("repeat", "5-10 rep rõ ràng"),
    ]
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.icon("circle_check", size=18, color=COLORS["primary"]),
                rx.text("Lưu ý khi quay video", font_weight="800"),
                spacing="2",
                align="center",
            ),
            rx.grid(
                *[tip_item(icon, text) for icon, text in tips],
                columns="repeat(auto-fit, minmax(180px, 1fr))",
                gap="10px",
                width="100%",
            ),
            spacing="3",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="16px",
        padding="16px",
        width="100%",
    )


def tip_item(icon: str, text: str) -> rx.Component:
    return rx.hstack(
        rx.icon(icon, size=16, color=COLORS["primary"]),
        rx.text(text, color=COLORS["muted"], font_size="0.9rem"),
        spacing="2",
        align="center",
    )


def results_panel() -> rx.Component:
    return rx.vstack(
        rx.heading("Kết quả", font_size="1.45rem"),
        rx.grid(
            metric("Điểm", f"{AnalysisState.overall_score_pct}%", "Tổng quan"),
            metric("Số rep", AnalysisState.student_reps, "Đã phát hiện"),
            metric("Rep tốt", AnalysisState.good_reps, "Không lỗi nặng"),
            metric("Cần chú ý", AnalysisState.serious_reps, "Lỗi nghiêm trọng"),
            columns="repeat(auto-fit, minmax(150px, 1fr))",
            gap="12px",
            width="100%",
        ),
        rx.box(
            rx.text(AnalysisState.summary,
                    color=COLORS["muted"], line_height="1.6"),
            background=COLORS["surface"],
            border=f"1px solid {COLORS['border']}",
            border_radius="16px",
            padding="16px",
            width="100%",
        ),
        rx.cond(
            AnalysisState.coach_feedback != "",
            coach_feedback_card(),
            rx.fragment(),
        ),
        rx.vstack(
            rx.foreach(AnalysisState.rep_results, rep_result_item),
            spacing="3",
            width="100%",
            align="start",
        ),
        spacing="4",
        width="100%",
        align="start",
        padding_top="8px",
    )


def coach_feedback_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.icon("sparkles", size=18, color="white"),
                    width="34px",
                    height="34px",
                    border_radius="10px",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    background=COLORS["blue"],
                ),
                rx.vstack(
                    rx.text("Nhận xét từ AI Coach", font_weight="800"),
                    rx.text("Dựa trên lỗi từng rep và điểm tổng quan",
                            color=COLORS["muted"], font_size="0.86rem"),
                    spacing="1",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),
            rx.text(
                AnalysisState.coach_feedback,
                color=COLORS["text"],
                line_height="1.65",
                white_space="pre-line",
            ),
            spacing="3",
            align="start",
        ),
        background="linear-gradient(135deg, #eff6ff 0%, #ffffff 70%)",
        border=f"1px solid {COLORS['blue_soft']}",
        border_radius="16px",
        padding="16px",
        width="100%",
    )


def metric(title: str, value, label: str) -> rx.Component:
    return rx.box(
        rx.text(title, color=COLORS["muted"], font_size="0.84rem"),
        rx.heading(value, font_size="1.55rem", margin_top="4px"),
        rx.text(label, color=COLORS["muted"],
                font_size="0.84rem", margin_top="4px"),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="14px",
    )


def rep_result_item(rep: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(f"Rep {rep['rep_num']}", font_weight="800"),
                status_badge(rep["status"], rep["status_tone"]),
                rx.spacer(),
                rx.heading(f"{rep['score_pct']}%", font_size="1.25rem"),
                width="100%",
                align="center",
            ),
            rx.text(rep["primary_error"],
                    color=COLORS["muted"], font_size="0.92rem"),
            rx.cond(
                rep["student_frame_path"] != "",
                rx.grid(
                    frame_image("Video của bạn", rep["student_frame_path"]),
                    frame_image("Mẫu chuẩn", rep["expert_frame_path"]),
                    columns="repeat(auto-fit, minmax(260px, 1fr))",
                    gap="12px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            rx.cond(
                rep["llm_feedback"] != "",
                feedback_note(
                    "Feedback từ VLM",
                    "Dựa trên ảnh học viên, ảnh mẫu và rule-based context",
                    rep["llm_feedback"],
                    "info",
                ),
                rx.fragment(),
            ),
            feedback_note(
                "Feedback rule-based",
                "Dựa trên landmark, góc khớp và ngưỡng kỹ thuật",
                rep["rule_feedback"],
                "neutral",
            ),
            spacing="3",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="16px",
        padding="16px",
        width="100%",
    )


def feedback_note(title: str, subtitle: str, content, tone: str) -> rx.Component:
    bg = COLORS["blue_soft"] if tone == "info" else COLORS["surface_soft"]
    border = COLORS["blue_soft"] if tone == "info" else COLORS["border"]
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(title, font_weight="800", font_size="0.92rem"),
                badge("VLM" if tone == "info" else "Rule", "info" if tone == "info" else "neutral"),
                spacing="2",
                align="center",
            ),
            rx.text(subtitle, color=COLORS["muted"], font_size="0.82rem"),
            rx.text(content, color=COLORS["muted"],
                    font_size="0.93rem", line_height="1.55"),
            spacing="2",
            align="start",
        ),
        background=bg,
        border=f"1px solid {border}",
        border_radius="12px",
        padding="12px",
        width="100%",
    )


def frame_image(title: str, path) -> rx.Component:
    return rx.box(
        rx.text(title, font_weight="700",
                font_size="0.9rem", margin_bottom="8px"),
        rx.box(
            rx.image(
                src=rx.get_upload_url(path),
                width="100%",
                height="100%",
                object_fit="contain",
                object_position="center",
                display="block",
            ),
            width="100%",
            height=["260px", "320px"],
            background="#eef2f7",
            border=f"1px solid {COLORS['border']}",
            border_radius="12px",
            overflow="hidden",
            display="flex",
            align_items="center",
            justify_content="center",
        ),
        width="100%",
    )


def status_badge(text, tone) -> rx.Component:
    return rx.match(
        tone,
        ("good", badge(text, "success")),
        ("warning", badge(text, "warning")),
        badge(text, "danger"),
    )


def admin_templates_page_content() -> rx.Component:
    return shell(
        rx.cond(
            AnalysisState.is_admin,
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        badge("Admin", "success"),
                        rx.heading("Quản trị bài tập", font_size="2.1rem", line_height="1.12"),
                        spacing="2",
                        align="start",
                    ),
                    rx.spacer(),
                    width="100%",
                    align="center",
                ),
                rx.grid(
                    admin_create_exercise_card(),
                    admin_exercise_list_card(),
                    columns="repeat(auto-fit, minmax(340px, 1fr))",
                    gap="22px",
                    width="100%",
                    align_items="start",
                ),
                rx.hstack(
                    rx.vstack(
                        badge("Push-up core", "info"),
                        rx.heading("Video mẫu hít đất", font_size="1.55rem", line_height="1.2"),
                        rx.text(
                            "Hiện pipeline phân tích mới hỗ trợ push-up, nên video mẫu vẫn gắn với bài tập này.",
                            color=COLORS["muted"],
                            line_height="1.5",
                        ),
                        spacing="2",
                        align="start",
                    ),
                    width="100%",
                    align="center",
                    padding_top="8px",
                ),
                rx.grid(
                    admin_upload_template_card(),
                    admin_template_list_card(),
                    columns="repeat(auto-fit, minmax(340px, 1fr))",
                    gap="22px",
                    width="100%",
                    align_items="start",
                ),
                spacing="6",
                align="start",
                width="100%",
            ),
            rx.box(
                rx.vstack(
                    rx.icon("shield-alert", size=34, color=COLORS["warning"]),
                    rx.heading("Cần quyền admin", font_size="1.5rem"),
                    rx.text(
                        "Đăng nhập bằng tài khoản admin để quản lý bài tập và video mẫu.",
                        color=COLORS["muted"],
                    ),
                    rx.link(primary_button("Đăng nhập", "log-in"), href="/login"),
                    spacing="4",
                    align="center",
                ),
                background=COLORS["surface"],
                border=f"1px solid {COLORS['border']}",
                border_radius="18px",
                padding="32px",
                width="100%",
            ),
        )
    )


def admin_create_exercise_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Thêm bài tập", font_weight="800", font_size="1.08rem"),
            rx.input(
                placeholder="Tên bài tập, ví dụ: Lên xà",
                value=AnalysisState.admin_exercise_title,
                on_change=AnalysisState.set_admin_exercise_title,
                height="44px",
                width="100%",
            ),
            rx.input(
                placeholder="Mã bài tập, ví dụ: pull-up",
                value=AnalysisState.admin_exercise_slug,
                on_change=AnalysisState.set_admin_exercise_slug,
                height="44px",
                width="100%",
            ),
            rx.text_area(
                placeholder="Mô tả ngắn",
                value=AnalysisState.admin_exercise_description,
                on_change=AnalysisState.set_admin_exercise_description,
                min_height="92px",
                width="100%",
            ),
            rx.cond(
                AnalysisState.admin_exercise_error != "",
                rx.box(
                    AnalysisState.admin_exercise_error,
                    background=COLORS["danger_soft"],
                    color=COLORS["danger"],
                    border_radius="12px",
                    padding="12px 14px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            primary_button(
                "Thêm bài tập",
                "plus",
                width="100%",
                on_click=AnalysisState.create_admin_exercise,
            ),
            rx.box(
                rx.text(
                    "Bài tập mới sẽ xuất hiện trong catalog ở trạng thái chưa có core phân tích.",
                    color=COLORS["muted"],
                    font_size="0.88rem",
                    line_height="1.5",
                ),
                background=COLORS["surface_soft"],
                border=f"1px solid {COLORS['border']}",
                border_radius="12px",
                padding="12px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def admin_exercise_list_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Bài tập hiện có", font_weight="800", font_size="1.08rem"),
            rx.vstack(
                rx.foreach(AnalysisState.exercise_options, admin_exercise_item),
                spacing="3",
                width="100%",
                align="start",
            ),
            spacing="4",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def admin_exercise_item(exercise: dict) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.box(
                rx.icon("dumbbell", size=18, color=COLORS["primary"]),
                width="38px",
                height="38px",
                border_radius="12px",
                display="flex",
                align_items="center",
                justify_content="center",
                background=COLORS["primary_soft"],
            ),
            rx.vstack(
                rx.hstack(
                    rx.text(exercise["title"], font_weight="800"),
                    rx.cond(
                        exercise["is_available"],
                        badge("Đang hỗ trợ", "success"),
                        badge("Chưa có core", "warning"),
                    ),
                    spacing="2",
                    align="center",
                    wrap="wrap",
                ),
                rx.text(exercise["slug"], color=COLORS["muted"], font_size="0.82rem"),
                rx.text(
                    exercise["description"],
                    color=COLORS["muted"],
                    font_size="0.86rem",
                    line_height="1.5",
                ),
                spacing="1",
                align="start",
            ),
            spacing="3",
            align="start",
            width="100%",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="12px",
        width="100%",
    )


def admin_upload_template_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Thêm video mẫu", font_weight="800", font_size="1.08rem"),
            rx.input(
                placeholder="Tên video mẫu",
                value=AnalysisState.admin_template_title,
                on_change=AnalysisState.set_admin_template_title,
                height="44px",
                width="100%",
            ),
            rx.text_area(
                placeholder="Mô tả ngắn",
                value=AnalysisState.admin_template_description,
                on_change=AnalysisState.set_admin_template_description,
                min_height="92px",
                width="100%",
            ),
            rx.upload(
                rx.vstack(
                    rx.box(
                        rx.icon("upload", size=28, color=COLORS["primary"]),
                        width="58px",
                        height="58px",
                        border_radius="14px",
                        background=COLORS["primary_soft"],
                        display="flex",
                        align_items="center",
                        justify_content="center",
                    ),
                    rx.text("Chọn video mẫu", font_weight="800"),
                    rx.text("MP4 hoặc MOV", color=COLORS["muted"], font_size="0.9rem"),
                    spacing="3",
                    align="center",
                    justify="center",
                    min_height="190px",
                    width="100%",
                ),
                id=ADMIN_TEMPLATE_UPLOAD_ID,
                accept={"video/mp4": [".mp4"], "video/quicktime": [".mov"]},
                max_files=1,
                multiple=False,
                on_drop=AnalysisState.upload_admin_template(
                    rx.upload_files(upload_id=ADMIN_TEMPLATE_UPLOAD_ID)
                ),
                border=f"2px dashed {COLORS['border']}",
                border_radius="14px",
                background=COLORS["surface_soft"],
                width="100%",
                cursor="pointer",
                drag_active_style={
                    "border_color": COLORS["primary"],
                    "background": COLORS["primary_soft"],
                },
            ),
            rx.cond(
                AnalysisState.admin_template_error != "",
                rx.box(
                    AnalysisState.admin_template_error,
                    background=COLORS["danger_soft"],
                    color=COLORS["danger"],
                    border_radius="12px",
                    padding="12px 14px",
                    width="100%",
                ),
                rx.fragment(),
            ),
            spacing="4",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def admin_template_list_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Video mẫu hiện có", font_weight="800", font_size="1.08rem"),
            rx.vstack(
                rx.foreach(AnalysisState.template_options, admin_template_item),
                spacing="3",
                width="100%",
                align="start",
            ),
            spacing="4",
            align="start",
        ),
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="18px",
        padding="18px",
        width="100%",
        box_shadow="0 16px 36px rgba(15, 23, 42, 0.06)",
    )


def admin_template_item(template: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.video(
                src=template["public_url"],
                controls=True,
                width="100%",
                height="220px",
                border_radius="12px",
            ),
            rx.hstack(
                rx.vstack(
                    rx.text(template["title"], font_weight="800"),
                    rx.text(template["description"], color=COLORS["muted"], font_size="0.86rem"),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.cond(
                    AnalysisState.selected_template_id == template["id"],
                    badge("Đang dùng", "success"),
                    soft_action_button(
                        "Dùng mẫu này",
                        "check",
                        on_click=AnalysisState.select_template(template["id"]),
                    ),
                ),
                width="100%",
                align="center",
            ),
            spacing="3",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="12px",
        width="100%",
    )
