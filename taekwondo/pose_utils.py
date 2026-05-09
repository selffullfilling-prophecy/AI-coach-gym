import cv2
import numpy as np
import mediapipe as mp
from pathlib import Path
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class PoseEstimator:
    def __init__(self, model_path=None, running_mode: str = "VIDEO"):
        module_dir = Path(__file__).resolve().parent
        resolved_model_path = Path(model_path) if model_path else module_dir / "pose_landmarker_full.task"
        if not resolved_model_path.is_absolute():
            resolved_model_path = module_dir / resolved_model_path
        resolved_model_path = resolved_model_path.resolve()

        if not resolved_model_path.exists():
            raise FileNotFoundError(
                f"Pose model not found: {resolved_model_path}"
            )

        with open(resolved_model_path, "rb") as f:
            model_bytes = f.read()

        mode_map = {
            "VIDEO": vision.RunningMode.VIDEO,
            "IMAGE": vision.RunningMode.IMAGE,
            "LIVE_STREAM": vision.RunningMode.LIVE_STREAM,
        }
        mp_running_mode = mode_map.get(running_mode.upper(), vision.RunningMode.VIDEO)
        self._running_mode = running_mode.upper()

        base_options = python.BaseOptions(model_asset_buffer=model_bytes)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_running_mode,
            num_poses=1,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_segmentation_masks=False
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)

    def close(self):
        self.landmarker.close()

    def get_landmarks(self, frame, timestamp_ms):
        """Detect landmarks in VIDEO mode (requires monotonically increasing timestamps)."""
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
        result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        if result.pose_landmarks:
            return result.pose_landmarks[0]
        return None

    def get_landmarks_image(self, frame):
        """Detect landmarks in IMAGE mode (stateless, no timestamp required).
        
        Use this for randomly-seeked frames where timestamp ordering cannot be
        guaranteed (e.g. extracting snapshot frames from a video).
        """
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
        result = self.landmarker.detect(mp_image)
        if result.pose_landmarks:
            return result.pose_landmarks[0]
        return None

    @staticmethod
    def calculate_angle(a, b, c):
        """Tính góc tại điểm b (độ)"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)

        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)

        if angle > 180.0:
            angle = 360 - angle

        return angle

    def process_frame(self, frame, landmarks, draw_overlay=True):
        if not landmarks:
            return frame, {}

        h, w, _ = frame.shape
        points = {}
        for idx, lm in enumerate(landmarks):
            points[idx] = (int(lm.x * w), int(lm.y * h))

        # Tính toán các điểm trung tâm nếu cần
        mid_shoulder = (
            (points[11][0] + points[12][0]) // 2,
            (points[11][1] + points[12][1]) // 2
        )
        mid_hip = (
            (points[23][0] + points[24][0]) // 2,
            (points[23][1] + points[24][1]) // 2
        )
        mid_body = (
            (mid_shoulder[0] + mid_hip[0]) // 2,
            (mid_shoulder[1] + mid_hip[1]) // 2
        )

        angle_definitions = {
            "Khuỷu tay trái": (points[11], points[13], points[15]),
            "Khuỷu tay phải": (points[12], points[14], points[16]),
            "Vai trái": (points[23], points[11], points[13]),
            "Vai phải": (points[24], points[12], points[14]),
            "Hông trái": (points[11], points[23], points[25]),
            "Hông phải": (points[12], points[24], points[26]),
            "Gối trái": (points[23], points[25], points[27]),
            "Gối phải": (points[24], points[26], points[28]),
            "Cổ chân trái": (points[25], points[27], points[31]),
            "Cổ chân phải": (points[26], points[28], points[32]),
            "Cổ tay trái": (points[13], points[15], points[19]),
            "Cổ tay phải": (points[14], points[16], points[20]),
            "Chân trái - Chân phải": (points[25], mid_hip, points[26]),
            "Tay trái - Tay phải": (points[13], mid_shoulder, points[14]),
            "Tay trái - Chân trái": (points[13], mid_body, points[25]),
            "Tay trái - Chân phải": (points[13], mid_body, points[26]),
            "Tay phải - Chân trái": (points[14], mid_body, points[25]),
            "Tay phải - Chân phải": (points[14], mid_body, points[26]),
        }

        calculated_angles = {}
        for name, (a, b, c) in angle_definitions.items():
            calculated_angles[name] = self.calculate_angle(a, b, c)

        # Vẽ skeleton theo màu của bản Taekwondo cũ: line xanh, joint đỏ.
        if draw_overlay:
            self.draw_skeleton(frame, landmarks)
        
        return frame, calculated_angles

    def draw_skeleton(self, frame, landmarks):
        height, width, _ = frame.shape
        points = {}
        visibilities = {}
        for idx, lm in enumerate(landmarks):
            x = int(lm.x * width)
            y = int(lm.y * height)
            points[idx] = (x, y)
            visibilities[idx] = float(getattr(lm, "visibility", 1.0))

        used_points = set()
        for start_idx, end_idx in mp.solutions.pose.POSE_CONNECTIONS:
            if start_idx not in points or end_idx not in points:
                continue
            if start_idx < 11 or end_idx < 11:
                continue
            if visibilities.get(start_idx, 1.0) < 0.25 or visibilities.get(end_idx, 1.0) < 0.25:
                continue
            cv2.line(frame, points[start_idx], points[end_idx], (0, 255, 0), 2)
            used_points.add(start_idx)
            used_points.add(end_idx)

        for idx in used_points:
            cv2.circle(frame, points[idx], 5, (0, 0, 255), -1)
