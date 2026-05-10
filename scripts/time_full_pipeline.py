"""Time the full pipeline: template + practice processing with Full model."""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "taekwondo"))

from video_processor import get_video_metadata, process_video, recommend_target_frames
from pose_utils import PoseEstimator
from pathlib import Path

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(BASE, "data", "templates", "video_vo_su.mp4")
PRACTICE = os.path.join(BASE, "data", "tests", "video_mon_sinh.mp4")
CACHE = os.path.join(BASE, "taekwondo", "cache", "v9")

# Verify model
print(f"Default model: pose_landmarker_full.task")

# Template
meta = get_video_metadata(TEMPLATE)
target = recommend_target_frames(meta["frame_count"], meta["fps"], max_analysis_fps=12.0, min_frames=240)
print(f"Template: {meta['frame_count']} frames -> target={target}, res={meta['width']}x{meta['height']}")

os.makedirs(os.path.join(CACHE, "template"), exist_ok=True)
t0 = time.perf_counter()
process_video(
    TEMPLATE, None,
    os.path.join(CACHE, "template", "video_vo_su_pose.csv"),
    target_frames=target,
    output_frame_map_path=os.path.join(CACHE, "template", "video_vo_su_frames.npy"),
)
t1 = time.perf_counter()
print(f"Template done: {t1-t0:.1f}s ({target/(t1-t0):.1f} fps)")

# Practice
meta2 = get_video_metadata(PRACTICE)
target2 = recommend_target_frames(meta2["frame_count"], meta2["fps"], max_analysis_fps=12.0, min_frames=240)
target2 = min(target2, target)
print(f"Practice: {meta2['frame_count']} frames -> target={target2}, res={meta2['width']}x{meta2['height']}")

os.makedirs(os.path.join(CACHE, "practice_test"), exist_ok=True)
t2 = time.perf_counter()
process_video(
    PRACTICE, None,
    os.path.join(CACHE, "practice_test", "pose.csv"),
    target_frames=target2,
    output_frame_map_path=os.path.join(CACHE, "practice_test", "frames.npy"),
)
t3 = time.perf_counter()
print(f"Practice done: {t3-t2:.1f}s ({target2/(t3-t2):.1f} fps)")

print(f"\nTOTAL: {t3-t0:.1f}s")
print(f"(First run includes template. Subsequent runs with cache: ~{t3-t2:.1f}s)")
