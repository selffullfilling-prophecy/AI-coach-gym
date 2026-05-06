from __future__ import annotations

import reflex as rx

from reflex_frontend.state import AnalysisState
from reflex_frontend.ui import (
    COLORS,
    admin_templates_page_content,
    exercises_page_content,
    home_page_content,
    login_page_content,
    pushup_analysis_page_content,
    taekwondo_analysis_page_content,
)


def home_page() -> rx.Component:
    return home_page_content()


def exercises_page() -> rx.Component:
    return exercises_page_content()


def login_page() -> rx.Component:
    return login_page_content()


def pushup_page() -> rx.Component:
    return pushup_analysis_page_content()


def taekwondo_page() -> rx.Component:
    return taekwondo_analysis_page_content()


def admin_templates_page() -> rx.Component:
    return admin_templates_page_content()


app = rx.App(
    style={
        "font_family": '"Be Vietnam Pro", Inter, sans-serif',
        "background": COLORS["bg"],
        "color": COLORS["text"],
    },
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap"
    ],
)
app.add_page(home_page, route="/", title="AI Coach Gym", on_load=AnalysisState.load_app_state)
app.add_page(
    exercises_page,
    route="/exercises",
    title="Bài tập | AI Coach Gym",
    on_load=AnalysisState.load_app_state,
)
app.add_page(
    login_page,
    route="/login",
    title="Đăng nhập | AI Coach Gym",
    on_load=AnalysisState.load_app_state,
)
app.add_page(
    pushup_page,
    route="/exercises/pushup",
    title="Hít đất | AI Coach Gym",
    on_load=AnalysisState.load_pushup_page,
)
app.add_page(
    taekwondo_page,
    route="/exercises/taekwondo",
    title="Taekwondo | AI Coach Gym",
    on_load=AnalysisState.load_taekwondo_page,
)
app.add_page(
    admin_templates_page,
    route="/admin/templates",
    title="Admin | AI Coach Gym",
    on_load=AnalysisState.load_app_state,
)
