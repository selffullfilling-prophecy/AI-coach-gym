import tempfile
from pathlib import Path
import shutil

import cv2
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from llm_feedback import get_llm_feedback
from video_processor import compare_angles, get_video_metadata, process_video, recommend_target_frames


APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
TEMPLATE_VIDEO_PATH = PROJECT_DIR / "data" / "templates" / "video_vo_su.mp4"
CACHE_VERSION = "v9"
CACHE_DIR = APP_DIR / "cache" / CACHE_VERSION
TEMPLATE_CACHE_DIR = CACHE_DIR / "template"
TEMPLATE_CSV_PATH = TEMPLATE_CACHE_DIR / f"{TEMPLATE_VIDEO_PATH.stem}_pose.csv"
TEMPLATE_FRAME_MAP_PATH = TEMPLATE_CACHE_DIR / f"{TEMPLATE_VIDEO_PATH.stem}_frames.npy"
PRACTICE_MAX_ANALYSIS_FPS = 12.0
MIN_PRACTICE_ANALYSIS_FRAMES = 240


def setup_page():
    st.set_page_config(page_title="Phan tich Tu the Co the", layout="wide")
    st.markdown(
        """
        <style>
        .main { background-color: #f8f9fa; }
        .stButton>button {
            width: 100%; border-radius: 10px; height: 3em;
            background-color: #007bff; color: white; font-weight: bold;
        }
        .metric-card {
            background-color: white; padding: 15px; border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_csv(csv_path):
    return pd.read_csv(csv_path)


@st.cache_data(show_spinner=False)
def load_frame_map(frame_map_path):
    return np.load(frame_map_path)


@st.cache_data(show_spinner=False)
def get_video_frame_count(video_path):
    cap = cv2.VideoCapture(video_path)
    try:
        if not cap.isOpened():
            raise ValueError(f"Unable to open video: {video_path}")
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if frame_count <= 0:
            raise ValueError(f"Video has no readable frames: {video_path}")
        return frame_count
    finally:
        cap.release()


@st.cache_data(show_spinner=False)
def get_multiple_frames(video_path, indices):
    frames = {}
    unique_indices = tuple(sorted({int(idx) for idx in indices if int(idx) >= 0}))

    cap = cv2.VideoCapture(video_path)
    try:
        if not cap.isOpened():
            return frames

        for idx in unique_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                frames[idx] = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finally:
        cap.release()

    return frames


def calculate_segments(n_frames, n_segments=3):
    size = n_frames // n_segments
    return [(i * size, (i + 1) * size if i < n_segments - 1 else n_frames) for i in range(n_segments)]


def map_resampled_indices_to_source(indices, resampled_length, source_frame_map):
    if resampled_length <= 0 or len(source_frame_map) == 0:
        return []

    if resampled_length == 1 or len(source_frame_map) == 1:
        return [int(source_frame_map[0]) for _ in indices]

    scale = (len(source_frame_map) - 1) / (resampled_length - 1)
    mapped_indices = []
    for idx in indices:
        source_pos = int(round(idx * scale))
        source_pos = min(max(source_pos, 0), len(source_frame_map) - 1)
        mapped_indices.append(int(source_frame_map[source_pos]))
    return mapped_indices


def ensure_template_analysis():
    if not TEMPLATE_VIDEO_PATH.exists():
        raise FileNotFoundError(f"Template video not found: {TEMPLATE_VIDEO_PATH}")

    TEMPLATE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    metadata = get_video_metadata(str(TEMPLATE_VIDEO_PATH))
    target_frames = recommend_target_frames(
        metadata["frame_count"],
        metadata["fps"],
        max_analysis_fps=PRACTICE_MAX_ANALYSIS_FPS,
        min_frames=MIN_PRACTICE_ANALYSIS_FRAMES,
    )

    if not TEMPLATE_CSV_PATH.exists() or not TEMPLATE_FRAME_MAP_PATH.exists():
        process_video(
            str(TEMPLATE_VIDEO_PATH),
            output_video_path=None,
            output_csv_path=str(TEMPLATE_CSV_PATH),
            target_frames=target_frames,
            output_frame_map_path=str(TEMPLATE_FRAME_MAP_PATH),
        )

    template_df = load_csv(str(TEMPLATE_CSV_PATH))
    return {
        "video_path": str(TEMPLATE_VIDEO_PATH),
        "csv_path": str(TEMPLATE_CSV_PATH),
        "frame_map_path": str(TEMPLATE_FRAME_MAP_PATH),
        "frame_count": len(template_df),
    }


def process_practice_video(practice_file, template_frame_count, progress_bar):
    runtime_dir = Path(tempfile.mkdtemp(prefix="taekwondo_practice_"))
    suffix = Path(practice_file.name or "practice.mp4").suffix.lower() or ".mp4"
    video_path = runtime_dir / f"practice{suffix}"
    csv_path = runtime_dir / "pose.csv"
    frame_map_path = runtime_dir / "frames.npy"

    video_bytes = practice_file.getvalue()
    video_path.write_bytes(video_bytes)

    metadata = get_video_metadata(str(video_path))
    source_frame_count = int(metadata["frame_count"])
    recommended_frames = recommend_target_frames(
        source_frame_count,
        metadata["fps"],
        max_analysis_fps=PRACTICE_MAX_ANALYSIS_FPS,
        min_frames=MIN_PRACTICE_ANALYSIS_FRAMES,
    )
    target_frames = min(source_frame_count, template_frame_count, recommended_frames)

    if target_frames <= 0:
        raise ValueError("Uploaded video does not contain readable frames.")

    def update_progress(progress):
        progress_bar.progress(min(max(float(progress), 0.0), 1.0))

    process_video(
        str(video_path),
        output_video_path=None,
        output_csv_path=str(csv_path),
        progress_callback=update_progress,
        target_frames=target_frames,
        output_frame_map_path=str(frame_map_path),
    )

    progress_bar.progress(1.0)

    return {
        "video_path": str(video_path),
        "runtime_dir": str(runtime_dir),
        "csv_path": str(csv_path),
        "frame_map_path": str(frame_map_path),
        "frame_count": target_frames,
    }


def sidebar_info():
    with st.sidebar:
        st.header("Huong dan")
        st.write("1. Video mau co dinh cua vo su da duoc cache san.")
        st.write("2. Tai len video thuc hanh cua ban.")
        st.write("3. Nhan 'Bat dau Phan tich' va doi ket qua.")
        st.divider()
        st.info("Su dung MediaPipe Pose Landmarker Heavy")
        st.divider()
        st.subheader("Cau hinh AI")

        provider = st.selectbox(
            "Nha cung cap LLM:",
            ["OpenRouter", "OpenAI", "Google Gemini", "DeepSeek", "Qwen", "Nvidia"],
            index=0,
        )
        st.session_state["llm_provider"] = provider

        env_file = st.file_uploader(
            "Hoac tai len file .env",
            help="Chua cac dong dang OPENAI_API_KEY=your_key",
        )
        if env_file is not None:
            content = env_file.getvalue().decode("utf-8")
            env_keys = {}
            for line in content.splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    env_keys[key.strip()] = value.strip(' "\'')

            provider_keys = {
                "OpenRouter": ["OPENROUTER_API_KEY"],
                "OpenAI": ["OPENAI_API_KEY"],
                "Google Gemini": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
                "DeepSeek": ["DEEPSEEK_API_KEY"],
                "Qwen": ["QWEN_API_KEY", "DASHSCOPE_API_KEY"],
                "Nvidia": ["NVIDIA_API_KEY"],
            }
            for provider_key in provider_keys.get(provider, []):
                if provider_key in env_keys:
                    if env_keys[provider_key] != st.session_state.get(f"api_key_input_{provider}"):
                        st.session_state[f"api_key_input_{provider}"] = env_keys[provider_key]
                    break

        api_key = st.text_input(
            f"API Key ({provider}):",
            type="password",
            help="Nhap truc tiep hoac lay tu file .env",
            key=f"api_key_input_{provider}",
        )
        st.session_state["api_key"] = api_key or ""

        default_models = {
            "OpenRouter": "openrouter/free",
            "OpenAI": "gpt-4o",
            "Google Gemini": "gemini-1.5-flash",
            "DeepSeek": "deepseek-chat",
            "Qwen": "qwen-plus",
            "Nvidia": "meta/llama-3.1-70b-instruct",
        }

        model = st.text_input(
            "Model ID (tuy chon):",
            value=default_models.get(provider, ""),
            help="De trong de su dung mac dinh",
        )
        st.session_state["llm_model"] = model

        if not api_key:
            st.warning(f"Chua nhap API Key cho {provider}.")


def video_upload_section():
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Video Mau")
        st.success("Dung co dinh, khong can tai len.")
        st.code("data/templates/video_vo_su.mp4")
        if TEMPLATE_VIDEO_PATH.exists():
            st.caption(f"File: {TEMPLATE_VIDEO_PATH.name}")
        else:
            st.error(f"Khong tim thay file mau: {TEMPLATE_VIDEO_PATH}")

    with col2:
        st.subheader("Video Thuc Hien")
        practice_file = st.file_uploader(
            "Tai video thuc hanh",
            type=["mp4", "mov", "avi"],
            key="practice",
        )

    return practice_file


def process_videos_handler(practice_file):
    status_placeholder = st.empty()
    st.session_state["analysis_done"] = False

    try:
        previous_runtime_dir = st.session_state.get("practice_runtime_dir")
        if previous_runtime_dir:
            runtime_path = Path(previous_runtime_dir)
            if runtime_path.exists():
                shutil.rmtree(runtime_path, ignore_errors=True)

        with st.spinner("Dang tai du lieu mau co dinh..."):
            sample_artifacts = ensure_template_analysis()

        status_placeholder.info("Dang phan tich video thuc hanh...")
        progress_bar = st.progress(0.0)
        practice_artifacts = process_practice_video(
            practice_file,
            sample_artifacts["frame_count"],
            progress_bar,
        )

        df_s = load_csv(sample_artifacts["csv_path"])
        df_p = load_csv(practice_artifacts["csv_path"])
        metrics, df_s_res, df_p_res = compare_angles(df_s, df_p)

        st.session_state["analysis_done"] = True
        st.session_state["metrics"] = metrics
        st.session_state["df_s_res"] = df_s_res
        st.session_state["df_p_res"] = df_p_res
        st.session_state["sample_video_path"] = sample_artifacts["video_path"]
        st.session_state["practice_video_path"] = practice_artifacts["video_path"]
        st.session_state["sample_frame_map_path"] = sample_artifacts["frame_map_path"]
        st.session_state["practice_frame_map_path"] = practice_artifacts["frame_map_path"]
        st.session_state["practice_runtime_dir"] = practice_artifacts["runtime_dir"]
        st.session_state.pop("ai_feedback", None)

        status_placeholder.success("Da xu ly xong video thuc hanh.")
    except Exception as exc:
        status_placeholder.error(f"Video processing error: {exc}")


def display_summary_metrics(metrics):
    if not metrics:
        st.warning("Khong trich xuat duoc pose hop le tu video.")
        return

    avg_js = np.mean([value["JS_Distance"] for value in metrics.values()])
    similarity_pct = (1 - avg_js) * 100

    m_col1, _, m_col3 = st.columns(3)
    with m_col1:
        st.info(f"**Chi so JS Trung binh:** {avg_js:.4f}")
    with m_col3:
        st.success(f"**DO TUONG DONG TONG THE: {similarity_pct:.4f}%**")


def display_overall_analysis(df_s_res, df_p_res, metrics):
    if not metrics:
        return

    st.divider()
    st.header("Phan tich Khoanh khac theo Do lech Tong the")
    target_pct = st.slider(
        "Muc do lech muon xem (thap=giong, cao=khac biet nhat):",
        0,
        100,
        50,
        key="overall_slider",
    )

    joint_cols = list(metrics.keys())
    all_diffs = np.array([
        np.abs(df_s_res[column].values - df_p_res[column].values) / 180.0
        for column in joint_cols
    ])
    overall_errors = np.clip(
        np.nan_to_num(np.nanmean(all_diffs, axis=0), nan=0.0), 0, 1.0
    )

    percentile_pos = target_pct / 100.0
    indices = []
    for start, end in calculate_segments(len(overall_errors)):
        seg = overall_errors[start:end]
        sorted_order = np.argsort(seg)
        pick = int(percentile_pos * (len(sorted_order) - 1))
        indices.append(start + int(sorted_order[pick]))

    sample_frame_map = load_frame_map(st.session_state["sample_frame_map_path"])
    practice_frame_map = load_frame_map(st.session_state["practice_frame_map_path"])
    sample_source_indices = map_resampled_indices_to_source(indices, len(df_s_res), sample_frame_map)
    practice_source_indices = map_resampled_indices_to_source(indices, len(df_p_res), practice_frame_map)

    s_frames = get_multiple_frames(st.session_state["sample_video_path"], tuple(sample_source_indices))
    p_frames = get_multiple_frames(st.session_state["practice_video_path"], tuple(practice_source_indices))

    cols = st.columns(3)
    for i, idx in enumerate(indices):
        sample_source_idx = sample_source_indices[i]
        practice_source_idx = practice_source_indices[i]

        with cols[i]:
            st.write(f"**Khoanh khac {i + 1} (Frame dong bo {idx})**")
            st.caption(f"Sai lech tong the: {overall_errors[idx] * 100:.1f}%")
            if sample_source_idx in s_frames:
                st.image(
                    s_frames[sample_source_idx],
                    caption=f"Mau (frame goc {sample_source_idx})",
                    width="stretch",
                )
            if practice_source_idx in p_frames:
                st.image(
                    p_frames[practice_source_idx],
                    caption=f"Thuc hien (frame goc {practice_source_idx})",
                    width="stretch",
                )


def display_joint_analysis(df_s_res, df_p_res, metrics):
    if not metrics:
        return

    st.divider()
    st.header("Bieu do va Phan tich Chi tiet tung Khop")
    angle_to_plot = st.selectbox(
        "Chon goc khop de so sanh:",
        list(metrics.keys()),
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df_s_res["frame"],
            y=df_s_res[angle_to_plot],
            name="Mau",
            line=dict(color="#007bff"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df_p_res["frame"],
            y=df_p_res[angle_to_plot],
            name="Thuc hien",
            line=dict(color="#ff7f0e", dash="dash"),
        )
    )
    fig.update_layout(title=f"Do thi: {angle_to_plot}", hovermode="x unified")
    st.plotly_chart(fig, width="stretch")


def display_ai_feedback(metrics):
    if not metrics:
        return

    st.divider()
    st.header("Nhan xet tu Chuyen gia AI")

    if not st.session_state.get("api_key"):
        st.warning("Vui long nhap API Key o thanh ben de su dung tinh nang nay.")
        return

    avg_js = np.mean([value["JS_Distance"] for value in metrics.values()])
    similarity_pct = (1 - avg_js) * 100

    if st.button("Tao Nhan xet AI"):
        with st.spinner("AI dang phan tich bai tap cua ban..."):
            feedback = get_llm_feedback(
                st.session_state.get("llm_provider", "OpenRouter"),
                st.session_state.get("api_key", ""),
                st.session_state.get("llm_model", ""),
                metrics,
                similarity_pct,
            )
            st.session_state["ai_feedback"] = feedback

    if "ai_feedback" in st.session_state:
        st.markdown(st.session_state["ai_feedback"])


def main():
    setup_page()
    st.title("Ung dung Phan tich va So sanh Tu the")
    st.markdown("He thong tu dong danh gia ky thuat thuc hien dong tac qua video.")

    sidebar_info()
    practice_file = video_upload_section()

    if practice_file and st.button("Bat dau Phan tich"):
        process_videos_handler(practice_file)

    if st.session_state.get("analysis_done"):
        st.divider()

        display_summary_metrics(st.session_state["metrics"])
        display_ai_feedback(st.session_state["metrics"])
        display_overall_analysis(
            st.session_state["df_s_res"],
            st.session_state["df_p_res"],
            st.session_state["metrics"],
        )
        display_joint_analysis(
            st.session_state["df_s_res"],
            st.session_state["df_p_res"],
            st.session_state["metrics"],
        )

        with st.expander("Xem bang thong ke chi tiet tat ca cac khop"):
            summary_df = pd.DataFrame(
                [
                    {"Goc Khop": key, "Do do JS": round(value["JS_Distance"], 4)}
                    for key, value in st.session_state["metrics"].items()
                ]
            )
            st.dataframe(summary_df, width="stretch")
    else:
        st.info("Video mau da co san. Chi can tai video thuc hanh va nhan bat dau.")


if __name__ == "__main__":
    main()
