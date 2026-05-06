from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from scipy.spatial import distance

try:
    from .pose_utils import PoseEstimator
except ImportError:
    from pose_utils import PoseEstimator


def process_video(
    video_path,
    output_video_path,
    output_csv_path,
    progress_callback=None,
    target_frames=None,
    output_frame_map_path=None,
):
    estimator = PoseEstimator()
    cap = cv2.VideoCapture(video_path)
    out = None

    try:
        if not cap.isOpened():
            raise ValueError(f"Unable to open video: {video_path}")

        source_total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if source_total_frames <= 0:
            raise ValueError(f"Video has no readable frames: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 30

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if width <= 0 or height <= 0:
            raise ValueError(f"Video dimensions are invalid: {video_path}")

        if target_frames and target_frames > 0:
            frame_indices = np.linspace(0, source_total_frames - 1, target_frames, dtype=int)
            total_to_process = target_frames
        else:
            frame_indices = np.arange(source_total_frames, dtype=int)
            total_to_process = source_total_frames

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
                ret, frame = cap.read()
                if not ret:
                    break

                target_frame_idx = int(frame_indices[selected_idx])
                if current_frame_idx < target_frame_idx:
                    current_frame_idx += 1
                    continue

                timestamp_ms = int(1000 * current_frame_idx / fps)
                landmarks = estimator.get_landmarks(frame, timestamp_ms)
                processed_frame, angles = estimator.process_frame(
                    frame,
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

                timestamp_ms = int(1000 * int(frame_idx) / fps)
                landmarks = estimator.get_landmarks(frame, timestamp_ms)
                processed_frame, angles = estimator.process_frame(
                    frame,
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
