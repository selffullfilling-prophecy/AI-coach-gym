"""
Debug script: check if 'Phan tich Khoanh khac theo Do lech Tong the' logic works.
Tests two cases:
  1. Mentor vs Student (template vs practice video)
  2. Mentor vs Mentor (template vs itself)
Logs all findings to scripts/debug_overall_analysis.log
"""
import sys
import os
import logging

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import numpy as np
import pandas as pd
from app.exercises.taekwondo.video_processor import compare_angles, get_video_metadata, process_video, recommend_target_frames

# ── Paths ───────────────────────────────────────────────────────────────────
TAEKWONDO_CACHE = os.path.join(BASE, "data", "processed", "taekwondo", "v9")
TEMPLATE_CSV = os.path.join(TAEKWONDO_CACHE, "template", "video_vo_su_pose.csv")
TEMPLATE_FRAME_MAP = os.path.join(TAEKWONDO_CACHE, "template", "video_vo_su_frames.npy")
PRACTICE_VIDEO = os.path.join(BASE, "data", "tests", "video_mon_sinh.mp4")
PRACTICE_CSV = os.path.join(TAEKWONDO_CACHE, "practice_test", "pose.csv")
PRACTICE_FRAME_MAP = os.path.join(TAEKWONDO_CACHE, "practice_test", "frames.npy")
LOG_FILE = os.path.join(os.path.dirname(__file__), "debug_overall_analysis.log")

PRACTICE_MAX_ANALYSIS_FPS = 12.0
MIN_PRACTICE_ANALYSIS_FRAMES = 240

# ── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


def calculate_segments(n_frames, n_segments=3):
    size = n_frames // n_segments
    return [(i * size, (i + 1) * size if i < n_segments - 1 else n_frames) for i in range(n_segments)]


TEMPLATE_VIDEO = os.path.join(BASE, "data", "templates", "video_vo_su.mp4")


def ensure_template_cached():
    """Process template video if not already cached."""
    if os.path.exists(TEMPLATE_CSV) and os.path.exists(TEMPLATE_FRAME_MAP):
        log.info(f"[CACHE HIT] Template already cached: {TEMPLATE_CSV}")
        return

    os.makedirs(os.path.dirname(TEMPLATE_CSV), exist_ok=True)
    metadata = get_video_metadata(TEMPLATE_VIDEO)
    target_frames = recommend_target_frames(
        metadata["frame_count"],
        metadata["fps"],
        max_analysis_fps=PRACTICE_MAX_ANALYSIS_FPS,
        min_frames=MIN_PRACTICE_ANALYSIS_FRAMES,
    )
    log.info(f"[PROCESS] Template video: src={metadata['frame_count']}, target={target_frames}")
    import time
    t0 = time.perf_counter()
    process_video(
        TEMPLATE_VIDEO,
        output_video_path=None,
        output_csv_path=TEMPLATE_CSV,
        target_frames=target_frames,
        output_frame_map_path=TEMPLATE_FRAME_MAP,
    )
    elapsed = time.perf_counter() - t0
    log.info(f"[DONE] Template cached in {elapsed:.1f}s")


def ensure_practice_cached():
    """Process practice video if not already cached."""
    if os.path.exists(PRACTICE_CSV) and os.path.exists(PRACTICE_FRAME_MAP):
        log.info(f"[CACHE HIT] Practice already cached: {PRACTICE_CSV}")
        return

    os.makedirs(os.path.dirname(PRACTICE_CSV), exist_ok=True)

    df_template = pd.read_csv(TEMPLATE_CSV)
    template_frame_count = len(df_template)

    metadata = get_video_metadata(PRACTICE_VIDEO)
    source_frame_count = int(metadata["frame_count"])
    recommended_frames = recommend_target_frames(
        source_frame_count,
        metadata["fps"],
        max_analysis_fps=PRACTICE_MAX_ANALYSIS_FPS,
        min_frames=MIN_PRACTICE_ANALYSIS_FRAMES,
    )
    target_frames = min(source_frame_count, template_frame_count, recommended_frames)

    log.info(f"[PROCESS] Practice video: src={source_frame_count}, recommended={recommended_frames}, "
             f"template={template_frame_count}, target={target_frames}")

    import time
    t0 = time.perf_counter()
    process_video(
        PRACTICE_VIDEO,
        output_video_path=None,
        output_csv_path=PRACTICE_CSV,
        target_frames=target_frames,
        output_frame_map_path=PRACTICE_FRAME_MAP,
    )
    elapsed = time.perf_counter() - t0
    log.info(f"[DONE] Practice cached in {elapsed:.1f}s")


def run_slider_test(label, errors, n_frames):
    """Test slider positions and check if indices change across slider values."""
    segments = calculate_segments(n_frames)
    log.info(f"\n[SEGMENTS] n_frames={n_frames}, segments={segments}")

    log.info(f"\n{'=' * 70}")
    log.info(f"SLIDER TEST: {label}")
    log.info(f"{'=' * 70}")

    all_indices = []
    for target_pct in [5, 10, 15, 20, 25, 30, 40, 50]:
        indices = []
        for start, end in segments:
            seg = errors[start:end]
            best = start + int(np.argmin(np.abs(seg - target_pct / 100.0)))
            indices.append(best)
        all_indices.append(indices)
        log.info(f"  slider={target_pct:2d}% -> indices={indices}, "
                 f"errors={[f'{errors[i]*100:.2f}%' for i in indices]}")

    # Check if each segment changes across slider values
    for seg_i in range(3):
        seg_indices = [row[seg_i] for row in all_indices]
        unique_count = len(set(seg_indices))
        status = "OK" if unique_count > 1 else "STUCK"
        log.info(f"  >> Segment {seg_i+1}: {unique_count} unique indices across 8 slider values [{status}]")

    return all_indices


def run_diagnosis_for_pair(case_name, df_s_csv, df_p_csv):
    """Run full diagnosis for a given sample/practice CSV pair."""
    log.info(f"\n\n{'#' * 70}")
    log.info(f"# CASE: {case_name}")
    log.info(f"{'#' * 70}")

    df_s = pd.read_csv(df_s_csv)
    df_p = pd.read_csv(df_p_csv)
    log.info(f"\n[DATA] Sample CSV: {df_s_csv}")
    log.info(f"[DATA] Practice CSV: {df_p_csv}")
    log.info(f"[DATA] Sample rows: {len(df_s)}, Practice rows: {len(df_p)}")

    metrics, df_s_res, df_p_res = compare_angles(df_s, df_p)
    joint_cols = list(metrics.keys())
    n_frames = len(df_s_res)
    log.info(f"[DATA] After resample: {n_frames} frames, {len(joint_cols)} joints")

    # ── Compute overall_errors (FIXED formula) ──────────────────────────────
    all_diffs = np.array([
        np.abs(df_s_res[col].values - df_p_res[col].values) / 180.0
        for col in joint_cols
    ])
    errors = np.clip(np.nan_to_num(np.nanmean(all_diffs, axis=0), nan=0.0), 0, 1.0)
    nan_count = int(np.sum(np.isnan(np.mean(all_diffs, axis=0))))

    log.info(f"\n[ERRORS] nanmean(|s - p| / 180.0)")
    log.info(f"  min={errors.min():.6f}, max={errors.max():.6f}, "
             f"mean={errors.mean():.6f}, std={errors.std():.6f}")
    log.info(f"  unique values: {len(np.unique(np.round(errors, 6)))}/{n_frames}")
    log.info(f"  pct clipped to 1.0: {np.sum(errors >= 0.999) / n_frames * 100:.1f}%")
    log.info(f"  frames with NaN (before fix): {nan_count}/{n_frames}")

    # ── Slider test ─────────────────────────────────────────────────────────
    run_slider_test(f"{case_name} - FIXED formula", errors, n_frames)


if __name__ == "__main__":
    ensure_template_cached()
    ensure_practice_cached()

    # Case 1: Mentor vs Student
    run_diagnosis_for_pair(
        "MENTOR vs STUDENT",
        TEMPLATE_CSV,
        PRACTICE_CSV,
    )

    # Case 2: Mentor vs Mentor (same video = identical data)
    run_diagnosis_for_pair(
        "MENTOR vs MENTOR",
        TEMPLATE_CSV,
        TEMPLATE_CSV,
    )
