"""
Benchmark MediaPipe Pose Landmarker models: Lite, Full, Heavy.
Downloads missing models, processes both template and practice videos,
compares timing, accuracy (JS distance), and slider behavior.
"""
import sys
import os
import time
import urllib.request
import logging

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import numpy as np
import pandas as pd
from app.exercises.taekwondo.video_processor import compare_angles, get_video_metadata, process_video, recommend_target_frames

TAEKWONDO_DIR = os.path.join(BASE, "app", "exercises", "taekwondo")
TEMPLATE_VIDEO = os.path.join(BASE, "data", "templates", "video_vo_su.mp4")
PRACTICE_VIDEO = os.path.join(BASE, "data", "tests", "video_mon_sinh.mp4")
BENCHMARK_DIR = os.path.join(BASE, "data", "processed", "taekwondo", "benchmark")
LOG_FILE = os.path.join(os.path.dirname(__file__), "benchmark_models.log")

PRACTICE_MAX_ANALYSIS_FPS = 12.0
MIN_PRACTICE_ANALYSIS_FRAMES = 240

MODELS = {
    "lite": {
        "url": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
        "filename": "pose_landmarker_lite.task",
    },
    "full": {
        "url": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task",
        "filename": "pose_landmarker_full.task",
    },
    "heavy": {
        "url": None,  # Already present as pose_landmarker.task
        "filename": "pose_landmarker.task",
    },
}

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


def download_model(model_name):
    """Download model if not present, return path."""
    info = MODELS[model_name]
    model_path = os.path.join(TAEKWONDO_DIR, info["filename"])

    if os.path.exists(model_path):
        size_mb = os.path.getsize(model_path) / (1024 * 1024)
        log.info(f"  [{model_name}] Already exists: {info['filename']} ({size_mb:.1f} MB)")
        return model_path

    if info["url"] is None:
        log.info(f"  [{model_name}] No URL, expected at: {model_path}")
        return model_path

    log.info(f"  [{model_name}] Downloading {info['filename']}...")
    urllib.request.urlretrieve(info["url"], model_path)
    size_mb = os.path.getsize(model_path) / (1024 * 1024)
    log.info(f"  [{model_name}] Downloaded: {size_mb:.1f} MB")
    return model_path


def process_with_model(model_name, model_path, video_path, output_prefix):
    """Process a video with specific model, return (csv_path, frame_map_path, elapsed)."""
    out_dir = os.path.join(BENCHMARK_DIR, model_name)
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, f"{output_prefix}_pose.csv")
    frame_map_path = os.path.join(out_dir, f"{output_prefix}_frames.npy")

    metadata = get_video_metadata(video_path)
    target_frames = recommend_target_frames(
        metadata["frame_count"],
        metadata["fps"],
        max_analysis_fps=PRACTICE_MAX_ANALYSIS_FPS,
        min_frames=MIN_PRACTICE_ANALYSIS_FRAMES,
    )

    t0 = time.perf_counter()
    process_video(
        video_path,
        output_video_path=None,
        output_csv_path=csv_path,
        target_frames=target_frames,
        output_frame_map_path=frame_map_path,
        model_path=model_path,
    )
    elapsed = time.perf_counter() - t0

    return csv_path, frame_map_path, elapsed, target_frames


def run_slider_test(errors, n_frames):
    """Return dict of slider_pct -> indices."""
    segments = calculate_segments(n_frames)
    results = {}
    for target_pct in [5, 10, 15, 20, 25, 30, 40, 50]:
        indices = []
        for start, end in segments:
            seg = errors[start:end]
            indices.append(start + int(np.argmin(np.abs(seg - target_pct / 100.0))))
        results[target_pct] = indices
    return results


def analyze_pair(template_csv, practice_csv):
    """Compare template vs practice, return metrics."""
    df_s = pd.read_csv(template_csv)
    df_p = pd.read_csv(practice_csv)
    metrics, df_s_res, df_p_res = compare_angles(df_s, df_p)
    joint_cols = list(metrics.keys())
    n_frames = len(df_s_res)

    all_diffs = np.array([
        np.abs(df_s_res[col].values - df_p_res[col].values) / 180.0
        for col in joint_cols
    ])
    overall_errors = np.clip(np.nan_to_num(np.nanmean(all_diffs, axis=0), nan=0.0), 0, 1.0)

    avg_js = np.mean([v["JS_Distance"] for v in metrics.values()])
    similarity_pct = (1 - avg_js) * 100

    slider_results = run_slider_test(overall_errors, n_frames)

    # Count segments that change across slider values
    ok_segments = 0
    for seg_i in range(3):
        seg_indices = [slider_results[pct][seg_i] for pct in slider_results]
        if len(set(seg_indices)) > 1:
            ok_segments += 1

    return {
        "n_frames": n_frames,
        "avg_js": avg_js,
        "similarity_pct": similarity_pct,
        "error_min": overall_errors.min(),
        "error_max": overall_errors.max(),
        "error_mean": overall_errors.mean(),
        "error_std": overall_errors.std(),
        "slider_results": slider_results,
        "ok_segments": ok_segments,
    }


def main():
    log.info("=" * 70)
    log.info("BENCHMARK: MediaPipe Pose Landmarker Models (Lite / Full / Heavy)")
    log.info("=" * 70)

    # Download models
    log.info("\n[MODELS] Checking/downloading...")
    model_paths = {}
    for name in ["lite", "full", "heavy"]:
        model_paths[name] = download_model(name)

    results = {}

    for model_name in ["lite", "full", "heavy"]:
        log.info(f"\n{'#' * 70}")
        log.info(f"# MODEL: {model_name.upper()}")
        log.info(f"{'#' * 70}")

        model_path = model_paths[model_name]
        if not os.path.exists(model_path):
            log.info(f"  SKIP: model file not found at {model_path}")
            continue

        # Process template
        log.info(f"\n  Processing template video...")
        t_csv, t_fmap, t_time, t_frames = process_with_model(
            model_name, model_path, TEMPLATE_VIDEO, "template"
        )
        log.info(f"  Template: {t_frames} frames in {t_time:.1f}s ({t_frames/t_time:.1f} fps)")

        # Process practice
        log.info(f"  Processing practice video...")
        p_csv, p_fmap, p_time, p_frames = process_with_model(
            model_name, model_path, PRACTICE_VIDEO, "practice"
        )
        log.info(f"  Practice: {p_frames} frames in {p_time:.1f}s ({p_frames/p_time:.1f} fps)")

        # Analyze
        log.info(f"  Analyzing...")
        analysis = analyze_pair(t_csv, p_csv)

        results[model_name] = {
            "template_time": t_time,
            "practice_time": p_time,
            "total_time": t_time + p_time,
            "template_fps": t_frames / t_time,
            "practice_fps": p_frames / p_time,
            **analysis,
        }

        log.info(f"  JS Distance: {analysis['avg_js']:.4f}")
        log.info(f"  Similarity:  {analysis['similarity_pct']:.1f}%")
        log.info(f"  Error range: {analysis['error_min']*100:.1f}% - {analysis['error_max']*100:.1f}%")
        log.info(f"  Slider OK segments: {analysis['ok_segments']}/3")

        for pct in [5, 15, 25, 50]:
            idx = analysis['slider_results'][pct]
            log.info(f"  slider={pct:2d}% -> indices={idx}")

    # Summary table
    log.info(f"\n\n{'=' * 70}")
    log.info("SUMMARY COMPARISON")
    log.info(f"{'=' * 70}")
    log.info(f"{'Model':<8} {'Template(s)':<12} {'Practice(s)':<12} {'Total(s)':<10} "
             f"{'FPS':<8} {'JS Dist':<10} {'Sim%':<8} {'Slider':<8}")
    log.info("-" * 76)

    for name in ["lite", "full", "heavy"]:
        if name not in results:
            continue
        r = results[name]
        log.info(
            f"{name:<8} {r['template_time']:<12.1f} {r['practice_time']:<12.1f} "
            f"{r['total_time']:<10.1f} {r['practice_fps']:<8.1f} "
            f"{r['avg_js']:<10.4f} {r['similarity_pct']:<8.1f} "
            f"{r['ok_segments']}/3"
        )

    # Recommendation
    if results:
        log.info(f"\n{'─' * 70}")
        log.info("RECOMMENDATION")
        log.info(f"{'─' * 70}")

        heavy_js = results.get("heavy", {}).get("avg_js", 0)
        for name in ["lite", "full", "heavy"]:
            if name not in results:
                continue
            r = results[name]
            js_diff = abs(r["avg_js"] - heavy_js) if heavy_js else 0
            speedup = results.get("heavy", {}).get("total_time", 1) / max(r["total_time"], 0.1)
            log.info(f"  {name}: {speedup:.2f}x speed vs heavy, JS diff from heavy: {js_diff:.4f}")

    log.info(f"\n[LOG SAVED] {LOG_FILE}")


if __name__ == "__main__":
    main()
