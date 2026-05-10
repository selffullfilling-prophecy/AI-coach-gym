from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from scipy.spatial import distance

try:
    from .pose_utils import PoseEstimator
except ImportError:
    from pose_utils import PoseEstimator


def get_video_metadata(video_path):
    cap = cv2.VideoCapture(video_path)
    try:
        if not cap.isOpened():
            raise ValueError(f"Unable to open video: {video_path}")

        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if frame_count <= 0:
            raise ValueError(f"Video has no readable frames: {video_path}")

        fps = float(cap.get(cv2.CAP_PROP_FPS))
        if fps <= 0:
            fps = 30.0

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if width <= 0 or height <= 0:
            raise ValueError(f"Video dimensions are invalid: {video_path}")

        return {
            "frame_count": frame_count,
            "fps": fps,
            "width": width,
            "height": height,
        }
    finally:
        cap.release()


def recommend_target_frames(
    source_total_frames,
    fps,
    *,
    max_analysis_fps=12.0,
    min_frames=240,
):
    if source_total_frames <= 0:
        return 0
    if fps <= 0 or max_analysis_fps <= 0 or fps <= max_analysis_fps:
        return int(source_total_frames)

    duration_seconds = float(source_total_frames) / float(fps)
    target_frames = int(round(duration_seconds * float(max_analysis_fps)))
    target_frames = max(int(min_frames), target_frames)
    return min(int(source_total_frames), target_frames)


def _resize_frame(frame, max_dim):
    """Resize frame so the longest side <= max_dim, preserving aspect ratio."""
    h, w = frame.shape[:2]
    if max(h, w) <= max_dim:
        return frame
    scale = max_dim / max(h, w)
    return cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)


def process_video(
    video_path,
    output_video_path,
    output_csv_path,
    progress_callback=None,
    target_frames=None,
    output_frame_map_path=None,
    max_frame_dim=480,
    model_path=None,
):
    estimator = PoseEstimator(model_path=model_path)
    cap = cv2.VideoCapture(video_path)
    out = None

    try:
        metadata = get_video_metadata(video_path)
        source_total_frames = int(metadata["frame_count"])
        fps = float(metadata["fps"])
        width = int(metadata["width"])
        height = int(metadata["height"])

        if target_frames and target_frames > 0:
            frame_indices = np.linspace(0, source_total_frames - 1, target_frames, dtype=int)
        else:
            frame_indices = np.arange(source_total_frames, dtype=int)
        total_to_process = int(len(frame_indices))

        sequential_read = len(frame_indices) > 0 and np.all(frame_indices[1:] >= frame_indices[:-1])

        if output_video_path:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
            if not out.isOpened():
                raise ValueError(f"Unable to create output video: {output_video_path}")

        all_data = []
        progress_interval = max(total_to_process // 50, 1)

        if sequential_read:
            selected_idx = 0
            current_frame_idx = 0

            while selected_idx < len(frame_indices):
                target_frame_idx = int(frame_indices[selected_idx])
                while current_frame_idx < target_frame_idx:
                    if not cap.grab():
                        current_frame_idx = source_total_frames
                        break
                    current_frame_idx += 1

                if current_frame_idx != target_frame_idx:
                    break

                ret, frame = cap.read()
                if not ret:
                    break

                pose_frame = _resize_frame(frame, max_frame_dim) if max_frame_dim else frame
                timestamp_ms = int(1000 * current_frame_idx / fps)
                landmarks = estimator.get_landmarks(pose_frame, timestamp_ms)
                processed_frame, angles = estimator.process_frame(
                    pose_frame,
                    landmarks,
                    draw_overlay=out is not None,
                )

                while selected_idx < len(frame_indices) and int(frame_indices[selected_idx]) == current_frame_idx:
                    data_row = {"frame": selected_idx}
                    data_row.update(angles)
                    all_data.append(data_row)

                    if out is not None:
                        out.write(processed_frame)

                    if progress_callback and (
                        (selected_idx + 1) % progress_interval == 0 or (selected_idx + 1) == total_to_process
                    ):
                        progress = (selected_idx + 1) / total_to_process
                        if hasattr(progress_callback, "put"):
                            progress_callback.put(progress)
                        else:
                            progress_callback(progress)

                    selected_idx += 1

                current_frame_idx += 1
        else:
            for i, frame_idx in enumerate(frame_indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(frame_idx))
                ret, frame = cap.read()
                if not ret:
                    break

                pose_frame = _resize_frame(frame, max_frame_dim) if max_frame_dim else frame
                timestamp_ms = int(1000 * int(frame_idx) / fps)
                landmarks = estimator.get_landmarks(pose_frame, timestamp_ms)
                processed_frame, angles = estimator.process_frame(
                    pose_frame,
                    landmarks,
                    draw_overlay=out is not None,
                )

                data_row = {"frame": i}
                data_row.update(angles)
                all_data.append(data_row)

                if out is not None:
                    out.write(processed_frame)

                if progress_callback and (
                    (i + 1) % progress_interval == 0 or (i + 1) == total_to_process
                ):
                    progress = (i + 1) / total_to_process
                    if hasattr(progress_callback, "put"):
                        progress_callback.put(progress)
                    else:
                        progress_callback(progress)

        df = pd.DataFrame(all_data)
        df.to_csv(output_csv_path, index=False)

        if output_frame_map_path:
            frame_map_path = Path(output_frame_map_path)
            frame_map_path.parent.mkdir(parents=True, exist_ok=True)
            np.save(frame_map_path, np.asarray(frame_indices[: len(df)], dtype=int))

        return df
    finally:
        cap.release()
        if out is not None:
            out.release()
        estimator.close()


def compare_angles(df_sample, df_practice):
    common_length = min(len(df_sample), len(df_practice))

    def resample(df, target_len):
        x = np.linspace(0, 1, len(df))
        x_new = np.linspace(0, 1, target_len)
        new_df = pd.DataFrame({"frame": range(target_len)})
        for col in df.columns:
            if col == "frame":
                continue
            new_df[col] = np.interp(x_new, x, df[col])
        return new_df

    df_s_resampled = resample(df_sample, common_length)
    df_p_resampled = resample(df_practice, common_length)

    metrics = {}

    for col in df_s_resampled.columns:
        if col == "frame":
            continue

        s_vals = df_s_resampled[col].values
        p_vals = df_p_resampled[col].values

        h_s, _ = np.histogram(s_vals, bins=18, range=(0, 180), density=True)
        h_p, _ = np.histogram(p_vals, bins=18, range=(0, 180), density=True)

        h_s += 1e-10
        h_p += 1e-10
        h_s /= h_s.sum()
        h_p /= h_p.sum()

        js_dist = distance.jensenshannon(h_s, h_p)

        metrics[col] = {
            "JS_Distance": js_dist
        }

    return metrics, df_s_resampled, df_p_resampled
