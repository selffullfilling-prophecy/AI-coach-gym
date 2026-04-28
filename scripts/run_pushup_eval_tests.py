#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from push_up.analysis_service import TEMPLATE_SOURCE, analyze_pushup, prepare_template_cache
from push_up.processor import VideoProcessor


TEST_CASES = [
    ("template_vs_template", TEMPLATE_SOURCE),
    ("hv01_cuoi_dau_thap", ROOT / "data" / "tests" / "hv01_cuoi_dau_thap.mp4"),
    ("hv01_hit_nua_rep", ROOT / "data" / "tests" / "hv01_hit_nua_rep.mp4"),
    ("hv01_khong_gong_bung", ROOT / "data" / "tests" / "hv01_khong_gong_bung.mp4"),
    ("hv01_mong_cao", ROOT / "data" / "tests" / "hv01_mong_cao.mp4"),
    ("hv01_rep_sai_rep_dung", ROOT / "data" / "tests" / "hv01_rep_sai_rep_dung.mp4"),
    ("hv01_tap_dung", ROOT / "data" / "tests" / "hv01_tap_dung.mp4"),
    ("hv02_tap_dung", ROOT / "data" / "tests" / "hv02_tap_dung.mp4"),
    ("vo_teakwondo", ROOT / "data" / "tests" / "vo_teakwondo.mp4"),
]


def _orientation_label(video_path: Path) -> str:
    processor = VideoProcessor()
    needs_flip = processor._detect_orientation(str(video_path))
    return "head-left -> flipped" if needs_flip else "head-right/no-flip"


def main() -> int:
    print(f"[setup] template: {TEMPLATE_SOURCE}")
    prepare_template_cache()

    missing = [path for _, path in TEST_CASES if not path.exists()]
    if missing:
        print("[error] Missing test videos:")
        for path in missing:
            print(f"  - {path}")
        return 1

    for label, video_path in TEST_CASES:
        print("=" * 88)
        print(f"[case] {label}")
        print(f"[compare] template={TEMPLATE_SOURCE.name} vs student={video_path.name}")
        print(f"[orientation] {video_path.name}: {_orientation_label(video_path)}")
        started = time.perf_counter()
        result = analyze_pushup(video_path, save_artifacts=False)
        elapsed = time.perf_counter() - started

        if result.get("error"):
            print(f"[result] ERROR: {result['error']}")
            print(f"[time] {elapsed:.1f}s")
            continue

        print(
            "[result] "
            f"overall={result['overall_score_pct']}%, "
            f"student_reps={result['student_reps']}, "
            f"expert_reps={result['expert_reps']}, "
            f"good_reps={result['good_reps']}, "
            f"serious_reps={result['serious_reps']}"
        )
        print(f"[summary] {result['summary']}")
        print("[rep_details]")
        for rep in result["rep_results"]:
            errors = ", ".join(rep["error_labels"]) if rep["error_labels"] else "none"
            print(
                "  "
                f"rep={rep['rep_num']:02d} "
                f"score={rep['score_pct']:>5}% "
                f"rule={rep['rule_score_pct']:>5}% "
                f"dtw={rep['dtw_score_pct']:>5}% "
                f"status={rep['status']} "
                f"errors={errors}"
            )
        print(f"[time] {elapsed:.1f}s")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
