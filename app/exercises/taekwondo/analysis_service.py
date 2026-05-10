from __future__ import annotations

from datetime import datetime
from pathlib import Path
import pickle
from time import perf_counter
import uuid

import cv2
import numpy as np
import pandas as pd

from .coach_feedback import generate_taekwondo_coach_feedback
from .pose_utils import PoseEstimator
from .video_processor import compare_angles, get_video_metadata, process_video, recommend_target_frames


BASE_DIR = Path(__file__).resolve().parents[3]
APP_DIR = Path(__file__).resolve().parent
TEMPLATE_VIDEO_PATH = BASE_DIR / "data" / "templates" / "video_vo_su.mp4"
CACHE_VERSION = "v9"
CACHE_DIR = BASE_DIR / "data" / "processed" / "taekwondo" / CACHE_VERSION
TEMPLATE_CACHE_DIR = CACHE_DIR / "template"
TEMPLATE_CSV_PATH = TEMPLATE_CACHE_DIR / f"{TEMPLATE_VIDEO_PATH.stem}_pose.csv"
TEMPLATE_FRAME_MAP_PATH = TEMPLATE_CACHE_DIR / f"{TEMPLATE_VIDEO_PATH.stem}_frames.npy"
ANALYSIS_DIR = Path("analysis") / "taekwondo"
DEFAULT_TARGET_PCT = 25
STUDENT_MAX_ANALYSIS_FPS = 12.0
MIN_STUDENT_ANALYSIS_FRAMES = 240

TAEKWONDO_COPY = {
    "vi": {
        "missing_video": "Không tìm thấy video học viên: {path}",
        "pose_invalid": "Không trích xuất được dữ liệu pose hợp lệ từ video.",
        "compare_invalid": "Không đủ dữ liệu để so sánh động tác Taekwondo.",
        "no_joint_metrics": "Không có chỉ số khớp để dựng khoảnh khắc so sánh.",
        "moment_label": "Khoảnh khắc {order}",
        "summary_high": "Bài quyền nhìn chung bám khá sát video mẫu.",
        "summary_medium": "Bài tập đã có khung kỹ thuật ổn, nhưng vẫn còn vài pha lệch rõ.",
        "summary_low": "Động tác hiện còn lệch đáng kể so với video mẫu.",
        "focus_joints": "Cần ưu tiên chỉnh các vùng {joints} để giảm độ lệch tổng thể.",
        "focus_general": "Cần ưu tiên giữ nhịp và biên độ ổn định hơn ở toàn bài.",
        "summary_format": "{opening} Độ tương đồng tổng thể hiện là {similarity:.1f}% với JS trung bình {js:.4f}. {focus}",
    },
    "en": {
        "missing_video": "Student video not found: {path}",
        "pose_invalid": "Could not extract valid pose data from the video.",
        "compare_invalid": "Not enough data to compare the Taekwondo movement.",
        "no_joint_metrics": "No joint metrics are available to render comparison moments.",
        "moment_label": "Moment {order}",
        "summary_high": "Overall, the form stays close to the sample video.",
        "summary_medium": "The movement has a solid technical base, but several phases still drift noticeably.",
        "summary_low": "The movement still differs significantly from the sample video.",
        "focus_joints": "Prioritize correcting {joints} to reduce the overall deviation.",
        "focus_general": "Prioritize steadier rhythm and range of motion across the full sequence.",
        "summary_format": "{opening} Overall similarity is {similarity:.1f}% with an average JS distance of {js:.4f}. {focus}",
    },
}


def taekwondo_template_cache_exists() -> bool:
    return TEMPLATE_CSV_PATH.exists() and TEMPLATE_FRAME_MAP_PATH.exists()


def prepare_taekwondo_template_cache(force: bool = False) -> dict:
    if not TEMPLATE_VIDEO_PATH.exists():
        raise FileNotFoundError(f"Template video not found: {TEMPLATE_VIDEO_PATH}")

    TEMPLATE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_existed = taekwondo_template_cache_exists()
    started = perf_counter()
    template_metadata = get_video_metadata(str(TEMPLATE_VIDEO_PATH))
    template_target_frames = recommend_target_frames(
        template_metadata["frame_count"],
        template_metadata["fps"],
        max_analysis_fps=STUDENT_MAX_ANALYSIS_FPS,
        min_frames=MIN_STUDENT_ANALYSIS_FRAMES,
    )

    if force or not cache_existed:
        process_video(
            str(TEMPLATE_VIDEO_PATH),
            output_video_path=None,
            output_csv_path=str(TEMPLATE_CSV_PATH),
            target_frames=template_target_frames,
            output_frame_map_path=str(TEMPLATE_FRAME_MAP_PATH),
        )

    template_df = _load_csv(TEMPLATE_CSV_PATH)
    return {
        "video_path": str(TEMPLATE_VIDEO_PATH),
        "csv_path": str(TEMPLATE_CSV_PATH),
        "frame_map_path": str(TEMPLATE_FRAME_MAP_PATH),
        "frame_count": int(len(template_df)),
        "cache_dir": str(TEMPLATE_CACHE_DIR),
        "cache_ready": True,
        "cache_generated": bool(force or not cache_existed),
        "sampling": {
            "source_frame_count": int(template_metadata["frame_count"]),
            "source_fps": round(float(template_metadata["fps"]), 3),
            "target_frame_count": int(template_target_frames),
            "sampling_enabled": int(template_target_frames) < int(template_metadata["frame_count"]),
            "max_analysis_fps": float(STUDENT_MAX_ANALYSIS_FPS),
            "effective_analysis_fps": round(
                float(template_metadata["fps"]) * float(template_target_frames) / float(template_metadata["frame_count"]),
                3,
            ),
        },
        "prepare_seconds": round(perf_counter() - started, 3),
    }


def analyze_taekwondo(student_video_path: str | Path, upload_root: str | Path, language: str = "vi") -> dict:
    language = _normalize_language(language)
    copy = TAEKWONDO_COPY[language]
    total_started = perf_counter()
    upload_root = Path(upload_root).resolve()
    upload_root.mkdir(parents=True, exist_ok=True)
    student_video_path = Path(student_video_path)
    if not student_video_path.exists():
        return {
            "error": copy["missing_video"].format(path=student_video_path),
            "exercise": "taekwondo",
            "exercise_label": "Taekwondo",
            "language": language,
        }

    cache_started = perf_counter()
    sample_artifacts = prepare_taekwondo_template_cache()
    template_cache_seconds = perf_counter() - cache_started
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    run_rel_dir = ANALYSIS_DIR / run_id
    run_dir = upload_root / run_rel_dir
    run_dir.mkdir(parents=True, exist_ok=True)

    practice_csv_path = run_dir / "practice_pose.csv"
    practice_frame_map_path = run_dir / "practice_frames.npy"

    try:
        student_metadata = get_video_metadata(str(student_video_path))
        student_target_frames = recommend_target_frames(
            student_metadata["frame_count"],
            student_metadata["fps"],
            max_analysis_fps=STUDENT_MAX_ANALYSIS_FPS,
            min_frames=MIN_STUDENT_ANALYSIS_FRAMES,
        )
        student_target_frames = min(int(student_target_frames), int(sample_artifacts["frame_count"]))
        student_sampling = {
            "source_frame_count": int(student_metadata["frame_count"]),
            "source_fps": round(float(student_metadata["fps"]), 3),
            "target_frame_count": int(student_target_frames),
            "sampling_enabled": int(student_target_frames) < int(student_metadata["frame_count"]),
            "max_analysis_fps": float(STUDENT_MAX_ANALYSIS_FPS),
            "effective_analysis_fps": round(
                float(student_metadata["fps"]) * float(student_target_frames) / float(student_metadata["frame_count"]),
                3,
            ),
        }

        student_pose_started = perf_counter()
        process_video(
            str(student_video_path),
            output_video_path=None,
            output_csv_path=str(practice_csv_path),
            target_frames=student_target_frames,
            output_frame_map_path=str(practice_frame_map_path),
        )
        student_pose_seconds = perf_counter() - student_pose_started

        compare_started = perf_counter()
        df_s = _load_csv(sample_artifacts["csv_path"])
        df_p = _load_csv(practice_csv_path)
        if df_s.empty or df_p.empty:
            raise ValueError(copy["pose_invalid"])

        metrics, df_s_res, df_p_res = compare_angles(df_s, df_p)
        if not metrics or df_s_res.empty or df_p_res.empty:
            raise ValueError(copy["compare_invalid"])

        compare_seconds = perf_counter() - compare_started
        avg_js_distance = float(np.mean([item["JS_Distance"] for item in metrics.values()]))
        overall_similarity_pct = float(np.clip((1.0 - avg_js_distance) * 100.0, 0.0, 100.0))
        top_joints = _top_joints(metrics)
        summary = _build_summary(overall_similarity_pct, avg_js_distance, top_joints, language)

        snapshot_path = run_dir / "snapshot.pkl"
        snapshot_payload = {
            "exercise": "taekwondo",
            "exercise_label": "Taekwondo",
            "language": language,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "run_id": run_id,
            "run_dir": str(run_dir),
            "run_rel_dir": run_rel_dir.as_posix(),
            "sample_video_path": sample_artifacts["video_path"],
            "practice_video_path": str(student_video_path),
            "sample_frame_map_path": sample_artifacts["frame_map_path"],
            "practice_frame_map_path": str(practice_frame_map_path),
            "metrics": metrics,
            "df_s_res": df_s_res,
            "df_p_res": df_p_res,
            "avg_js_distance": avg_js_distance,
            "overall_similarity_pct": overall_similarity_pct,
            "summary": summary,
            "top_joints": top_joints,
        }
        with snapshot_path.open("wb") as file:
            pickle.dump(snapshot_payload, file)

        render_started = perf_counter()
        moment_payload = render_taekwondo_moments(
            snapshot_path=snapshot_path,
            upload_root=upload_root,
            target_pct=DEFAULT_TARGET_PCT,
            language=language,
        )
        render_seconds = perf_counter() - render_started
        total_seconds = perf_counter() - total_started

        result = {
            "error": None,
            "exercise": "taekwondo",
            "exercise_label": "Taekwondo",
            "language": language,
            "overall_similarity_pct": round(overall_similarity_pct, 1),
            "avg_js_distance": round(avg_js_distance, 4),
            "summary": summary,
            "top_joints": top_joints,
            "template_pose_frame_count": int(len(df_s)),
            "student_pose_frame_count": int(len(df_p)),
            "template_cache_generated": bool(sample_artifacts.get("cache_generated")),
            "template_sampling": dict(sample_artifacts.get("sampling", {})),
            "student_sampling": student_sampling,
            "timings": {
                "template_cache_seconds": round(template_cache_seconds, 3),
                "student_pose_seconds": round(student_pose_seconds, 3),
                "compare_seconds": round(compare_seconds, 3),
                "render_moments_seconds": round(render_seconds, 3),
                "total_seconds": round(total_seconds, 3),
            },
            "snapshot_relpath": _safe_relative_path(snapshot_path, upload_root),
            "target_pct": DEFAULT_TARGET_PCT,
            "moment_results": moment_payload["moment_results"],
            "artifact_relpaths": _unique_relpaths(
                [
                    _safe_relative_path(practice_csv_path, upload_root),
                    _safe_relative_path(practice_frame_map_path, upload_root),
                    _safe_relative_path(snapshot_path, upload_root),
                    *moment_payload["artifact_relpaths"],
                ]
            ),
        }
        result["coach_feedback"] = generate_taekwondo_coach_feedback(result, language=language)
        return result
    except Exception as exc:
        return {
            "error": str(exc),
            "exercise": "taekwondo",
            "exercise_label": "Taekwondo",
            "language": language,
            "artifact_relpaths": _unique_relpaths(
                [
                    _safe_relative_path(practice_csv_path, upload_root),
                    _safe_relative_path(practice_frame_map_path, upload_root),
                ]
            ),
            "timings": {
                "template_cache_seconds": round(template_cache_seconds, 3),
                "total_seconds": round(perf_counter() - total_started, 3),
            },
        }


def render_taekwondo_moments(
    *,
    snapshot_path: str | Path,
    upload_root: str | Path,
    target_pct: int,
    language: str | None = None,
) -> dict:
    upload_root = Path(upload_root).resolve()
    resolved_snapshot_path = _resolve_snapshot_path(snapshot_path, upload_root)
    snapshot = _load_snapshot(resolved_snapshot_path)
    language = _normalize_language(language or snapshot.get("language") or "vi")
    df_s_res = snapshot["df_s_res"]
    df_p_res = snapshot["df_p_res"]
    metrics = snapshot["metrics"]
    run_dir = Path(snapshot["run_dir"])

    moment_results, artifact_relpaths = _moment_results_for_target(
        df_s_res=df_s_res,
        df_p_res=df_p_res,
        metrics=metrics,
        sample_video_path=Path(snapshot["sample_video_path"]),
        practice_video_path=Path(snapshot["practice_video_path"]),
        sample_frame_map_path=Path(snapshot["sample_frame_map_path"]),
        practice_frame_map_path=Path(snapshot["practice_frame_map_path"]),
        upload_root=upload_root,
        run_dir=run_dir,
        target_pct=target_pct,
        language=language,
    )
    return {
        "target_pct": int(target_pct),
        "moment_results": moment_results,
        "artifact_relpaths": artifact_relpaths,
    }


def _moment_results_for_target(
    *,
    df_s_res: pd.DataFrame,
    df_p_res: pd.DataFrame,
    metrics: dict,
    sample_video_path: Path,
    practice_video_path: Path,
    sample_frame_map_path: Path,
    practice_frame_map_path: Path,
    upload_root: Path,
    run_dir: Path,
    target_pct: int,
    language: str,
) -> tuple[list[dict], list[str]]:
    copy = TAEKWONDO_COPY[_normalize_language(language)]
    joint_cols = list(metrics.keys())
    if not joint_cols:
        raise ValueError(copy["no_joint_metrics"])

    overall_errors = _overall_errors(df_s_res, df_p_res, joint_cols)
    segment_indices = _select_segment_indices(overall_errors, target_pct)
    best_p_indices = _best_practice_matches(df_s_res, df_p_res, joint_cols, segment_indices)

    sample_frame_map = _load_frame_map(sample_frame_map_path)
    practice_frame_map = _load_frame_map(practice_frame_map_path)
    sample_source_indices = map_resampled_indices_to_source(segment_indices, len(df_s_res), sample_frame_map)
    practice_source_indices = map_resampled_indices_to_source(best_p_indices, len(df_p_res), practice_frame_map)

    sample_frames = get_multiple_landmark_frames(sample_video_path, sample_source_indices)
    practice_frames = get_multiple_landmark_frames(practice_video_path, practice_source_indices)

    moment_results: list[dict] = []
    artifact_relpaths: list[str] = []
    target_dir = run_dir / "moments" / f"target_{int(target_pct):02d}"
    target_dir.mkdir(parents=True, exist_ok=True)

    for order, synced_idx in enumerate(segment_indices, start=1):
        sample_source_idx = int(sample_source_indices[order - 1])
        practice_source_idx = int(practice_source_indices[order - 1])

        sample_frame = sample_frames.get(sample_source_idx)
        practice_frame = practice_frames.get(practice_source_idx)
        # Skip this moment gracefully if either frame could not be decoded,
        # so the remaining moments are still returned instead of crashing.
        if sample_frame is None or practice_frame is None:
            continue

        sample_frame_path = target_dir / f"sample_{order}.jpg"
        practice_frame_path = target_dir / f"practice_{order}.jpg"
        _save_rgb_frame(sample_frame, sample_frame_path)
        _save_rgb_frame(practice_frame, practice_frame_path)

        sample_rel = _safe_relative_path(sample_frame_path, upload_root)
        practice_rel = _safe_relative_path(practice_frame_path, upload_root)
        artifact_relpaths.extend([sample_rel, practice_rel])
        moment_results.append(
            {
                "label": copy["moment_label"].format(order=order),
                "synced_frame_idx": int(synced_idx),
                "overall_error_pct": round(float(overall_errors[synced_idx]) * 100.0, 1),
                "sample_source_frame": sample_source_idx,
                "practice_source_frame": practice_source_idx,
                "sample_frame_path": sample_rel,
                "practice_frame_path": practice_rel,
            }
        )

    return moment_results, _unique_relpaths(artifact_relpaths)


def _top_joints(metrics: dict, limit: int = 3) -> list[dict]:
    ranked = sorted(
        (
            {"joint": joint, "js_distance": float(values.get("JS_Distance", 0.0))}
            for joint, values in metrics.items()
        ),
        key=lambda item: item["js_distance"],
        reverse=True,
    )
    return ranked[:limit]


def _build_summary(
    overall_similarity_pct: float,
    avg_js_distance: float,
    top_joints: list[dict],
    language: str = "vi",
) -> str:
    copy = TAEKWONDO_COPY[_normalize_language(language)]
    if overall_similarity_pct >= 85:
        opening = copy["summary_high"]
    elif overall_similarity_pct >= 70:
        opening = copy["summary_medium"]
    else:
        opening = copy["summary_low"]

    if top_joints:
        joint_names = ", ".join(item["joint"] for item in top_joints[:2])
        focus = copy["focus_joints"].format(joints=joint_names)
    else:
        focus = copy["focus_general"]

    return copy["summary_format"].format(
        opening=opening,
        similarity=overall_similarity_pct,
        js=avg_js_distance,
        focus=focus,
    )


def _normalize_language(language: str | None) -> str:
    return "en" if str(language or "").lower().startswith("en") else "vi"


def _overall_errors(df_s_res: pd.DataFrame, df_p_res: pd.DataFrame, joint_cols: list[str]) -> np.ndarray:
    all_diffs = np.array([
        np.abs(df_s_res[col].values - df_p_res[col].values) / 180.0
        for col in joint_cols
    ])
    return np.clip(np.nan_to_num(np.nanmean(all_diffs, axis=0), nan=0.0), 0.0, 1.0)


def _select_segment_indices(overall_errors: np.ndarray, target_pct: int) -> list[int]:
    segments = calculate_segments(len(overall_errors), n_segments=3)
    target_value = float(target_pct) / 100.0
    indices: list[int] = []
    used: set[int] = set()
    for seg_i, (start, end) in enumerate(segments):
        segment = overall_errors[start:end]
        if len(segment) == 0:
            candidate = min(max(start, 0), max(len(overall_errors) - 1, 0))
        else:
            # Sort candidates by closeness to target, then pick the first one
            # that has not already been chosen (guarantees distinct moments).
            candidate = int(start + np.argmin(np.abs(segment - target_value)))
            if candidate in used:
                # Walk outward from the argmin to find the nearest distinct frame.
                order = np.argsort(np.abs(segment - target_value))
                candidate = int(start + order[0])
                for rank in order:
                    alt = int(start + rank)
                    if alt not in used:
                        candidate = alt
                        break
        used.add(candidate)
        indices.append(candidate)
    return indices


def _best_practice_matches(
    df_s_res: pd.DataFrame,
    df_p_res: pd.DataFrame,
    joint_cols: list[str],
    segment_indices: list[int],
) -> list[int]:
    sample_values = df_s_res[joint_cols].to_numpy(dtype=float, copy=False)
    practice_values = df_p_res[joint_cols].to_numpy(dtype=float, copy=False)
    best_indices: list[int] = []

    for sample_idx in segment_indices:
        start_idx = max(0, sample_idx - 250)
        end_idx = min(len(practice_values), sample_idx + 251)
        window = practice_values[start_idx:end_idx]
        if len(window) == 0:
            best_indices.append(int(sample_idx))
            continue
        distances = np.mean(np.abs(window - sample_values[sample_idx]), axis=1)
        best_indices.append(int(start_idx + int(np.argmin(distances))))

    return best_indices


def calculate_segments(n_frames: int, n_segments: int = 3) -> list[tuple[int, int]]:
    if n_frames <= 0:
        return []
    # Use float linspace then convert to avoid int-rounding making duplicate boundaries.
    boundaries = np.linspace(0, n_frames, n_segments + 1)
    segments: list[tuple[int, int]] = []
    for index in range(n_segments):
        start = int(boundaries[index])
        end = int(boundaries[index + 1]) if index < n_segments - 1 else int(n_frames)
        # Clamp to valid range.
        start = min(max(start, 0), n_frames - 1)
        end = max(end, start + 1)  # guarantee at least 1 frame per segment
        end = min(end, n_frames)
        segments.append((start, end))
    return segments


def map_resampled_indices_to_source(
    indices: list[int],
    resampled_length: int,
    source_frame_map: np.ndarray,
) -> list[int]:
    if resampled_length <= 0 or len(source_frame_map) == 0:
        return []
    if resampled_length == 1 or len(source_frame_map) == 1:
        return [int(source_frame_map[0]) for _ in indices]

    scale = (len(source_frame_map) - 1) / (resampled_length - 1)
    mapped_indices: list[int] = []
    for idx in indices:
        source_pos = int(round(int(idx) * scale))
        source_pos = min(max(source_pos, 0), len(source_frame_map) - 1)
        mapped_indices.append(int(source_frame_map[source_pos]))
    return mapped_indices


def get_multiple_frames(video_path: str | Path, indices: list[int]) -> dict[int, np.ndarray]:
    frames: dict[int, np.ndarray] = {}
    unique_indices = sorted({int(idx) for idx in indices if int(idx) >= 0})
    cap = cv2.VideoCapture(str(video_path))
    try:
        if not cap.isOpened():
            return frames
        for idx in unique_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if ok:
                frames[idx] = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finally:
        cap.release()
    return frames


def get_multiple_landmark_frames(video_path: str | Path, indices: list[int]) -> dict[int, np.ndarray]:
    """Extract frames at the given indices with pose-landmark overlay.

    Uses a single IMAGE-mode estimator (stateless, no timestamp ordering
    constraint) reused across all frames for efficiency.
    """
    frames: dict[int, np.ndarray] = {}
    unique_indices = sorted({int(idx) for idx in indices if int(idx) >= 0})
    if not unique_indices:
        return frames

    cap = cv2.VideoCapture(str(video_path))
    estimator = None
    try:
        if not cap.isOpened():
            return frames

        estimator = PoseEstimator(running_mode="IMAGE")
        for idx in unique_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok:
                continue
            try:
                landmarks = estimator.get_landmarks_image(frame)
                processed_frame, _ = estimator.process_frame(frame, landmarks, draw_overlay=True)
                frames[idx] = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            except Exception:
                frames[idx] = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    finally:
        cap.release()
        if estimator is not None:
            estimator.close()

    return frames


def _save_rgb_frame(frame_rgb: np.ndarray, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(destination), frame_bgr)


def _load_csv(csv_path: str | Path) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def _load_frame_map(frame_map_path: str | Path) -> np.ndarray:
    return np.load(frame_map_path)


def _resolve_snapshot_path(snapshot_path: str | Path, upload_root: Path) -> Path:
    snapshot_path = Path(snapshot_path)
    if not snapshot_path.is_absolute():
        snapshot_path = upload_root / snapshot_path
    return snapshot_path


def _load_snapshot(snapshot_path: str | Path) -> dict:
    with Path(snapshot_path).open("rb") as file:
        return pickle.load(file)


def _safe_relative_path(path: str | Path, base: str | Path) -> str:
    path = Path(path)
    base = Path(base)
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _unique_relpaths(paths: list[str]) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()
    for path in paths:
        if path and path not in seen:
            ordered.append(path)
            seen.add(path)
    return ordered
