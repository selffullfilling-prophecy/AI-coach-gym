from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
import json
import pickle
import uuid

import cv2
import mediapipe as mp

from push_up.evaluator import PushUpEvaluator
from push_up.processor import VideoProcessor


BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_SOURCE = BASE_DIR / "data" / "templates" / "push_up_template.mp4"
TEMPLATE_CACHE = BASE_DIR / "data" / "processed" / "pushup_template.pkl"
DEBUG_ARTIFACTS_ROOT = BASE_DIR / "analysis_artifacts"
ANALYSIS_DIR = Path("analysis")

ERROR_GUIDANCE = {
    "not_deep_enough": "Hạ ngực thấp hơn ở pha xuống và giữ nhịp kiểm soát thay vì rơi tự do.",
    "hip_sag": "Siết bụng và mông để giữ thân người thành một đường thẳng từ vai đến gót chân.",
    "body_not_straight": "Ổn định vai, hông và gót trên cùng một trục trước khi bắt đầu rep tiếp theo.",
    "head_misaligned": "Giữ cổ trung tính, mắt nhìn xuống sàn phía trước tay một khoảng ngắn.",
    "hip_pike": "Tránh đẩy hông lên cao, hãy giữ vai và hông di chuyển cùng nhau.",
}

ERROR_LABELS = {
    "not_deep_enough": "Chưa hạ người đủ sâu",
    "hip_sag": "Võng lưng",
    "body_not_straight": "Cơ thể chưa giữ thẳng",
    "head_misaligned": "Gập cổ hoặc cúi đầu quá mức",
    "hip_pike": "Nhô mông quá cao",
}

SEVERITY_RANK = {"high": 3, "medium": 2, "low": 1}


def template_cache_exists() -> bool:
    return TEMPLATE_CACHE.exists()


def prepare_template_cache(force: bool = False) -> dict:
    TEMPLATE_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if TEMPLATE_CACHE.exists() and not force:
        with TEMPLATE_CACHE.open("rb") as file:
            cache_payload = pickle.load(file)
        if Path(cache_payload.get("source", "")).exists():
            return cache_payload

        # The cache can be committed or moved across machines. Keep the
        # expensive landmark cache, but refresh the source video path so later
        # frame extraction does not point at another developer's absolute path.
        cache_payload["source"] = str(TEMPLATE_SOURCE)
        with TEMPLATE_CACHE.open("wb") as file:
            pickle.dump(cache_payload, file)
        return cache_payload

    processor = VideoProcessor()
    template_data, _ = processor.process_video_from_path(str(TEMPLATE_SOURCE))
    evaluator = PushUpEvaluator()
    evaluation = evaluator.evaluate(template_data, template_data)
    cache_payload = {
        "source": str(TEMPLATE_SOURCE),
        "prepared_at": datetime.utcnow().isoformat(),
        "template_data": template_data,
        "template_rep_count": evaluation["ex_reps_count"] if not evaluation.get("error") else 0,
    }
    with TEMPLATE_CACHE.open("wb") as file:
        pickle.dump(cache_payload, file)
    return cache_payload


def analyze_pushup(
    student_video_path: str | Path,
    upload_root: str | Path | None = None,
    *,
    save_artifacts: bool = False,
) -> dict:
    """Analyze one student video.

    By default this does not persist student videos, per-run JSON, or frame images.
    Set save_artifacts=True only for debugging/offline inspection.
    """
    upload_root = Path(upload_root) if upload_root is not None else DEBUG_ARTIFACTS_ROOT
    student_video_path = Path(student_video_path)
    cache_payload = prepare_template_cache()
    processor = VideoProcessor()
    evaluator = PushUpEvaluator()

    expert_data = cache_payload["template_data"]
    template_video_path = Path(cache_payload.get("source") or TEMPLATE_SOURCE)
    if not template_video_path.exists():
        template_video_path = TEMPLATE_SOURCE

    student_data, _ = processor.process_video_from_path(str(student_video_path))
    result = evaluator.evaluate(expert_data, student_data)
    if result.get("error"):
        return {"error": result["error"]}

    run_id = ""
    run_dir: Path | None = None
    if save_artifacts:
        run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
        run_dir = upload_root / ANALYSIS_DIR / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

    rep_cards = []
    error_counter: Counter[str] = Counter()
    high_severity_reps = 0
    good_reps = 0

    for rep in result["rep_results"]:
        student_frame = student_data[rep["w_pair"][0]]
        expert_frame = expert_data[rep["w_pair"][1]]

        student_rel = ""
        expert_rel = ""

        if save_artifacts:
            student_artifact = ANALYSIS_DIR / run_id / f"student_rep_{rep['rep_num']}.jpg"
            expert_artifact = ANALYSIS_DIR / run_id / f"expert_rep_{rep['rep_num']}.jpg"
            _save_pose_frame(
                processor=processor,
                video_path=student_video_path,
                frame_idx=student_frame["frame_idx"],
                destination=upload_root / student_artifact,
                flip=student_frame.get("flipped", False),
            )
            _save_pose_frame(
                processor=processor,
                video_path=template_video_path,
                frame_idx=expert_frame["frame_idx"],
                destination=upload_root / expert_artifact,
                flip=expert_frame.get("flipped", False),
            )
            student_rel = str(student_artifact)
            expert_rel = str(expert_artifact)

        rep_errors = [_serialize_error(error) for error in rep["errors"]]
        if rep["score"] >= 0.88 and not rep_errors:
            good_reps += 1
        if any(error["severity"] == "high" for error in rep_errors):
            high_severity_reps += 1
        error_counter.update(error["type"] for error in rep_errors)

        rep_cards.append(
            {
                "rep_num": int(rep["rep_num"]),
                "score": round(float(rep["score"]), 4),
                "score_pct": round(float(rep["score"]) * 100, 1),
                "status": _rep_status_label(float(rep["score"]), rep_errors),
                "status_tone": _rep_status_tone(float(rep["score"]), rep_errors),
                "errors": rep_errors,
                "error_labels": [error["label"] for error in rep_errors],
                "primary_error": rep_errors[0]["label"] if rep_errors else "Không có lỗi nghiêm trọng",
                "feedback": _rep_feedback(rep_errors),
                "student_frame_path": student_rel,
                "expert_frame_path": expert_rel,
                "rule_score_pct": round(float(rep["rule_score"]) * 100, 1),
                "dtw_score_pct": round(float(rep["dtw_score"]) * 100, 1),
            }
        )

    summary = _build_summary(
        overall_score=float(result["overall_score"]),
        rep_results=rep_cards,
        total_reps=int(result["st_reps_count"]),
        target_reps=int(result["ex_reps_count"]),
        main_errors=error_counter,
    )

    main_errors = [
        {
            "type": error_type,
            "label": ERROR_LABELS.get(error_type, error_type),
            "count": count,
            "severity": _highest_severity(rep_cards, error_type),
            "guidance": ERROR_GUIDANCE.get(error_type, "Ưu tiên sửa lỗi này trước trong các rep tiếp theo."),
        }
        for error_type, count in error_counter.most_common()
    ]

    payload = {
        "error": None,
        "exercise": "pushup",
        "exercise_label": "Hít đất / Push-up",
        "overall_score": round(float(result["overall_score"]), 4),
        "overall_score_pct": round(float(result["overall_score"]) * 100, 1),
        "student_reps": int(result["st_reps_count"]),
        "expert_reps": int(result["ex_reps_count"]),
        "good_reps": good_reps,
        "serious_reps": high_severity_reps,
        "summary": summary,
        "main_errors": main_errors,
        "rep_results": rep_cards,
        "student_video_path": "",
    }

    if save_artifacts and run_dir is not None:
        payload["student_video_path"] = _safe_relative_path(student_video_path, upload_root)
        with (run_dir / "result.json").open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

    return payload


def _save_pose_frame(
    processor: VideoProcessor,
    video_path: Path,
    frame_idx: int,
    destination: Path,
    flip: bool,
) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame = processor.get_frame(str(video_path), frame_idx, flip=flip)
    if frame is None:
        return

    _, landmarks = processor.engine.extract_kinematics(frame.copy(), is_static=True)
    if landmarks:
        mp.solutions.drawing_utils.draw_landmarks(
            frame,
            landmarks,
            mp.solutions.pose.POSE_CONNECTIONS,
        )
    cv2.imwrite(str(destination), frame)


def _serialize_error(error: dict) -> dict:
    return {
        "type": error["type"],
        "label": ERROR_LABELS.get(error["type"], error["message"]),
        "message": error["message"],
        "severity": error["severity"],
        "guidance": ERROR_GUIDANCE.get(error["type"], "Giữ nhịp ổn định và kiểm soát tốt hơn."),
    }


def _rep_status_label(score: float, errors: list[dict]) -> str:
    if not errors and score >= 0.88:
        return "Tốt"
    if score >= 0.75:
        return "Cần chú ý"
    return "Có lỗi"


def _rep_status_tone(score: float, errors: list[dict]) -> str:
    if not errors and score >= 0.88:
        return "good"
    if score >= 0.75:
        return "warning"
    return "danger"


def _rep_feedback(errors: list[dict]) -> str:
    if not errors:
        return "Rep ổn định, thân người được giữ khá tốt và không có lỗi nghiêm trọng."
    suggestions = []
    for error in errors:
        suggestion = error["guidance"]
        if suggestion not in suggestions:
            suggestions.append(suggestion)
    return " ".join(suggestions[:2])


def _highest_severity(rep_results: list[dict], error_type: str) -> str:
    highest = "low"
    for rep in rep_results:
        for error in rep["errors"]:
            if error["type"] == error_type and SEVERITY_RANK[error["severity"]] > SEVERITY_RANK[highest]:
                highest = error["severity"]
    return highest


def _build_summary(
    overall_score: float,
    rep_results: list[dict],
    total_reps: int,
    target_reps: int,
    main_errors: Counter[str],
) -> str:
    if not rep_results:
        return "Chưa có rep hợp lệ để phân tích."

    trailing_drop = rep_results[-1]["score"] < rep_results[0]["score"] - 0.1
    strongest_rep = max(rep_results, key=lambda rep: rep["score"])

    segments = [f"Bạn hoàn thành {total_reps} rep"]
    if total_reps < target_reps:
        segments[0] += f", thấp hơn mục tiêu {target_reps} rep."
    else:
        segments[0] += "."

    if overall_score >= 0.88:
        segments.append("Kỹ thuật tổng thể ổn định và khá gần với mẫu chuẩn.")
    elif overall_score >= 0.75:
        segments.append("Kỹ thuật tương đối tốt nhưng vẫn có vài rep cần chỉnh lại form.")
    else:
        segments.append("Form chưa ổn định, nên ưu tiên sửa các lỗi chính trước khi tăng số rep.")

    if main_errors:
        top_error, count = main_errors.most_common(1)[0]
        segments.append(f"Lỗi xuất hiện nhiều nhất là {ERROR_LABELS.get(top_error, top_error).lower()} ở {count} rep.")

    if trailing_drop:
        segments.append("Các rep cuối có dấu hiệu giảm chất lượng, khả năng cao do mất ổn định hoặc xuống sức.")
    else:
        segments.append(f"Rep tốt nhất là rep {strongest_rep['rep_num']} với điểm {strongest_rep['score_pct']:.1f}%.")

    return " ".join(segments)


def _safe_relative_path(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()
