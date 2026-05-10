#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
import time


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.exercises.taekwondo.analysis_service import (
    CACHE_DIR,
    CACHE_VERSION,
    TEMPLATE_CACHE_DIR,
    analyze_taekwondo,
    prepare_taekwondo_template_cache,
    taekwondo_template_cache_exists,
)


DEFAULT_VIDEO = ROOT / "data" / "tests" / "video_mon_sinh.mp4"
DEFAULT_OUTPUT_DIR = ROOT / "analysis_artifacts" / "taekwondo"
FALLBACK_OUTPUT_DIR = ROOT / "analysis_artifacts" / "taekwondo_perf_check"


def configure_console_output() -> None:
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None:
            continue
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except ValueError:
                pass


def parse_args() -> argparse.Namespace:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    parser = argparse.ArgumentParser(
        description="Run taekwondo analysis for one student video and write timing logs to analysis_artifacts/taekwondo.",
    )
    parser.add_argument(
        "--video",
        type=Path,
        default=DEFAULT_VIDEO,
        help="Student video to analyze. Default: data/tests/video_mon_sinh.mp4",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR / f"taekwondo_test_{timestamp}.json",
        help="JSON log file to write. Default: analysis_artifacts/taekwondo/taekwondo_test_<timestamp>.json",
    )
    parser.add_argument(
        "--upload-root",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Root directory where taekwondo artifacts are written.",
    )
    parser.add_argument(
        "--force-template-cache",
        action="store_true",
        help="Regenerate the taekwondo template cache before running the student analysis.",
    )
    return parser.parse_args()


def project_relative_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def ensure_writable_directory(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    probe_path = directory / ".write_probe"
    probe_path.write_text("ok", encoding="utf-8")
    probe_path.unlink()
    return directory


def main() -> int:
    configure_console_output()
    args = parse_args()

    video_path = (ROOT / args.video).resolve() if not args.video.is_absolute() else args.video.resolve()
    output_path = (ROOT / args.output).resolve() if not args.output.is_absolute() else args.output.resolve()
    upload_root = (ROOT / args.upload_root).resolve() if not args.upload_root.is_absolute() else args.upload_root.resolve()

    if not video_path.exists():
        print(f"[error] Student video not found: {video_path}")
        return 1

    fallback_used = False
    try:
        ensure_writable_directory(output_path.parent)
        ensure_writable_directory(upload_root)
    except OSError:
        fallback_used = True
        upload_root = ensure_writable_directory(FALLBACK_OUTPUT_DIR)
        output_path = upload_root / output_path.name

    print(f"[setup] student_video={video_path}")
    print(f"[setup] upload_root={upload_root}")
    print(f"[setup] log_output={output_path}")
    print(f"[setup] template_cache_dir={TEMPLATE_CACHE_DIR}")
    print(f"[setup] cache_version={CACHE_VERSION}")
    print(f"[setup] template_cache_exists_before={taekwondo_template_cache_exists()}")
    if fallback_used:
        print(f"[setup] fallback_output_dir={FALLBACK_OUTPUT_DIR}")

    if args.force_template_cache:
        cache_info = prepare_taekwondo_template_cache(force=True)
        print(
            "[template] "
            f"source_frames={cache_info.get('sampling', {}).get('source_frame_count')} "
            f"target_frames={cache_info.get('sampling', {}).get('target_frame_count')} "
            f"effective_fps={cache_info.get('sampling', {}).get('effective_analysis_fps')}"
        )

    started = time.perf_counter()
    result = analyze_taekwondo(video_path, upload_root)
    elapsed_seconds = time.perf_counter() - started

    payload = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "student_video_path": project_relative_path(video_path),
        "upload_root": project_relative_path(upload_root),
        "template_cache_dir": project_relative_path(CACHE_DIR),
        "template_cache_exists_before": taekwondo_template_cache_exists(),
        "elapsed_seconds": round(elapsed_seconds, 3),
        "ok": not bool(result.get("error")),
        "result": result,
    }

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)

    if result.get("error"):
        print(f"[result] ERROR: {result['error']}")
    else:
        template_sampling = result.get("template_sampling", {})
        sampling = result.get("student_sampling", {})
        timings = result.get("timings", {})
        print(
            "[template] "
            f"source_frames={template_sampling.get('source_frame_count')} "
            f"target_frames={template_sampling.get('target_frame_count')} "
            f"effective_fps={template_sampling.get('effective_analysis_fps')}"
        )
        print(
            "[result] "
            f"overall_similarity={result.get('overall_similarity_pct')}% "
            f"student_frames={result.get('student_pose_frame_count')} "
            f"template_frames={result.get('template_pose_frame_count')}"
        )
        print(
            "[sampling] "
            f"enabled={sampling.get('sampling_enabled')} "
            f"source_frames={sampling.get('source_frame_count')} "
            f"target_frames={sampling.get('target_frame_count')} "
            f"effective_fps={sampling.get('effective_analysis_fps')}"
        )
        print(
            "[timings] "
            f"template_cache={timings.get('template_cache_seconds')}s "
            f"student_pose={timings.get('student_pose_seconds')}s "
            f"compare={timings.get('compare_seconds')}s "
            f"render_moments={timings.get('render_moments_seconds')}s "
            f"total={timings.get('total_seconds')}s"
        )

    print(f"[done] wrote {output_path}")
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
