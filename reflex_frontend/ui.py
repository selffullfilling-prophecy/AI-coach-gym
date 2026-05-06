from __future__ import annotations

import reflex as rx

from reflex_frontend.state import (
    ADMIN_TEMPLATE_UPLOAD_ID,
    TK_UPLOAD_ID,
    UPLOAD_ID,
    AnalysisState,
)


PUSHUP_TEMPLATE_VIDEO_PATH = "/push_up_template.mp4"
TAEKWONDO_TEMPLATE_VIDEO_PATH = "/video_vo_su.mp4"

COLORS = {
    "bg": "#F6F8FB",
    "surface": "#FFFFFF",
    "surface_soft": "#F1F5F9",
    "border": "#E2E8F0",
    "text": "#0F172A",
    "muted": "#64748B",
    "primary": "#16A34A",
    "primary_dark": "#15803D",
    "primary_soft": "#DCFCE7",
    "blue": "#2563EB",
    "blue_soft": "#DBEAFE",
    "warning": "#B45309",
    "warning_soft": "#FEF3C7",
    "danger": "#DC2626",
    "danger_soft": "#FEE2E2",
}


def shell(*children) -> rx.Component:
    return rx.box(
        navbar(),
        rx.box(
            *children,
            max_width="1180px",
            margin="0 auto",
            padding=["24px 16px 40px", "36px 20px 56px"],
            width="100%",
        ),
        footer(),
        min_height="100vh",
        background=(
            "radial-gradient(circle at 12% 0%, rgba(22, 163, 74, 0.09), transparent 34%), "
            "linear-gradient(180deg, #F8FAFC 0%, #F6F8FB 42%, #EEF2F7 100%)"
        ),
        color=COLORS["text"],
    )


def navbar() -> rx.Component:
    link_style = {
        "color": COLORS["muted"],
        "font_weight": "700",
        "text_decoration": "none",
        "white_space": "nowrap",
    }
    return rx.box(
        rx.hstack(
            rx.link(
                rx.hstack(
                    icon_box("activity", "primary"),
                    rx.text("AI Coach Gym", font_weight="800", font_size="1.05rem"),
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
                rx.link("Phân tích", href="/exercises", style=link_style),
                rx.cond(
                    AnalysisState.is_admin,
                    rx.link("Admin", href="/admin/templates", style=link_style),
                    rx.fragment(),
                ),
                spacing="4",
                wrap="wrap",
                align="center",
                justify="end",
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
                        border_radius="12px",
                        height="40px",
                        on_click=AnalysisState.logout,
                    ),
                    spacing="2",
                    align="center",
                    wrap="wrap",
                    justify="end",
                ),
                rx.link(
                    rx.button(
                        rx.icon("log-in", size=16),
                        "Đăng nhập",
                        background=COLORS["primary"],
                        color="white",
                        border_radius="12px",
                        height="42px",
                        font_weight="800",
                        _hover={"background": COLORS["primary_dark"]},
                    ),
                    href="/login",
                ),
            ),
            width="100%",
            align="center",
            spacing="4",
            wrap="wrap",
        ),
        position="sticky",
        top="0",
        z_index="20",
        background="rgba(246, 248, 251, 0.88)",
        backdrop_filter="blur(16px)",
        border_bottom=f"1px solid {COLORS['border']}",
        padding="12px 20px",
    )


def footer() -> rx.Component:
    return rx.box(
        rx.text(
            "AI Coach Gym · Phân tích kỹ thuật hít đất và Taekwondo bằng AI",
            color=COLORS["muted"],
            font_size="0.9rem",
            text_align="center",
        ),
        border_top=f"1px solid {COLORS['border']}",
        padding="22px 16px",
    )


def user_identity() -> rx.Component:
    return rx.hstack(
        icon_box("circle-user-round", "primary_soft"),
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


def icon_box(icon: str, tone: str = "primary") -> rx.Component:
    if tone == "primary":
        bg = COLORS["primary"]
        color = "white"
    elif tone == "blue":
        bg = COLORS["blue_soft"]
        color = COLORS["blue"]
    elif tone == "warning":
        bg = COLORS["warning_soft"]
        color = COLORS["warning"]
    elif tone == "danger":
        bg = COLORS["danger_soft"]
        color = COLORS["danger"]
    else:
        bg = COLORS["primary_soft"]
        color = COLORS["primary_dark"]
    return rx.box(
        rx.icon(icon, size=18, color=color),
        width="38px",
        height="38px",
        border_radius="12px",
        display="flex",
        align_items="center",
        justify_content="center",
        background=bg,
        flex_shrink="0",
    )


def card(*children, **props) -> rx.Component:
    return rx.box(
        *children,
        background=props.pop("background", COLORS["surface"]),
        border=props.pop("border", f"1px solid {COLORS['border']}"),
        border_radius=props.pop("border_radius", "20px"),
        padding=props.pop("padding", "20px"),
        width=props.pop("width", "100%"),
        box_shadow=props.pop("box_shadow", "0 18px 42px rgba(15, 23, 42, 0.07)"),
        **props,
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
        padding="5px 11px",
        font_size="0.78rem",
        font_weight="800",
        line_height="1.2",
        display="inline-flex",
        align_items="center",
        white_space="nowrap",
    )


def primary_button(label: str, icon: str, **props) -> rx.Component:
    height = props.pop("height", "50px")
    return rx.button(
        rx.icon(icon, size=18),
        label,
        background=COLORS["primary"],
        color="white",
        border_radius="13px",
        height=height,
        padding="0 22px",
        font_weight="800",
        box_shadow="0 13px 26px rgba(22, 163, 74, 0.24)",
        _hover={"background": COLORS["primary_dark"]},
        **props,
    )


def secondary_button(label: str, icon: str, **props) -> rx.Component:
    return rx.button(
        rx.icon(icon, size=17),
        label,
        variant="soft",
        color_scheme="gray",
        border_radius="13px",
        height=props.pop("height", "46px"),
        font_weight="800",
        **props,
    )


def soft_action_button(label: str, icon: str, **props) -> rx.Component:
    return rx.button(
        rx.icon(icon, size=17),
        label,
        background=COLORS["blue_soft"],
        color=COLORS["blue"],
        border=f"1px solid {COLORS['blue_soft']}",
        border_radius="12px",
        height=props.pop("height", "42px"),
        font_weight="800",
        _hover={"background": "#BFDBFE"},
        **props,
    )


def page_header(eyebrow: str, title: str, description: str, tone: str = "success") -> rx.Component:
    return rx.vstack(
        badge(eyebrow, tone),
        rx.heading(title, font_size=["2rem", "2.55rem"], line_height="1.12", letter_spacing="0"),
        rx.text(
            description,
            color=COLORS["muted"],
            font_size="1rem",
            line_height="1.7",
            max_width="760px",
        ),
        spacing="3",
        align="start",
        width="100%",
    )


def section_header(title: str, description: str = "") -> rx.Component:
    return rx.vstack(
        rx.heading(title, font_size="1.35rem", line_height="1.2"),
        rx.cond(
            description != "",
            rx.text(description, color=COLORS["muted"], line_height="1.6"),
            rx.fragment(),
        ),
        spacing="2",
        align="start",
        width="100%",
    )


def metric_card(title: str, value, subtitle: str, tone: str = "neutral") -> rx.Component:
    tone_icon = {
        "success": "check",
        "info": "bar-chart-3",
        "warning": "triangle-alert",
        "danger": "circle-alert",
        "neutral": "activity",
    }.get(tone, "activity")
    return card(
        rx.hstack(
            icon_box(tone_icon, tone if tone in {"blue", "warning", "danger"} else "primary_soft"),
            rx.vstack(
                rx.text(title, color=COLORS["muted"], font_size="0.86rem", font_weight="700"),
                rx.heading(value, font_size="1.65rem", line_height="1.15"),
                rx.text(subtitle, color=COLORS["muted"], font_size="0.84rem"),
                spacing="1",
                align="start",
            ),
            spacing="3",
            align="center",
        ),
        padding="16px",
        border_radius="16px",
        box_shadow="0 12px 28px rgba(15, 23, 42, 0.05)",
    )


def empty_state(title: str, description: str, icon: str = "circle-check") -> rx.Component:
    return rx.box(
        rx.vstack(
            icon_box(icon, "primary_soft"),
            rx.text(title, font_weight="800"),
            rx.text(description, color=COLORS["muted"], font_size="0.92rem", text_align="center"),
            spacing="3",
            align="center",
        ),
        background=COLORS["surface_soft"],
        border=f"1px dashed {COLORS['border']}",
        border_radius="16px",
        padding="22px",
        width="100%",
    )


def home_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            rx.grid(
                rx.vstack(
                    badge("AI Fitness Coach", "success"),
                    rx.heading(
                        "AI Coach phân tích video hít đất và Taekwondo",
                        font_size=["2.35rem", "3.55rem"],
                        line_height="1.04",
                        letter_spacing="0",
                        max_width="720px",
                    ),
                    rx.text(
                        "Tải video tập luyện lên để nhận phân tích kỹ thuật bằng tiếng Việt. Hiện hệ thống hỗ trợ chấm rep hít đất và so sánh chuỗi động tác Taekwondo với video mẫu cố định.",
                        color=COLORS["muted"],
                        font_size="1.08rem",
                        line_height="1.75",
                        max_width="680px",
                    ),
                    rx.hstack(
                        rx.link(primary_button("Phân tích video ngay", "arrow-right"), href="/exercises"),
                        rx.link(secondary_button("Xem bài tập", "dumbbell"), href="/exercises"),
                        spacing="3",
                        wrap="wrap",
                        padding_top="8px",
                    ),
                    spacing="5",
                    align="start",
                    justify="center",
                    min_height="480px",
                ),
                hero_visual(),
                columns="repeat(auto-fit, minmax(min(100%, 360px), 1fr))",
                gap="44px",
                align_items="center",
                width="100%",
            ),
            benefits_section(),
            how_it_works_section(),
            demo_result_preview(),
            final_cta(),
            spacing="9",
            align="start",
            width="100%",
        ),
    )


def hero_visual() -> rx.Component:
    return card(
        rx.box(
            rx.image(
                src="/homepage_01.png",
                alt="AI Coach Gym phân tích hít đất",
                width="100%",
                height="100%",
                object_fit="contain",
                object_position="center",
                display="block",
            ),
            width="100%",
            aspect_ratio="2816 / 1536",
            min_height="250px",
            background="#EEF2F7",
            border_radius="16px",
            overflow="hidden",
        ),
        rx.grid(
            metric_chip("82/100", "Điểm kỹ thuật"),
            metric_chip("12 reps", "Đã nhận diện"),
            metric_chip("8 tốt", "Form ổn"),
            columns="repeat(3, minmax(0, 1fr))",
            gap="10px",
            width="100%",
            margin_top="14px",
        ),
        padding="14px",
    )


def metric_chip(value: str, label: str) -> rx.Component:
    return rx.box(
        rx.text(value, font_weight="900", font_size="1.05rem", color=COLORS["text"]),
        rx.text(label, color=COLORS["muted"], font_size="0.78rem"),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="13px",
        padding="10px",
        min_width="0",
    )


def benefits_section() -> rx.Component:
    benefits = [
        ("scan-line", "Phát hiện lỗi kỹ thuật", "Nhận biết các lỗi phổ biến như võng lưng, mông quá cao, chưa hạ đủ sâu."),
        ("bar-chart-3", "Chấm điểm từng rep", "Xem điểm số và trạng thái của từng lần hít đất."),
        ("sparkles", "Chỉ rõ lỗi từng rep", "Mỗi rep đều có ảnh minh họa và mô tả ngắn để thấy rõ lỗi đang xảy ra."),
    ]
    return rx.vstack(
        section_header("Tập đúng hơn sau mỗi video"),
        rx.grid(
            *[info_card(icon, title, text) for icon, title, text in benefits],
            columns="repeat(auto-fit, minmax(min(100%, 260px), 1fr))",
            gap="16px",
            width="100%",
        ),
        spacing="4",
        width="100%",
        align="start",
    )


def info_card(icon: str, title: str, text: str) -> rx.Component:
    return card(
        rx.vstack(
            icon_box(icon, "primary_soft"),
            rx.text(title, font_weight="900", font_size="1.06rem"),
            rx.text(text, color=COLORS["muted"], line_height="1.6", font_size="0.94rem"),
            spacing="3",
            align="start",
        ),
        padding="18px",
        border_radius="18px",
    )


def how_it_works_section() -> rx.Component:
    steps = [
        ("1", "Upload video", "Chọn video hít đất của bạn."),
        ("2", "AI nhận diện tư thế", "Hệ thống đọc chuyển động cơ thể."),
        ("3", "So sánh với video mẫu", "Từng rep được đối chiếu với mẫu chuẩn."),
        ("4", "Nhận kết quả", "Xem điểm, lỗi chính và gợi ý sửa."),
    ]
    return rx.vstack(
        section_header("Cách hoạt động", "Quy trình ngắn gọn, tập trung vào kết quả dễ hiểu."),
        rx.grid(
            *[how_step(number, title, text) for number, title, text in steps],
            columns="repeat(auto-fit, minmax(min(100%, 230px), 1fr))",
            gap="14px",
            width="100%",
        ),
        spacing="4",
        width="100%",
        align="start",
    )


def how_step(number: str, title: str, text: str) -> rx.Component:
    return rx.hstack(
        rx.box(
            number,
            width="34px",
            height="34px",
            border_radius="999px",
            background=COLORS["primary"],
            color="white",
            display="flex",
            align_items="center",
            justify_content="center",
            font_weight="900",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.text(title, font_weight="900"),
            rx.text(text, color=COLORS["muted"], font_size="0.9rem", line_height="1.5"),
            spacing="1",
            align="start",
        ),
        spacing="3",
        align="start",
        background=COLORS["surface"],
        border=f"1px solid {COLORS['border']}",
        border_radius="16px",
        padding="16px",
    )


def demo_result_preview() -> rx.Component:
    return card(
        rx.grid(
            rx.vstack(
                badge("Xem trước kết quả", "info"),
                rx.heading("Dashboard phân tích dễ đọc", font_size="1.65rem", line_height="1.2"),
                rx.text(
                    "Điểm tổng quan, số rep tốt và lỗi chính được đặt ở nơi dễ scan trước khi xem chi tiết từng rep.",
                    color=COLORS["muted"],
                    line_height="1.65",
                ),
                spacing="3",
                align="start",
            ),
            rx.vstack(
                rx.hstack(
                    rx.heading("82/100", font_size="2.45rem", color=COLORS["primary_dark"]),
                    rx.spacer(),
                    badge("Mông quá cao", "warning"),
                    width="100%",
                    align="center",
                ),
                rx.grid(
                    metric_chip("12", "Số rep"),
                    metric_chip("8", "Rep tốt"),
                    metric_chip("1 lỗi chính", "Cần sửa"),
                    columns="repeat(3, minmax(0, 1fr))",
                    gap="10px",
                    width="100%",
                ),
                rx.hstack(
                    timeline_dot("1", "Tốt", "success"),
                    timeline_dot("2", "Cần chú ý", "warning"),
                    timeline_dot("3", "Có lỗi", "danger"),
                    spacing="2",
                    wrap="wrap",
                ),
                spacing="4",
                align="start",
            ),
            columns="repeat(auto-fit, minmax(min(100%, 320px), 1fr))",
            gap="28px",
            width="100%",
            align_items="center",
        ),
    )


def timeline_dot(rep: str, status: str, tone: str) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.text(f"Rep {rep}", font_weight="900", font_size="0.84rem"),
            badge(status, tone),
            spacing="2",
            align="center",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="999px",
        padding="8px 10px",
    )


def final_cta() -> rx.Component:
    return card(
        rx.hstack(
            rx.vstack(
                rx.heading("Sẵn sàng kiểm tra kỹ thuật tập luyện?", font_size="1.55rem"),
                rx.text("Chọn bài tập phù hợp và nhận phân tích bằng tiếng Việt trong vài bước.", color=COLORS["muted"]),
                spacing="2",
                align="start",
            ),
            rx.spacer(),
            rx.link(primary_button("Phân tích video ngay", "arrow-right"), href="/exercises"),
            width="100%",
            align="center",
            wrap="wrap",
        ),
        background="linear-gradient(135deg, #FFFFFF 0%, #ECFDF5 100%)",
    )


def exercises_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            page_header(
                "Bài tập",
                "Chọn bài tập để phân tích",
                "Hiện tại AI Coach Gym hỗ trợ phân tích hít đất và Taekwondo từ video.",
                "info",
            ),
            rx.vstack(
                section_header("Bài tập đang hỗ trợ"),
                rx.grid(
                    rx.foreach(AnalysisState.exercise_options, exercise_list_card),
                    columns="repeat(auto-fit, minmax(min(100%, 280px), 1fr))",
                    gap="18px",
                    width="100%",
                    align_items="stretch",
                ),
                spacing="4",
                width="100%",
                align="start",
            ),
            rx.cond(
                AnalysisState.is_admin,
                rx.vstack(
                    section_header("Công cụ admin", "Thêm bài tập vào danh sách hiển thị cho người dùng."),
                    exercise_quick_add_panel(),
                    spacing="4",
                    width="100%",
                    align="start",
                ),
                rx.fragment(),
            ),
            spacing="8",
            align="start",
            width="100%",
        )
    )


def exercise_list_card(exercise: dict) -> rx.Component:
    body = exercise_card_body(exercise)
    return card(
        rx.cond(
            exercise["is_available"],
            rx.link(body, href=exercise["route"], text_decoration="none", color=COLORS["text"]),
            body,
        ),
        padding="16px",
        border_radius="18px",
        _hover={"transform": "translateY(-2px)", "box_shadow": "0 24px 48px rgba(15, 23, 42, 0.10)"},
        transition="all 160ms ease",
    )


def exercise_card_body(exercise: dict) -> rx.Component:
    return rx.vstack(
        exercise_thumbnail(exercise),
        rx.hstack(
            rx.text(exercise["title"], font_weight="900", font_size="1.16rem"),
            rx.cond(
                exercise["is_available"],
                badge("Đang hỗ trợ", "success"),
                badge("Đang phát triển", "warning"),
            ),
            spacing="2",
            align="center",
            wrap="wrap",
        ),
        rx.text(exercise["description"], color=COLORS["muted"], font_size="0.92rem", line_height="1.55"),
        rx.cond(
            exercise["is_available"],
            primary_button("Phân tích", "arrow-right", width="100%"),
            secondary_button("Sắp hỗ trợ", "clock", width="100%", disabled=True),
        ),
        spacing="4",
        width="100%",
        align="start",
    )


def exercise_thumbnail(exercise: dict) -> rx.Component:
    return rx.box(
        rx.cond(
            exercise["is_available"],
            rx.video(
                src=rx.cond(
                    exercise["slug"] == "taekwondo",
                    TAEKWONDO_TEMPLATE_VIDEO_PATH,
                    PUSHUP_TEMPLATE_VIDEO_PATH,
                ),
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
    return card(
        rx.vstack(
            rx.hstack(
                icon_box("plus", "primary_soft"),
                rx.vstack(
                    rx.text("Thêm bài tập", font_weight="900", font_size="1.08rem"),
                    rx.text(
                        "Bài tập mới sẽ xuất hiện trong catalog ở trạng thái đang phát triển.",
                        color=COLORS["muted"],
                        font_size="0.9rem",
                    ),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                badge("Admin", "success"),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            rx.grid(
                rx.input(
                    placeholder="Tên bài tập",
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
                columns="repeat(auto-fit, minmax(min(100%, 220px), 1fr))",
                gap="12px",
                width="100%",
            ),
            rx.text_area(
                placeholder="Mô tả ngắn",
                value=AnalysisState.admin_exercise_description,
                on_change=AnalysisState.set_admin_exercise_description,
                min_height="86px",
                width="100%",
            ),
            rx.cond(
                AnalysisState.admin_exercise_error != "",
                inline_alert(AnalysisState.admin_exercise_error, "danger"),
                rx.fragment(),
            ),
            rx.hstack(
                rx.spacer(),
                primary_button("Thêm bài tập", "plus", height="44px", on_click=AnalysisState.create_admin_exercise),
                width="100%",
                align="center",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        padding="18px",
    )


def pushup_analysis_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            page_header(
                "Hít đất",
                "Phân tích hít đất",
                "Upload video của bạn để AI Coach nhận diện tư thế, chấm điểm từng rep và chỉ ra lỗi kỹ thuật.",
            ),
            analysis_stepper(),
            rx.grid(
                sample_video_card(),
                upload_video_card(),
                columns="repeat(auto-fit, minmax(min(100%, 340px), 1fr))",
                gap="22px",
                width="100%",
                align_items="stretch",
            ),
            tips_card(),
            action_bar(),
            rx.cond(AnalysisState.is_processing, loading_steps_card(), rx.fragment()),
            rx.cond(AnalysisState.analysis_error != "", error_card(), rx.fragment()),
            rx.cond(AnalysisState.has_results, results_panel(), rx.fragment()),
            spacing="6",
            align="start",
            width="100%",
        )
    )


def taekwondo_analysis_page_content() -> rx.Component:
    return shell(
        rx.vstack(
            page_header(
                "Taekwondo",
                "Phân tích Taekwondo",
                "Dùng video mẫu cố định của võ sư để so sánh tổng thể, chọn các khoảnh khắc lệch nhiều và nhận nhận xét từ coach.",
            ),
            taekwondo_analysis_stepper(),
            rx.grid(
                taekwondo_sample_video_card(),
                taekwondo_upload_video_card(),
                columns="repeat(auto-fit, minmax(min(100%, 340px), 1fr))",
                gap="22px",
                width="100%",
                align_items="stretch",
            ),
            taekwondo_tips_card(),
            taekwondo_action_bar(),
            rx.cond(AnalysisState.tk_is_processing, taekwondo_loading_steps_card(), rx.fragment()),
            rx.cond(AnalysisState.tk_analysis_error != "", taekwondo_error_card(), rx.fragment()),
            rx.cond(AnalysisState.tk_has_results, taekwondo_results_panel(), rx.fragment()),
            spacing="6",
            align="start",
            width="100%",
        )
    )


def taekwondo_analysis_stepper() -> rx.Component:
    return card(
        rx.grid(
            analysis_step(
                "1",
                "Xem mẫu",
                "Video võ sư đã được cố định",
                ~AnalysisState.tk_has_student_video,
                AnalysisState.tk_has_student_video,
            ),
            analysis_step(
                "2",
                "Upload video",
                "Tải video Taekwondo của bạn lên",
                AnalysisState.tk_has_student_video & ~AnalysisState.tk_has_results & ~AnalysisState.tk_is_processing,
                AnalysisState.tk_has_results,
            ),
            analysis_step(
                "3",
                "Nhận kết quả",
                "Xem tổng quan và khoảnh khắc lệch nhiều",
                AnalysisState.tk_is_processing,
                AnalysisState.tk_has_results,
            ),
            columns="repeat(auto-fit, minmax(min(100%, 220px), 1fr))",
            gap="12px",
            width="100%",
        ),
        padding="14px",
        border_radius="18px",
    )


def taekwondo_sample_video_card() -> rx.Component:
    return video_shell(
        "Video mẫu",
        "Võ sư · data/templates/video_vo_su.mp4",
        badge(AnalysisState.tk_template_status, "success"),
        rx.video(
            src=TAEKWONDO_TEMPLATE_VIDEO_PATH,
            controls=True,
            width="100%",
            height="300px",
            border_radius="14px",
            object_fit="cover",
            background=COLORS["surface_soft"],
        ),
        rx.box(
            rx.text(
                "Video mẫu Taekwondo được cố định và xử lý sẵn. Màn hình này không cho thay đổi template.",
                color=COLORS["muted"],
                font_size="0.92rem",
                line_height="1.6",
            ),
            background=COLORS["surface_soft"],
            border=f"1px solid {COLORS['border']}",
            border_radius="13px",
            padding="12px",
            width="100%",
        ),
    )


def taekwondo_upload_video_card() -> rx.Component:
    return video_shell(
        "Video của bạn",
        rx.cond(
            AnalysisState.tk_has_student_video,
            AnalysisState.tk_student_video_name,
            "MP4/MOV · nên quay ngang, thấy rõ toàn thân và toàn bài",
        ),
        rx.cond(AnalysisState.tk_has_student_video, badge("Đã tải lên", "success"), badge("Chưa có video", "neutral")),
        rx.cond(AnalysisState.tk_has_student_video, taekwondo_uploaded_video_preview(), taekwondo_upload_dropzone()),
    )


def taekwondo_upload_dropzone() -> rx.Component:
    return rx.upload(
        rx.vstack(
            rx.box(
                rx.icon("cloud-upload", size=34, color=COLORS["primary"]),
                width="68px",
                height="68px",
                border_radius="18px",
                background=COLORS["primary_soft"],
                display="flex",
                align_items="center",
                justify_content="center",
            ),
            rx.text("Tải video Taekwondo lên", font_weight="900", font_size="1.08rem"),
            rx.text("MP4/MOV · thấy rõ toàn thân và toàn chuỗi động tác", color=COLORS["muted"], font_size="0.92rem"),
            rx.text("Bấm để chọn hoặc kéo thả", color=COLORS["muted"], font_size="0.88rem"),
            spacing="3",
            align="center",
            justify="center",
            min_height="300px",
            width="100%",
            text_align="center",
        ),
        id=TK_UPLOAD_ID,
        accept={"video/mp4": [".mp4"], "video/quicktime": [".mov"]},
        max_files=1,
        multiple=False,
        on_drop=AnalysisState.upload_taekwondo_video(rx.upload_files(upload_id=TK_UPLOAD_ID)),
        border=f"2px dashed {COLORS['border']}",
        border_radius="16px",
        background=COLORS["surface_soft"],
        padding="0",
        width="100%",
        cursor="pointer",
        drag_active_style={"border_color": COLORS["primary"], "background": COLORS["primary_soft"]},
    )


def taekwondo_uploaded_video_preview() -> rx.Component:
    return rx.vstack(
        rx.video(
            src=rx.get_upload_url(AnalysisState.tk_student_video_preview_relpath),
            controls=True,
            width="100%",
            height="300px",
            border_radius="14px",
            object_fit="cover",
            background=COLORS["surface_soft"],
        ),
        rx.hstack(
            rx.icon("shield-check", size=17, color=COLORS["primary"]),
            rx.text(
                "Video chỉ dùng để phân tích trong phiên hiện tại. Kết quả Taekwondo sẽ được tạo từ video bạn vừa tải lên.",
                color=COLORS["muted"],
                font_size="0.9rem",
                line_height="1.45",
            ),
            rx.spacer(),
            soft_action_button("Đổi video", "refresh-cw", on_click=AnalysisState.clear_taekwondo_video),
            width="100%",
            align="center",
            wrap="wrap",
        ),
        spacing="3",
        width="100%",
        align="start",
    )


def taekwondo_tips_card() -> rx.Component:
    tips = [
        ("maximize", "Quay rõ toàn thân"),
        ("camera", "Giữ camera ổn định, ít rung"),
        ("sun", "Đủ sáng để thấy khớp tay chân"),
        ("eye", "Không bị che khuất trong suốt bài"),
        ("repeat", "Thực hiện trọn chuỗi động tác cần so sánh"),
    ]
    return card(
        rx.vstack(
            rx.hstack(icon_box("circle-check", "primary_soft"), rx.text("Lưu ý khi quay video Taekwondo", font_weight="900"), spacing="3", align="center"),
            rx.grid(
                *[tip_item(icon, text) for icon, text in tips],
                columns="repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
                gap="10px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        padding="18px",
        border_radius="18px",
    )


def taekwondo_action_bar() -> rx.Component:
    return card(
        rx.hstack(
            rx.vstack(
                rx.text(taekwondo_action_bar_title(), font_weight="900", font_size="1.08rem"),
                rx.text(taekwondo_action_bar_text(), color=COLORS["muted"], font_size="0.92rem"),
                spacing="1",
                align="start",
            ),
            rx.spacer(),
            rx.cond(
                AnalysisState.is_authenticated,
                primary_button(
                    "Phân tích",
                    "scan-line",
                    on_click=AnalysisState.start_taekwondo_analysis,
                    disabled=AnalysisState.tk_analysis_disabled,
                    loading=AnalysisState.tk_is_processing,
                ),
                rx.link(primary_button("Đăng nhập", "log-in"), href="/login"),
            ),
            width="100%",
            align="center",
            wrap="wrap",
        ),
        padding="18px",
        border_radius="18px",
    )


def taekwondo_action_bar_title():
    return rx.cond(
        AnalysisState.is_authenticated,
        rx.cond(
            AnalysisState.tk_has_student_video,
            "Sẵn sàng phân tích video Taekwondo",
            "Hãy tải video Taekwondo của bạn lên trước",
        ),
        "Đăng nhập để phân tích video của bạn",
    )


def taekwondo_action_bar_text():
    return rx.cond(
        AnalysisState.is_authenticated,
        rx.cond(
            AnalysisState.tk_has_student_video,
            "Hệ thống sẽ so sánh tổng thể với video mẫu cố định, chọn 3 khoảnh khắc lệch nhiều và sinh nhận xét coach.",
            "Nút phân tích sẽ mở sau khi bạn upload video Taekwondo.",
        ),
        "Bạn cần đăng nhập để sử dụng chức năng phân tích.",
    )


def taekwondo_loading_steps_card() -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(icon_box("activity", "blue"), rx.text("Đang phân tích video Taekwondo", font_weight="900", font_size="1.12rem"), spacing="3", align="center"),
            rx.text(AnalysisState.tk_progress_label, color=COLORS["muted"], font_size="0.95rem"),
            rx.progress(value=AnalysisState.tk_progress_value, width="100%"),
            rx.grid(
                taekwondo_loading_step("Kiểm tra video", 12, 0),
                taekwondo_loading_step("Nhận diện tư thế", 36, 12),
                taekwondo_loading_step("So sánh với mẫu", 60, 36),
                taekwondo_loading_step("Chọn khoảnh khắc lệch", 78, 60),
                taekwondo_loading_step("Tạo kết quả", 90, 78),
                columns="repeat(auto-fit, minmax(min(100%, 180px), 1fr))",
                gap="10px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        border=f"1px solid {COLORS['blue_soft']}",
        background="linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%)",
    )


def taekwondo_loading_step(label: str, threshold: int, active_from: int) -> rx.Component:
    done = AnalysisState.tk_progress_value >= threshold
    current = (AnalysisState.tk_progress_value >= active_from) & (AnalysisState.tk_progress_value < threshold)
    return rx.hstack(
        rx.box(
            rx.cond(
                done,
                rx.icon("check", size=14, color="white"),
                rx.cond(
                    current,
                    rx.spinner(size="1"),
                    rx.icon("clock", size=14, color=COLORS["muted"]),
                ),
            ),
            width="26px",
            height="26px",
            border_radius="999px",
            display="flex",
            align_items="center",
            justify_content="center",
            background=rx.cond(done, COLORS["primary"], rx.cond(current, COLORS["blue_soft"], COLORS["surface_soft"])),
            flex_shrink="0",
        ),
        rx.text(label, color=rx.cond(done | current, COLORS["text"], COLORS["muted"]), font_size="0.88rem", font_weight="700"),
        spacing="2",
        align="center",
        background=rx.cond(current, "#EFF6FF", COLORS["surface"]),
        border=rx.cond(current, f"1px solid {COLORS['blue_soft']}", f"1px solid {COLORS['border']}"),
        border_radius="12px",
        padding="9px",
    )


def taekwondo_error_card() -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(icon_box("triangle-alert", "danger"), rx.text("Không thể phân tích video Taekwondo", font_weight="900", font_size="1.12rem"), spacing="3", align="center"),
            rx.text(AnalysisState.tk_analysis_error, color=COLORS["danger"], line_height="1.6"),
            rx.grid(
                tip_item("maximize", "Quay rõ toàn thân"),
                tip_item("sun", "Đủ ánh sáng"),
                tip_item("camera", "Camera ít rung"),
                tip_item("eye", "Toàn bộ động tác không bị che"),
                columns="repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
                gap="10px",
                width="100%",
            ),
            secondary_button("Đổi video", "refresh-cw", on_click=AnalysisState.clear_taekwondo_video),
            spacing="4",
            align="start",
        ),
        border=f"1px solid {COLORS['danger_soft']}",
        background="linear-gradient(135deg, #FFFFFF 0%, #FEF2F2 100%)",
    )


def taekwondo_results_panel() -> rx.Component:
    return rx.vstack(
        taekwondo_result_hero(),
        rx.grid(
            metric_card("Độ tương đồng tổng thể", f"{AnalysisState.tk_overall_similarity_pct}%", "So với video mẫu cố định", "success"),
            metric_card("JS trung bình", AnalysisState.tk_avg_js_distance, "Độ lệch phân phối góc khớp", "info"),
            columns="repeat(auto-fit, minmax(min(100%, 240px), 1fr))",
            gap="14px",
            width="100%",
        ),
        taekwondo_coach_feedback_card(),
        taekwondo_moments_section(),
        spacing="5",
        width="100%",
        align="start",
        padding_top="8px",
    )


def taekwondo_result_hero() -> rx.Component:
    return card(
        rx.vstack(
            badge("Kết quả phân tích", "success"),
            rx.heading(f"{AnalysisState.tk_overall_similarity_pct}%", font_size=["2.6rem", "3.2rem"], color=COLORS["primary_dark"], line_height="1"),
            rx.text(AnalysisState.tk_summary, color=COLORS["muted"], line_height="1.7"),
            rx.hstack(
                secondary_button("Phân tích video khác", "refresh-cw", on_click=AnalysisState.clear_taekwondo_video),
                spacing="3",
                wrap="wrap",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        background="linear-gradient(135deg, #FFFFFF 0%, #ECFDF5 100%)",
    )


def taekwondo_coach_feedback_card() -> rx.Component:
    return card(
        rx.vstack(
            section_header("Coach nhận xét", "Nhận xét này được tạo từ số liệu tổng thể và các khớp lệch nhiều nhất."),
            rx.markdown(
                AnalysisState.tk_coach_feedback,
                width="100%",
                color=COLORS["text"],
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        padding="18px",
    )


def taekwondo_moments_section() -> rx.Component:
    return card(
        rx.box(
            rx.vstack(
                section_header("Phân tích Khoảnh khắc theo Độ lệch Tổng thể", "Chọn mức độ lệch mục tiêu để xem 3 khoảnh khắc đại diện theo từng đoạn của bài."),
                rx.vstack(
                    rx.hstack(
                        rx.text("Mức độ lệch mục tiêu", font_weight="900", font_size="0.94rem"),
                        rx.spacer(),
                        badge(f"{AnalysisState.tk_target_pct}%", "info"),
                        width="100%",
                        align="center",
                    ),
                    rx.slider(
                        key=AnalysisState.tk_snapshot_relpath,
                        default_value=[AnalysisState.tk_target_pct],
                        min=5,
                        max=50,
                        step=1,
                        disabled=AnalysisState.tk_moments_disabled,
                        on_value_commit=AnalysisState.set_taekwondo_target_pct,
                        width="100%",
                    ),
                    rx.cond(
                        AnalysisState.tk_is_loading_moments,
                        rx.text("Đang tải lại các khoảnh khắc theo mức lệch mới...", color=COLORS["muted"], font_size="0.88rem"),
                        rx.fragment(),
                    ),
                    spacing="3",
                    width="100%",
                    align="start",
                ),
                rx.vstack(
                    rx.foreach(AnalysisState.tk_moment_results, taekwondo_moment_item),
                    spacing="4",
                    width="100%",
                    align="start",
                ),
                spacing="4",
                align="start",
                width="100%",
                opacity=rx.cond(AnalysisState.tk_is_loading_moments, "0.42", "1"),
                pointer_events=rx.cond(AnalysisState.tk_is_loading_moments, "none", "auto"),
                transition="opacity 160ms ease",
            ),
            rx.cond(
                AnalysisState.tk_is_loading_moments,
                rx.box(
                    rx.vstack(
                        rx.spinner(size="3"),
                        rx.text("Đang render lại khoảnh khắc...", font_weight="800", color=COLORS["text"]),
                        spacing="3",
                        align="center",
                    ),
                    position="absolute",
                    inset="0",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    background="rgba(255, 255, 255, 0.35)",
                    border_radius="18px",
                    z_index="2",
                ),
                rx.fragment(),
            ),
            position="relative",
            width="100%",
        ),
        padding="18px",
    )


def taekwondo_moment_item(moment: dict) -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(
                rx.text(moment["label"], font_weight="900", font_size="1.02rem"),
                rx.spacer(),
                badge(f"Lệch {moment['overall_error_pct']}%", "warning"),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            rx.text(
                f"Frame đồng bộ {moment['synced_frame_idx']} · Mẫu gốc {moment['sample_source_frame']} · Học viên gốc {moment['practice_source_frame']}",
                color=COLORS["muted"],
                font_size="0.9rem",
            ),
            rx.grid(
                frame_image(f"Mẫu (frame gốc {moment['sample_source_frame']})", moment["sample_frame_path"]),
                frame_image(f"Thực hiện (frame gốc {moment['practice_source_frame']})", moment["practice_frame_path"]),
                columns="repeat(auto-fit, minmax(min(100%, 260px), 1fr))",
                gap="12px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        padding="18px",
        border_radius="18px",
    )


def analysis_stepper() -> rx.Component:
    return card(
        rx.grid(
            analysis_step("1", "Xem mẫu", "Chọn video mẫu chuẩn", ~AnalysisState.has_student_video, AnalysisState.has_student_video),
            analysis_step(
                "2",
                "Upload video",
                "Tải video của bạn lên",
                AnalysisState.has_student_video & ~AnalysisState.has_results & ~AnalysisState.is_processing,
                AnalysisState.has_results,
            ),
            analysis_step(
                "3",
                "Nhận kết quả",
                "Xem điểm và gợi ý sửa",
                AnalysisState.is_processing,
                AnalysisState.has_results,
            ),
            columns="repeat(auto-fit, minmax(min(100%, 220px), 1fr))",
            gap="12px",
            width="100%",
        ),
        padding="14px",
        border_radius="18px",
    )


def analysis_step(number: str, title: str, text: str, active, done) -> rx.Component:
    return rx.hstack(
        rx.box(
            rx.cond(done, rx.icon("check", size=17, color="white"), number),
            width="34px",
            height="34px",
            border_radius="999px",
            background=rx.cond(done, COLORS["primary"], rx.cond(active, COLORS["primary_soft"], COLORS["surface_soft"])),
            color=rx.cond(active, COLORS["primary_dark"], COLORS["muted"]),
            border=rx.cond(active, f"1px solid {COLORS['primary']}", f"1px solid {COLORS['border']}"),
            display="flex",
            align_items="center",
            justify_content="center",
            font_weight="900",
            flex_shrink="0",
        ),
        rx.vstack(
            rx.text(title, font_weight="900", color=rx.cond(active | done, COLORS["text"], COLORS["muted"])),
            rx.text(text, color=COLORS["muted"], font_size="0.84rem"),
            spacing="1",
            align="start",
        ),
        spacing="3",
        align="center",
        background=rx.cond(active, "#F0FDF4", COLORS["surface"]),
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="12px",
    )


def video_shell(title: str, subtitle: str, right=None, *children) -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(
                rx.vstack(
                    rx.text(title, font_weight="900", font_size="1.12rem"),
                    rx.cond(
                        subtitle != "",
                        rx.text(subtitle, color=COLORS["muted"], font_size="0.9rem", line_height="1.5"),
                        rx.fragment(),
                    ),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                right if right is not None else rx.fragment(),
                width="100%",
                align="start",
                wrap="wrap",
            ),
            *children,
            spacing="5",
            align="start",
            height="100%",
        ),
        min_height="420px",
    )


def sample_video_card() -> rx.Component:
    return video_shell(
        "Video mẫu",
        AnalysisState.selected_template_title,
        badge(AnalysisState.template_status, "success"),
        rx.video(
            src=AnalysisState.selected_template_public_url,
            controls=True,
            width="100%",
            height="300px",
            border_radius="14px",
            object_fit="cover",
            background=COLORS["surface_soft"],
        ),
        template_picker(),
    )


def template_picker() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.icon("list-video", size=17, color=COLORS["primary"]),
            rx.text("Chọn video mẫu", font_weight="900", font_size="0.95rem"),
            rx.spacer(),
            rx.cond(
                AnalysisState.is_admin,
                rx.link(soft_action_button("Thêm mẫu", "plus", height="36px"), href="/admin/templates"),
                rx.fragment(),
            ),
            width="100%",
            align="center",
            wrap="wrap",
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
                rx.text(template["title"], font_weight="900", font_size="0.92rem"),
                rx.text(template["description"], color=COLORS["muted"], font_size="0.82rem", line_height="1.45"),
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
            wrap="wrap",
        ),
        background=rx.cond(
            AnalysisState.selected_template_id == template["id"],
            COLORS["primary_soft"],
            COLORS["surface_soft"],
        ),
        border=f"1px solid {COLORS['border']}",
        border_radius="13px",
        padding="10px 12px",
        width="100%",
    )


def upload_video_card() -> rx.Component:
    return video_shell(
        "Video của bạn",
        rx.cond(AnalysisState.has_student_video, AnalysisState.student_video_name, "MP4/MOV · nên quay ngang, rõ toàn thân"),
        rx.cond(AnalysisState.has_student_video, badge("Đã tải lên", "success"), badge("Chưa có video", "neutral")),
        rx.cond(AnalysisState.has_student_video, uploaded_video_preview(), upload_dropzone()),
    )


def upload_dropzone() -> rx.Component:
    return rx.upload(
        rx.vstack(
            rx.box(
                rx.icon("cloud-upload", size=34, color=COLORS["primary"]),
                width="68px",
                height="68px",
                border_radius="18px",
                background=COLORS["primary_soft"],
                display="flex",
                align_items="center",
                justify_content="center",
            ),
            rx.text("Tải video hít đất lên", font_weight="900", font_size="1.08rem"),
            rx.text("MP4/MOV · nên quay ngang, rõ toàn thân", color=COLORS["muted"], font_size="0.92rem"),
            rx.text("Bấm để chọn hoặc kéo thả", color=COLORS["muted"], font_size="0.88rem"),
            spacing="3",
            align="center",
            justify="center",
            min_height="300px",
            width="100%",
            text_align="center",
        ),
        id=UPLOAD_ID,
        accept={"video/mp4": [".mp4"], "video/quicktime": [".mov"]},
        max_files=1,
        multiple=False,
        on_drop=AnalysisState.upload_student_video(rx.upload_files(upload_id=UPLOAD_ID)),
        border=f"2px dashed {COLORS['border']}",
        border_radius="16px",
        background=COLORS["surface_soft"],
        padding="0",
        width="100%",
        cursor="pointer",
        drag_active_style={"border_color": COLORS["primary"], "background": COLORS["primary_soft"]},
    )


def uploaded_video_preview() -> rx.Component:
    return rx.vstack(
        rx.video(
            src=rx.get_upload_url(AnalysisState.student_video_preview_relpath),
            controls=True,
            width="100%",
            height="300px",
            border_radius="14px",
            object_fit="cover",
            background=COLORS["surface_soft"],
        ),
        rx.hstack(
            rx.icon("shield-check", size=17, color=COLORS["primary"]),
            rx.text(
                "Video của bạn chỉ dùng để phân tích trong phiên hiện tại và không được công khai.",
                color=COLORS["muted"],
                font_size="0.9rem",
                line_height="1.45",
            ),
            rx.spacer(),
            soft_action_button("Đổi video", "refresh-cw", on_click=AnalysisState.clear_student_video),
            width="100%",
            align="center",
            wrap="wrap",
        ),
        spacing="3",
        width="100%",
        align="start",
    )


def tips_card() -> rx.Component:
    tips = [
        ("maximize", "Quay rõ toàn thân"),
        ("camera", "Đặt camera ngang thân người"),
        ("sun", "Đủ sáng, ít rung"),
        ("eye", "Không che khuất vai, hông, tay"),
        ("repeat", "Thực hiện 5-10 rep rõ ràng"),
    ]
    return card(
        rx.vstack(
            rx.hstack(icon_box("circle-check", "primary_soft"), rx.text("Lưu ý khi quay video", font_weight="900"), spacing="3", align="center"),
            rx.grid(
                *[tip_item(icon, text) for icon, text in tips],
                columns="repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
                gap="10px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        padding="18px",
        border_radius="18px",
    )


def tip_item(icon: str, text: str) -> rx.Component:
    return rx.hstack(
        rx.icon(icon, size=16, color=COLORS["primary"]),
        rx.text(text, color=COLORS["muted"], font_size="0.9rem", line_height="1.45"),
        spacing="2",
        align="center",
    )


def action_bar() -> rx.Component:
    return card(
        rx.hstack(
            rx.vstack(
                rx.text(action_bar_title(), font_weight="900", font_size="1.08rem"),
                rx.text(action_bar_text(), color=COLORS["muted"], font_size="0.92rem"),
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
            wrap="wrap",
        ),
        padding="18px",
        border_radius="18px",
    )


def action_bar_title():
    return rx.cond(
        AnalysisState.is_authenticated,
        rx.cond(AnalysisState.has_student_video, "Sẵn sàng phân tích video", "Hãy tải video của bạn lên trước"),
        "Đăng nhập để phân tích video của bạn",
    )


def action_bar_text():
    return rx.cond(
        AnalysisState.is_authenticated,
        rx.cond(
            AnalysisState.has_student_video,
            "AI Coach sẽ chấm điểm từng rep và chỉ ra lỗi kỹ thuật chính.",
            "Nút phân tích sẽ mở sau khi bạn upload video.",
        ),
        "Bạn cần đăng nhập để sử dụng chức năng phân tích.",
    )


def loading_steps_card() -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(icon_box("activity", "blue"), rx.text("Đang phân tích video", font_weight="900", font_size="1.12rem"), spacing="3", align="center"),
            rx.text(AnalysisState.progress_label, color=COLORS["muted"], font_size="0.95rem"),
            rx.progress(value=AnalysisState.progress_value, width="100%"),
            rx.grid(
                loading_step("Kiểm tra video", 10, 0),
                loading_step("Nhận diện tư thế", 30, 10),
                loading_step("Tách từng rep", 50, 30),
                loading_step("So sánh với video mẫu", 65, 50),
                loading_step("Tạo kết quả", 86, 65),
                columns="repeat(auto-fit, minmax(min(100%, 180px), 1fr))",
                gap="10px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        border=f"1px solid {COLORS['blue_soft']}",
        background="linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%)",
    )


def loading_step(label: str, threshold: int, active_from: int) -> rx.Component:
    done = AnalysisState.progress_value >= threshold
    current = (AnalysisState.progress_value >= active_from) & (AnalysisState.progress_value < threshold)
    return rx.hstack(
        rx.box(
            rx.cond(
                done,
                rx.icon("check", size=14, color="white"),
                rx.cond(
                    current,
                    rx.spinner(size="1"),
                    rx.icon("clock", size=14, color=COLORS["muted"]),
                ),
            ),
            width="26px",
            height="26px",
            border_radius="999px",
            display="flex",
            align_items="center",
            justify_content="center",
            background=rx.cond(done, COLORS["primary"], rx.cond(current, COLORS["blue_soft"], COLORS["surface_soft"])),
            flex_shrink="0",
        ),
        rx.text(label, color=rx.cond(done | current, COLORS["text"], COLORS["muted"]), font_size="0.88rem", font_weight="700"),
        spacing="2",
        align="center",
        background=rx.cond(current, "#EFF6FF", COLORS["surface"]),
        border=rx.cond(current, f"1px solid {COLORS['blue_soft']}", f"1px solid {COLORS['border']}"),
        border_radius="12px",
        padding="9px",
    )


def error_card() -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(icon_box("triangle-alert", "danger"), rx.text("Không thể phân tích video", font_weight="900", font_size="1.12rem"), spacing="3", align="center"),
            rx.text(AnalysisState.analysis_error, color=COLORS["danger"], line_height="1.6"),
            rx.grid(
                tip_item("maximize", "Quay rõ toàn thân"),
                tip_item("sun", "Đủ ánh sáng"),
                tip_item("camera", "Camera ít rung"),
                tip_item("eye", "Người tập không bị che khuất"),
                columns="repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
                gap="10px",
                width="100%",
            ),
            secondary_button("Đổi video", "refresh-cw", on_click=AnalysisState.clear_student_video),
            spacing="4",
            align="start",
        ),
        border=f"1px solid {COLORS['danger_soft']}",
        background="linear-gradient(135deg, #FFFFFF 0%, #FEF2F2 100%)",
    )


def results_panel() -> rx.Component:
    return rx.vstack(
        result_score_hero(),
        rx.grid(
            metric_card("Số rep", AnalysisState.student_reps, "Đã phát hiện", "info"),
            metric_card("Rep tốt", AnalysisState.good_reps, "Form ổn", "success"),
            metric_card("Cần chú ý", AnalysisState.serious_reps, "Lỗi nặng", "warning"),
            metric_card("Điểm kỹ thuật", f"{AnalysisState.overall_score_pct}/100", "Tổng quan", "success"),
            columns="repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
            gap="14px",
            width="100%",
        ),
        main_errors_section(),
        rep_timeline(),
        rx.vstack(
            section_header("Chi tiết từng rep"),
            rx.foreach(AnalysisState.rep_results, rep_result_item),
            spacing="3",
            width="100%",
            align="start",
        ),
        spacing="5",
        width="100%",
        align="start",
        padding_top="8px",
    )


def result_score_hero() -> rx.Component:
    return card(
        rx.vstack(
            badge("Kết quả phân tích", "success"),
            rx.heading(f"{AnalysisState.overall_score_pct}/100", font_size=["2.6rem", "3.2rem"], color=COLORS["primary_dark"], line_height="1"),
            rx.text(AnalysisState.summary, color=COLORS["muted"], line_height="1.7"),
            rx.hstack(
                secondary_button("Phân tích video khác", "refresh-cw", on_click=AnalysisState.clear_student_video),
                spacing="3",
                wrap="wrap",
            ),
            spacing="4",
            align="start",
            width="100%",
        ),
        background="linear-gradient(135deg, #FFFFFF 0%, #ECFDF5 100%)",
    )


def main_errors_section() -> rx.Component:
    return card(
        rx.vstack(
            section_header("Lỗi cần sửa trước"),
            rx.cond(
                AnalysisState.main_errors,
                rx.grid(
                    rx.foreach(AnalysisState.main_errors, main_error_item),
                    columns="repeat(auto-fit, minmax(min(100%, 260px), 1fr))",
                    gap="12px",
                    width="100%",
                ),
                empty_state("Form đang ổn", "Chưa phát hiện lỗi kỹ thuật nghiêm trọng.", "circle-check"),
            ),
            spacing="4",
            align="start",
        ),
        padding="18px",
    )


def main_error_item(error: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(error["label"], font_weight="900"),
                rx.spacer(),
                severity_badge(error["severity"]),
                width="100%",
                align="center",
            ),
            rx.text(f"{error['count']} lần xuất hiện", color=COLORS["muted"], font_size="0.9rem"),
            rx.box(
                rx.text("Lỗi đang gặp", color=COLORS["muted"], font_size="0.8rem", font_weight="800"),
                rx.text(error.get("detail", error["label"]), color=COLORS["text"], font_size="0.92rem", line_height="1.55"),
                width="100%",
            ),
            rx.box(
                rx.text("Cách sửa", color=COLORS["muted"], font_size="0.8rem", font_weight="800"),
                rx.text(error["guidance"], color=COLORS["text"], font_size="0.92rem", line_height="1.55"),
                width="100%",
            ),
            spacing="2",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="14px",
        width="100%",
    )


def severity_badge(severity) -> rx.Component:
    return rx.match(
        severity,
        ("high", badge(severity, "danger")),
        ("medium", badge(severity, "warning")),
        badge(severity, "neutral"),
    )


def rep_timeline() -> rx.Component:
    return card(
        rx.vstack(
            section_header("Timeline từng rep", "Scan nhanh trạng thái của toàn bộ set."),
            rx.hstack(
                rx.foreach(AnalysisState.rep_results, rep_timeline_item),
                spacing="2",
                wrap="wrap",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        padding="18px",
    )


def rep_timeline_item(rep: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(f"Rep {rep['rep_num']}", font_weight="900", font_size="0.82rem"),
            rx.text(f"{rep['score_pct']}%", font_weight="900", color=COLORS["primary_dark"]),
            status_badge(rep["status"], rep["status_tone"]),
            rx.text(rep["primary_error"], color=COLORS["muted"], font_size="0.76rem", max_width="120px", no_of_lines=2),
            spacing="1",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="14px",
        padding="10px",
        min_width="128px",
    )


def rep_result_item(rep: dict) -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(
                rx.text(f"Rep {rep['rep_num']}", font_weight="900", font_size="1.08rem"),
                status_badge(rep["status"], rep["status_tone"]),
                rx.spacer(),
                rx.heading(f"{rep['score_pct']}%", font_size="1.35rem", color=COLORS["primary_dark"]),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            rx.box(
                rx.text("Lỗi chính", color=COLORS["muted"], font_size="0.82rem", font_weight="800"),
                rx.text(rep["primary_error"], color=COLORS["text"], font_weight="800", margin_top="2px"),
                background=COLORS["surface_soft"],
                border=f"1px solid {COLORS['border']}",
                border_radius="13px",
                padding="12px",
                width="100%",
            ),
            rx.cond(
                rep["student_frame_path"] != "",
                rx.grid(
                    frame_image("Video của bạn", rep["student_frame_path"]),
                    frame_image("Mẫu chuẩn", rep["expert_frame_path"]),
                    columns="repeat(auto-fit, minmax(min(100%, 260px), 1fr))",
                    gap="12px",
                    width="100%",
                ),
                empty_state("Chưa có ảnh minh họa", "Rep này không có frame so sánh được lưu.", "image"),
            ),
            rep_observation_card(rep),
            technical_details(rep),
            spacing="4",
            align="start",
        ),
        padding="18px",
        border_radius="18px",
    )


def rep_observation_card(rep: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Coach nhận xét", font_weight="900", font_size="0.94rem"),
            rx.text(
                rep["rule_feedback"],
                color=COLORS["text"],
                font_size="0.94rem",
                line_height="1.7",
                white_space="pre-line",
            ),
            spacing="2",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="13px",
        padding="13px",
        width="100%",
    )


def technical_details(rep: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text("Chi tiết kỹ thuật", font_weight="900", font_size="0.88rem", color=COLORS["muted"]),
            rx.hstack(
                badge(f"Rule {rep['rule_score_pct']}%", "neutral"),
                badge(f"DTW {rep['dtw_score_pct']}%", "neutral"),
                spacing="2",
                wrap="wrap",
            ),
            spacing="2",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="13px",
        padding="12px",
        width="100%",
    )


def frame_image(title: str, path) -> rx.Component:
    return rx.box(
        rx.text(title, font_weight="800", font_size="0.9rem", margin_bottom="8px"),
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
            height=["240px", "320px"],
            background="#EEF2F7",
            border=f"1px solid {COLORS['border']}",
            border_radius="13px",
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


def login_page_content() -> rx.Component:
    return shell(
        rx.grid(
            rx.vstack(
                page_header(
                    "Tài khoản",
                    "Đăng nhập AI Coach Gym",
                    "Đăng nhập để sử dụng chức năng phân tích video và quản lý phiên làm việc của bạn.",
                    "info",
                ),
                card(
                    rx.vstack(
                        benefit_row("upload", "Upload video tập luyện"),
                        benefit_row("bar-chart-3", "Nhận kết quả phân tích từng rep"),
                        benefit_row("shield-check", "Quản lý quyền admin nếu được cấp"),
                        spacing="3",
                        align="start",
                    ),
                    padding="18px",
                ),
                spacing="5",
                align="start",
            ),
            auth_panel(),
            columns="repeat(auto-fit, minmax(min(100%, 340px), 1fr))",
            gap="32px",
            align_items="start",
        )
    )


def benefit_row(icon: str, text: str) -> rx.Component:
    return rx.hstack(
        icon_box(icon, "primary_soft"),
        rx.text(text, font_weight="800", color=COLORS["text"]),
        spacing="3",
        align="center",
    )


def auth_panel() -> rx.Component:
    return card(
        rx.vstack(
            rx.text("Thông tin đăng nhập", font_weight="900", font_size="1.12rem"),
            rx.input(
                placeholder="Tên đăng nhập",
                value=AnalysisState.auth_username,
                on_change=AnalysisState.set_auth_username,
                height="46px",
                width="100%",
            ),
            rx.input(
                placeholder="Mật khẩu",
                type="password",
                value=AnalysisState.auth_password,
                on_change=AnalysisState.set_auth_password,
                height="46px",
                width="100%",
            ),
            rx.cond(AnalysisState.auth_error != "", inline_alert(AnalysisState.auth_error, "danger"), rx.fragment()),
            rx.hstack(
                primary_button("Đăng nhập", "log-in", on_click=AnalysisState.login),
                secondary_button("Tạo user", "user-plus", on_click=AnalysisState.register_user),
                spacing="3",
                width="100%",
                wrap="wrap",
            ),
            rx.box(
                rx.text(
                    "Tài khoản admin được cấu hình bằng ADMIN_USERNAME và ADMIN_PASSWORD trong .env.",
                    color=COLORS["muted"],
                    font_size="0.88rem",
                    line_height="1.5",
                ),
                background=COLORS["surface_soft"],
                border=f"1px solid {COLORS['border']}",
                border_radius="13px",
                padding="12px",
                width="100%",
            ),
            spacing="4",
            align="start",
        ),
        padding="20px",
    )


def inline_alert(text, tone: str) -> rx.Component:
    bg = COLORS["danger_soft"] if tone == "danger" else COLORS["warning_soft"]
    color = COLORS["danger"] if tone == "danger" else COLORS["warning"]
    return rx.box(
        text,
        background=bg,
        color=color,
        border_radius="13px",
        padding="12px 14px",
        width="100%",
        font_weight="700",
    )


def admin_templates_page_content() -> rx.Component:
    return shell(
        rx.cond(
            AnalysisState.is_admin,
            rx.vstack(
                page_header(
                    "Admin",
                    "Quản lý video mẫu",
                    "Video mẫu dùng để so sánh kỹ thuật hít đất của người dùng.",
                    "success",
                ),
                rx.grid(
                    admin_upload_template_card(),
                    admin_template_list_card(),
                    columns="repeat(auto-fit, minmax(min(100%, 340px), 1fr))",
                    gap="22px",
                    width="100%",
                    align_items="start",
                ),
                spacing="6",
                align="start",
                width="100%",
            ),
            card(
                rx.vstack(
                    icon_box("shield-alert", "warning"),
                    rx.heading("Cần quyền admin", font_size="1.5rem"),
                    rx.text("Đăng nhập bằng tài khoản admin để quản lý video mẫu.", color=COLORS["muted"], text_align="center"),
                    rx.link(primary_button("Đăng nhập", "log-in"), href="/login"),
                    spacing="4",
                    align="center",
                ),
                padding="34px",
            ),
        )
    )


def admin_upload_template_card() -> rx.Component:
    return card(
        rx.vstack(
            rx.hstack(icon_box("upload", "primary_soft"), rx.text("Thêm video mẫu", font_weight="900", font_size="1.12rem"), spacing="3", align="center"),
            rx.input(
                placeholder="Tên video mẫu",
                value=AnalysisState.admin_template_title,
                on_change=AnalysisState.set_admin_template_title,
                height="46px",
                width="100%",
            ),
            rx.text_area(
                placeholder="Mô tả ngắn",
                value=AnalysisState.admin_template_description,
                on_change=AnalysisState.set_admin_template_description,
                min_height="96px",
                width="100%",
            ),
            rx.upload(
                rx.vstack(
                    rx.box(
                        rx.icon("upload", size=30, color=COLORS["primary"]),
                        width="62px",
                        height="62px",
                        border_radius="16px",
                        background=COLORS["primary_soft"],
                        display="flex",
                        align_items="center",
                        justify_content="center",
                    ),
                    rx.text("Chọn video mẫu", font_weight="900"),
                    rx.text("MP4 hoặc MOV", color=COLORS["muted"], font_size="0.9rem"),
                    spacing="3",
                    align="center",
                    justify="center",
                    min_height="200px",
                    width="100%",
                ),
                id=ADMIN_TEMPLATE_UPLOAD_ID,
                accept={"video/mp4": [".mp4"], "video/quicktime": [".mov"]},
                max_files=1,
                multiple=False,
                on_drop=AnalysisState.upload_admin_template(rx.upload_files(upload_id=ADMIN_TEMPLATE_UPLOAD_ID)),
                border=f"2px dashed {COLORS['border']}",
                border_radius="16px",
                background=COLORS["surface_soft"],
                width="100%",
                cursor="pointer",
                drag_active_style={"border_color": COLORS["primary"], "background": COLORS["primary_soft"]},
            ),
            rx.cond(AnalysisState.admin_template_error != "", inline_alert(AnalysisState.admin_template_error, "danger"), rx.fragment()),
            rx.cond(
                AnalysisState.admin_uploading_template,
                rx.hstack(rx.spinner(), rx.text("Đang tải video mẫu...", color=COLORS["muted"]), spacing="2", align="center"),
                rx.fragment(),
            ),
            spacing="4",
            align="start",
        ),
        padding="20px",
    )


def admin_template_list_card() -> rx.Component:
    return card(
        rx.vstack(
            section_header("Video mẫu hiện có"),
            rx.vstack(
                rx.foreach(AnalysisState.template_options, admin_template_item),
                spacing="3",
                width="100%",
                align="start",
            ),
            spacing="4",
            align="start",
        ),
        padding="20px",
    )


def admin_template_item(template: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.video(
                src=template["public_url"],
                controls=True,
                width="100%",
                height="220px",
                border_radius="13px",
                object_fit="cover",
            ),
            rx.hstack(
                rx.vstack(
                    rx.hstack(
                        rx.text(template["title"], font_weight="900"),
                        rx.cond(
                            AnalysisState.selected_template_id == template["id"],
                            badge("Đang dùng", "success"),
                            rx.fragment(),
                        ),
                        spacing="2",
                        align="center",
                        wrap="wrap",
                    ),
                    rx.text(template["description"], color=COLORS["muted"], font_size="0.88rem", line_height="1.5"),
                    rx.text(template["id"], color=COLORS["muted"], font_size="0.78rem"),
                    spacing="1",
                    align="start",
                ),
                rx.spacer(),
                rx.cond(
                    AnalysisState.selected_template_id == template["id"],
                    rx.fragment(),
                    soft_action_button("Dùng", "check", on_click=AnalysisState.select_template(template["id"])),
                ),
                width="100%",
                align="center",
                wrap="wrap",
            ),
            spacing="3",
            align="start",
        ),
        background=COLORS["surface_soft"],
        border=f"1px solid {COLORS['border']}",
        border_radius="15px",
        padding="12px",
        width="100%",
    )
