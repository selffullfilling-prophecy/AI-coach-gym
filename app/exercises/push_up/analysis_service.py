from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
import json
import pickle
import uuid

import cv2
import mediapipe as mp
import numpy as np

from app.exercises.push_up.evaluator import PushUpEvaluator
from app.exercises.push_up.feedback_graph import generate_rep_visual_feedback
from app.exercises.push_up.processor import VideoProcessor
from app.exercises.push_up.rules import detect_phases
from app.exercises.push_up.template_registry import (
    DEFAULT_TEMPLATE_ID,
    get_template,
    resolve_template_video_path,
    safe_template_id,
)


BASE_DIR = Path(__file__).resolve().parents[3]
TEMPLATE_SOURCE = BASE_DIR / "data" / "templates" / "push_up_template.mp4"
TEMPLATE_CACHE = BASE_DIR / "data" / "processed" / "pushup_template.pkl"
DEBUG_ARTIFACTS_ROOT = BASE_DIR / "analysis_artifacts"
VIDEO_TEST_LOG_FILE = BASE_DIR / ".ai-log" / "video_test_runs.jsonl"
ANALYSIS_DIR = Path("analysis")

ERROR_GUIDANCE = {
    "not_deep_enough": "Hạ ngực sâu thêm ở pha xuống. Hãy tưởng tượng 'ngực tiến gần sàn', rồi đẩy lên hết tay với nhịp đều.",
    "hip_sag": "Siết bụng và siết mông trước mỗi rep. Giữ xương sườn khép lại để thân người luôn thẳng từ vai tới gót.",
    "body_not_straight": "Giữ vai, hông và gót di chuyển cùng nhau. Nếu khó giữ form, giảm tốc độ hoặc chuyển sang chống đẩy tay cao để tập lại chuẩn rep.",
    "head_misaligned": "Giữ cổ trung tính, mắt nhìn xuống sàn ở điểm trước hai bàn tay khoảng 20 đến 30 cm. Đừng rướn cằm hay gập cổ.",
    "hip_pike": "Hạ hông xuống để thân người về lại plank thẳng. Siết bụng, siết mông và để vai với hông lên xuống cùng lúc.",
}

ERROR_GUIDANCE_EN = {
    "not_deep_enough": "Lower your chest more during the down phase. Think chest toward the floor, then press up fully with a steady rhythm.",
    "hip_sag": "Brace your core and glutes before each rep. Keep your ribs down so your body stays straight from shoulders to heels.",
    "body_not_straight": "Move your shoulders, hips, and heels together. If this is hard, slow down or use an elevated hand position to rebuild clean reps.",
    "head_misaligned": "Keep your neck neutral and look at the floor about 20 to 30 cm in front of your hands. Avoid jutting your chin or dropping your head.",
    "hip_pike": "Lower your hips back into a straight plank. Brace your core and glutes so shoulders and hips move up and down together.",
}

ERROR_LABELS = {
    "not_deep_enough": "Biên độ xuống chưa đủ",
    "hip_sag": "Xệ hông, võng lưng",
    "body_not_straight": "Mất form thân người",
    "head_misaligned": "Cúi đầu, gập cổ",
    "hip_pike": "Mông nhô cao",
}

ERROR_LABELS_EN = {
    "not_deep_enough": "Not deep enough",
    "hip_sag": "Hip sag / lower back arch",
    "body_not_straight": "Body line not straight",
    "head_misaligned": "Head or neck misaligned",
    "hip_pike": "Hips too high",
}

ERROR_DETAILS = {
    "not_deep_enough": "Ở pha xuống, ngực chưa hạ đủ thấp nên rep bị thiếu biên độ.",
    "hip_sag": "Hông bị xệ xuống làm lưng dưới võng và thân người không còn thẳng.",
    "body_not_straight": "Vai, hông và gót chưa giữ trên một đường thẳng trong suốt rep.",
    "head_misaligned": "Đầu chúi xuống quá nhiều, cổ không giữ trung tính theo trục thân người.",
    "hip_pike": "Hông bị đẩy lên quá cao, thân người thành chữ V thay vì plank thẳng.",
}

ERROR_DETAILS_EN = {
    "not_deep_enough": "During the down phase, your chest does not lower enough, so the rep is missing range of motion.",
    "hip_sag": "Your hips drop, causing the lower back to arch and the body line to lose tension.",
    "body_not_straight": "Your shoulders, hips, and heels are not staying aligned throughout the rep.",
    "head_misaligned": "Your head drops too much, so the neck is not neutral with the body line.",
    "hip_pike": "Your hips rise too high, making the body form a V shape instead of a straight plank.",
}

ARROW_LABELS = {
    "not_deep_enough": "Biên độ xuống chưa đủ sâu",
    "hip_sag": "Xệ hông, võng lưng",
    "body_not_straight": "Mất form thân người",
    "head_misaligned": "Cúi đầu, gập cổ",
    "hip_pike": "Mông nhô cao",
}

ARROW_LABELS_EN = {
    "not_deep_enough": "Not deep enough",
    "hip_sag": "Hip sag",
    "body_not_straight": "Body line issue",
    "head_misaligned": "Head position",
    "hip_pike": "Hips too high",
}

LANGUAGE_COPY = {
    "vi": {
        "labels": ERROR_LABELS,
        "details": ERROR_DETAILS,
        "guidance": ERROR_GUIDANCE,
        "arrow_labels": ARROW_LABELS,
        "default_guidance": "Giữ nhịp ổn định và kiểm soát tốt hơn.",
        "default_main_guidance": "Ưu tiên sửa lỗi này trước trong các rep tiếp theo.",
        "technical_error": "Lỗi kỹ thuật",
        "correct_form": "Đúng form",
        "has_error": "Có lỗi",
        "no_pose_error": "Không nhận diện được tư thế hít đất trong video. Vui lòng quay rõ toàn thân, đủ sáng và thử lại.",
        "exercise_label": "Hít đất / Push-up",
        "default_template_title": "Hít đất chuẩn",
        "no_valid_rep": "Chưa có rep hợp lệ để phân tích.",
        "summary_completed": "Bạn hoàn thành {total_reps} rep",
        "summary_below_target": ", thấp hơn mục tiêu {target_reps} rep.",
        "summary_completed_period": ".",
        "summary_high": "Kỹ thuật tổng thể ổn định và khá gần với mẫu chuẩn.",
        "summary_medium": "Kỹ thuật tương đối tốt nhưng vẫn có vài rep cần chỉnh lại form.",
        "summary_low": "Form chưa ổn định, nên ưu tiên sửa các lỗi chính trước khi tăng số rep.",
        "summary_top_error": "Lỗi xuất hiện nhiều nhất là {label} ở {count} rep.",
        "summary_trailing_drop": "Các rep cuối có dấu hiệu giảm chất lượng, khả năng cao do mất ổn định hoặc xuống sức.",
        "summary_best_rep": "Rep tốt nhất là rep {rep_num} với điểm {score_pct:.1f}%.",
        "feedback_good": (
            "Coach nhận xét: Rep đúng form.\n"
            "Biểu hiện: Rep giữ được nhịp xuống lên ổn định và thân người tương đối thẳng.\n"
            "Cách sửa: Tiếp tục giữ nhịp đều và duy trì thân người thẳng ở cả pha xuống lẫn pha lên."
        ),
        "coach_error": "Coach nhận xét: Rep có lỗi kỹ thuật.",
        "primary_error": "Lỗi chính",
        "extra_error": "Lỗi thêm",
        "error_detail": "Chi tiết lỗi",
        "extra_error_detail": "Chi tiết lỗi thêm",
        "fix": "Cách sửa",
        "extra_fix": "Cách sửa thêm",
    },
    "en": {
        "labels": ERROR_LABELS_EN,
        "details": ERROR_DETAILS_EN,
        "guidance": ERROR_GUIDANCE_EN,
        "arrow_labels": ARROW_LABELS_EN,
        "default_guidance": "Keep a steady rhythm and control each rep better.",
        "default_main_guidance": "Prioritize fixing this issue in your next reps.",
        "technical_error": "Technique issue",
        "correct_form": "Good form",
        "has_error": "Needs attention",
        "no_pose_error": "Could not detect a valid push-up pose in the video. Please record your full body in good lighting and try again.",
        "exercise_label": "Push-up",
        "default_template_title": "Standard push-up",
        "no_valid_rep": "No valid reps were available for analysis.",
        "summary_completed": "You completed {total_reps} reps",
        "summary_below_target": ", below the target of {target_reps} reps.",
        "summary_completed_period": ".",
        "summary_high": "Your overall technique is stable and close to the reference sample.",
        "summary_medium": "Your technique is fairly good, but a few reps still need form corrections.",
        "summary_low": "Your form is not stable yet. Fix the main issues before increasing rep count.",
        "summary_top_error": "The most frequent issue is {label}, appearing in {count} reps.",
        "summary_trailing_drop": "Your final reps show a drop in quality, likely due to fatigue or loss of stability.",
        "summary_best_rep": "Your best rep is rep {rep_num} with a score of {score_pct:.1f}%.",
        "feedback_good": (
            "Coach feedback: Good form.\n"
            "Observation: This rep keeps a steady down-up rhythm and a mostly straight body line.\n"
            "Correction: Keep the same controlled rhythm and maintain a straight body line in both phases."
        ),
        "coach_error": "Coach feedback: This rep has a technique issue.",
        "primary_error": "Main issue",
        "extra_error": "Additional issue",
        "error_detail": "Issue detail",
        "extra_error_detail": "Additional detail",
        "fix": "How to fix",
        "extra_fix": "Additional fix",
    },
}

SEVERITY_RANK = {"high": 3, "medium": 2, "low": 1}


def template_cache_exists(template_id: str | None = None) -> bool:
    return _template_cache_path(template_id).exists()


def prepare_template_cache(template_id: str | None = None, force: bool = False) -> dict:
    template = get_template(template_id)
    template_source = resolve_template_video_path(template)
    template_cache = _template_cache_path(template["id"])
    template_cache.parent.mkdir(parents=True, exist_ok=True)
    if template_cache.exists() and not force:
        with template_cache.open("rb") as file:
            cache_payload = pickle.load(file)
        if Path(cache_payload.get("source", "")).exists():
            return cache_payload

        # The cache can be committed or moved across machines. Keep the
        # expensive landmark cache, but refresh the source video path so later
        # frame extraction does not point at another developer's absolute path.
        cache_payload["source"] = str(template_source)
        cache_payload["template_id"] = template["id"]
        cache_payload["template_title"] = template["title"]
        with template_cache.open("wb") as file:
            pickle.dump(cache_payload, file)
        return cache_payload

    processor = VideoProcessor()
    template_data, _ = processor.process_video_from_path(str(template_source))
    evaluator = PushUpEvaluator()
    evaluation = evaluator.evaluate(template_data, template_data)
    cache_payload = {
        "source": str(template_source),
        "template_id": template["id"],
        "template_title": template["title"],
        "prepared_at": datetime.utcnow().isoformat(),
        "template_data": template_data,
        "template_rep_count": evaluation["ex_reps_count"] if not evaluation.get("error") else 0,
    }
    with template_cache.open("wb") as file:
        pickle.dump(cache_payload, file)
    return cache_payload


def analyze_pushup(
    student_video_path: str | Path,
    upload_root: str | Path | None = None,
    *,
    save_artifacts: bool = False,
    enable_vlm_feedback: bool = True,
    template_id: str | None = None,
    language: str = "vi",
) -> dict:
    """Analyze one student video.

    By default this does not persist student videos, per-run JSON, or frame images.
    Set save_artifacts=True only for debugging/offline inspection.
    Set enable_vlm_feedback=False to keep artifact generation deterministic and
    skip per-rep VLM commentary.
    """
    upload_root = Path(
        upload_root) if upload_root is not None else DEBUG_ARTIFACTS_ROOT
    language = _normalize_language(language)
    copy = LANGUAGE_COPY[language]
    student_video_path = Path(student_video_path)
    cache_payload = prepare_template_cache(template_id)
    processor = VideoProcessor()
    evaluator = PushUpEvaluator()

    expert_data = cache_payload["template_data"]
    template_video_path = Path(cache_payload.get("source") or TEMPLATE_SOURCE)
    if not template_video_path.exists():
        template_video_path = TEMPLATE_SOURCE
    selected_template_id = str(cache_payload.get(
        "template_id") or DEFAULT_TEMPLATE_ID)
    selected_template_title = str(cache_payload.get(
        "template_title") or copy["default_template_title"])

    run_id = ""
    run_dir: Path | None = None
    if save_artifacts:
        run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + \
            "-" + uuid.uuid4().hex[:8]
        run_dir = upload_root / ANALYSIS_DIR / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

    student_data, _ = processor.process_video_from_path(
        str(student_video_path))
    if not student_data:
        payload = {
            "error": copy["no_pose_error"],
            "exercise": "pushup",
            "exercise_label": copy["exercise_label"],
            "language": language,
            "template_id": selected_template_id,
            "template_title": selected_template_title,
            "student_video_path": _safe_relative_path(student_video_path, upload_root),
        }
        if save_artifacts and run_dir is not None:
            with (run_dir / "result.json").open("w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
            _write_video_test_run_log(
                payload=payload,
                run_id=run_id,
                run_dir=run_dir,
                student_video_path=student_video_path,
                template_video_path=template_video_path,
            )
        return payload

    result = evaluator.evaluate(expert_data, student_data)
    if result.get("error"):
        payload = {
            "error": result["error"],
            "exercise": "pushup",
            "exercise_label": copy["exercise_label"],
            "language": language,
            "template_id": selected_template_id,
            "template_title": selected_template_title,
            "student_video_path": _safe_relative_path(student_video_path, upload_root),
        }
        if save_artifacts and run_dir is not None:
            with (run_dir / "result.json").open("w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
            _write_video_test_run_log(
                payload=payload,
                run_id=run_id,
                run_dir=run_dir,
                student_video_path=student_video_path,
                template_video_path=template_video_path,
            )
        return payload

    rep_cards = []
    error_counter: Counter[str] = Counter()
    high_severity_reps = 0
    good_reps = 0

    for rep in result["rep_results"]:
        rep_errors = [_serialize_error(error, language) for error in rep["errors"]]
        student_frame, frame_selection = _select_student_frame_for_rep(
            rep, student_data)
        expert_frame = _select_expert_frame_for_rep(
            rep, expert_data, student_frame, frame_selection)

        student_rel = ""
        expert_rel = ""
        llm_visual = _empty_rep_visual_feedback()

        if save_artifacts:
            student_artifact = ANALYSIS_DIR / run_id / \
                f"student_rep_{rep['rep_num']}.jpg"
            expert_artifact = ANALYSIS_DIR / run_id / \
                f"expert_rep_{rep['rep_num']}.jpg"
            student_abs = upload_root / student_artifact
            expert_abs = upload_root / expert_artifact
            student_landmarks = _save_pose_frame(
                processor=processor,
                video_path=student_video_path,
                frame_idx=student_frame["frame_idx"],
                destination=student_abs,
                flip=student_frame.get("flipped", False),
            )
            _save_pose_frame(
                processor=processor,
                video_path=template_video_path,
                frame_idx=expert_frame["frame_idx"],
                destination=expert_abs,
                flip=expert_frame.get("flipped", False),
            )
            rule_arrow = _build_rule_arrow(rep_errors, student_landmarks)
            if enable_vlm_feedback and _should_request_rep_visual_feedback(rep, rep_errors):
                llm_visual = generate_rep_visual_feedback(
                    student_image_path=str(student_abs),
                    expert_image_path=str(expert_abs),
                    rep_context=_build_rep_visual_context(rep, rep_errors, language),
                )
            if rule_arrow:
                llm_visual["arrow"] = rule_arrow
                _draw_error_arrow_on_image(student_abs, rule_arrow)
            elif llm_visual.get("arrow"):
                _draw_error_arrow_on_image(student_abs, llm_visual["arrow"])
            student_rel = str(student_artifact)
            expert_rel = str(expert_artifact)

        if not rep_errors:
            good_reps += 1
        if any(error["severity"] == "high" for error in rep_errors):
            high_severity_reps += 1
        error_counter.update(error["type"] for error in rep_errors)

        rep_cards.append(
            {
                "rep_num": int(rep["rep_num"]),
                "score": round(float(rep["score"]), 4),
                "score_pct": round(float(rep["score"]) * 100, 1),
                "status": _rep_status_label(float(rep["score"]), rep_errors, language),
                "status_tone": _rep_status_tone(float(rep["score"]), rep_errors),
                "errors": rep_errors,
                "error_labels": [error["label"] for error in rep_errors],
                "primary_error": rep_errors[0]["label"] if rep_errors else copy["correct_form"],
                "feedback": _rep_feedback(rep_errors, language),
                "rule_feedback": _rep_feedback(rep_errors, language),
                "llm_feedback": llm_visual.get("feedback", ""),
                "llm_feedback_source": llm_visual.get("source", ""),
                "llm_feedback_error": llm_visual.get("error", ""),
                "llm_visual_error_label": llm_visual.get("visual_error_label", ""),
                "llm_arrow": llm_visual.get("arrow"),
                "student_frame_path": student_rel,
                "expert_frame_path": expert_rel,
                "rule_score_pct": round(float(rep["rule_score"]) * 100, 1),
                "dtw_score_pct": round(float(rep["dtw_score"]) * 100, 1),
                "pose_score_pct": round(float(rep.get("pose_score", rep["dtw_score"])) * 100, 1),
                "motion_score_pct": round(float(rep.get("motion_score", 0.0)) * 100, 1),
                "rep_debug": {
                    "student_range": [int(rep["range"][0]), int(rep["range"][1])],
                    "template_range": [int(rep["template_range"][0]), int(rep["template_range"][1])],
                    "worst_alignment_pair": [int(rep["w_pair"][0]), int(rep["w_pair"][1])],
                    "frame_selection": frame_selection,
                    "kinematics": rep.get("kinematics", {}),
                    "similarity": rep.get("similarity", {}),
                    "score_breakdown": rep.get("score_breakdown", {}),
                },
            }
        )

    summary = _build_summary(
        overall_score=float(result["overall_score"]),
        rep_results=rep_cards,
        total_reps=int(result["st_reps_count"]),
        target_reps=int(result["ex_reps_count"]),
        main_errors=error_counter,
        language=language,
    )

    main_errors = [
        {
            "type": error_type,
            "label": copy["labels"].get(error_type, error_type),
            "detail": copy["details"].get(error_type, copy["labels"].get(error_type, error_type)),
            "count": count,
            "severity": _highest_severity(rep_cards, error_type),
            "guidance": copy["guidance"].get(error_type, copy["default_main_guidance"]),
        }
        for error_type, count in error_counter.most_common()
    ]

    payload = {
        "error": None,
        "exercise": "pushup",
        "exercise_label": copy["exercise_label"],
        "language": language,
        "template_id": selected_template_id,
        "template_title": selected_template_title,
        "overall_score": round(float(result["overall_score"]), 4),
        "overall_score_pct": round(float(result["overall_score"]) * 100, 1),
        "student_reps": int(result["st_reps_count"]),
        "expert_reps": int(result["ex_reps_count"]),
        "student_pose_frame_count": int(len(student_data)),
        "template_pose_frame_count": int(len(expert_data)),
        "good_reps": good_reps,
        "serious_reps": high_severity_reps,
        "summary": summary,
        "main_errors": main_errors,
        "rep_results": rep_cards,
        "mentor_reference": result.get("mentor_context", {}),
        "scoring_profile": result.get("scoring_profile", {}),
        "student_video_path": "",
    }
    payload["coach_feedback"] = ""

    if save_artifacts and run_dir is not None:
        payload["student_video_path"] = _safe_relative_path(
            student_video_path, upload_root)
        with (run_dir / "result.json").open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
        _write_video_test_run_log(
            payload=payload,
            run_id=run_id,
            run_dir=run_dir,
            student_video_path=student_video_path,
            template_video_path=template_video_path,
        )

    return payload


def _template_cache_path(template_id: str | None = None) -> Path:
    normalized_id = safe_template_id(template_id or DEFAULT_TEMPLATE_ID)
    if normalized_id == DEFAULT_TEMPLATE_ID:
        return TEMPLATE_CACHE
    return BASE_DIR / "data" / "processed" / f"pushup_template_{normalized_id}.pkl"


def _write_video_test_run_log(
    *,
    payload: dict,
    run_id: str,
    run_dir: Path,
    student_video_path: Path,
    template_video_path: Path,
) -> None:
    """Append a lightweight per-video test log without copying image artifacts."""
    try:
        index_entry = _build_video_test_index_entry(
            payload=payload,
            run_id=run_id,
            run_dir=run_dir,
            student_video_path=student_video_path,
            template_video_path=template_video_path,
        )
        VIDEO_TEST_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with VIDEO_TEST_LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(index_entry, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"Video test logging failed: {exc}")


def _build_video_test_index_entry(
    *,
    payload: dict,
    run_id: str,
    run_dir: Path,
    student_video_path: Path,
    template_video_path: Path,
) -> dict:
    rep_results = payload.get("rep_results", [])
    created_at = datetime.now().isoformat(timespec="seconds")
    return {
        "ts": created_at,
        "run_id": run_id,
        "exercise": payload.get("exercise", "pushup"),
        "student_video_name": student_video_path.name,
        "student_video_path": student_video_path.as_posix(),
        "template_video_path": template_video_path.as_posix(),
        "overall_score_pct": payload.get("overall_score_pct"),
        "student_reps": payload.get("student_reps"),
        "expert_reps": payload.get("expert_reps"),
        "error": payload.get("error"),
        "summary": payload.get("summary", ""),
        "main_errors": payload.get("main_errors", []),
        "result_json": _project_relative_path(run_dir / "result.json"),
        "artifact_dir": _project_relative_path(run_dir),
        "rep_logs": [
            {
                "rep_num": rep.get("rep_num"),
                "score_pct": rep.get("score_pct"),
                "primary_error": rep.get("primary_error"),
                "rule_feedback": rep.get("rule_feedback"),
                "llm_feedback": rep.get("llm_feedback"),
                "llm_feedback_source": rep.get("llm_feedback_source"),
                "llm_feedback_error": rep.get("llm_feedback_error"),
                "student_frame_path": rep.get("student_frame_path", ""),
                "expert_frame_path": rep.get("expert_frame_path", ""),
            }
            for rep in rep_results
        ],
    }


def _save_pose_frame(
    processor: VideoProcessor,
    video_path: Path,
    frame_idx: int,
    destination: Path,
    flip: bool,
) -> list[dict]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame = processor.get_frame(str(video_path), frame_idx, flip=flip)
    if frame is None:
        return []

    frame = _remove_source_status_badge(frame)
    _, landmarks = processor.engine.extract_kinematics(
        frame.copy(), is_static=True)
    landmark_points = _landmarks_to_points(landmarks) if landmarks else []
    if landmarks:
        mp.solutions.drawing_utils.draw_landmarks(
            frame,
            landmarks,
            mp.solutions.pose.POSE_CONNECTIONS,
        )
    cv2.imwrite(str(destination), frame)
    return landmark_points


def _remove_source_status_badge(frame):
    """Remove pre-existing check/cross badges baked into some test videos.

    Some source clips already contain a large white square with a green check or
    red cross near the top of the frame. Those source labels can contradict the
    current rule-based arrow, so strip them before drawing our own annotations.
    """
    height, width = frame.shape[:2]
    search_y_max = int(height * 0.45)
    if search_y_max <= 0:
        return frame

    search = frame[:search_y_max]
    white_mask = cv2.inRange(search, np.array(
        [235, 235, 235]), np.array([255, 255, 255]))
    contours, _ = cv2.findContours(
        white_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return frame

    hsv = cv2.cvtColor(search, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, np.array(
        [35, 60, 60]), np.array([90, 255, 255]))
    red_mask_low = cv2.inRange(hsv, np.array(
        [0, 70, 60]), np.array([12, 255, 255]))
    red_mask_high = cv2.inRange(hsv, np.array(
        [170, 70, 60]), np.array([180, 255, 255]))
    symbol_mask = cv2.bitwise_or(
        green_mask, cv2.bitwise_or(red_mask_low, red_mask_high))

    cleanup_mask = np.zeros((height, width), dtype=np.uint8)
    min_area = max(900, int(width * height * 0.0004))
    max_area = int(width * height * 0.04)
    for contour in contours:
        x, y, box_w, box_h = cv2.boundingRect(contour)
        area = box_w * box_h
        if area < min_area or area > max_area:
            continue
        aspect = box_w / box_h if box_h else 0
        if not 0.55 <= aspect <= 1.8:
            continue

        pad_x = max(12, int(box_w * 0.12))
        pad_y = max(12, int(box_h * 0.12))
        x1 = _clamp(x - pad_x, 0, width - 1)
        y1 = _clamp(y - pad_y, 0, height - 1)
        x2 = _clamp(x + box_w + pad_x, 0, width)
        y2 = _clamp(y + box_h + pad_y, 0, search_y_max)
        if x2 <= x1 or y2 <= y1:
            continue

        symbol_pixels = cv2.countNonZero(symbol_mask[y1:y2, x1:x2])
        if symbol_pixels < max(30, int(area * 0.01)):
            continue
        cleanup_mask[y1:y2, x1:x2] = 255

    if not cv2.countNonZero(cleanup_mask):
        return frame

    return cv2.inpaint(frame, cleanup_mask, 5, cv2.INPAINT_TELEA)


def _landmarks_to_points(landmarks) -> list[dict]:
    return [
        {
            "x": float(landmark.x),
            "y": float(landmark.y),
            "visibility": float(getattr(landmark, "visibility", 1.0)),
        }
        for landmark in landmarks.landmark
    ]


def _select_student_frame_for_rep(rep: dict, student_data: list[dict]) -> tuple[dict, dict]:
    if not student_data:
        raise ValueError(
            "No student pose frames available for rep frame selection")

    start, end = rep.get("range", (0, len(student_data)))
    candidates = _annotate_rep_phases(student_data[start:end] or student_data)
    primary_error = ""
    if rep.get("errors"):
        primary_error = str(rep["errors"][0].get("type") or "")

    strategy = _student_frame_strategy(primary_error)
    preferred_phase = _preferred_phase_for_error(primary_error)
    selected = _pick_rep_frame(
        candidates, strategy=strategy, preferred_phase=preferred_phase)
    frame_selection = _build_frame_selection_debug(
        strategy=strategy,
        preferred_phase=preferred_phase,
        primary_error=primary_error,
        student_candidates=candidates,
        selected_student_frame=selected,
    )
    return selected, frame_selection


def _select_expert_frame_for_rep(
    rep: dict,
    expert_data: list[dict],
    student_frame: dict,
    frame_selection: dict,
) -> dict:
    if not expert_data:
        raise ValueError(
            "No expert pose frames available for rep frame selection")

    template_start, template_end = rep.get(
        "template_range", (0, len(expert_data)))
    expert_candidates = _annotate_rep_phases(
        expert_data[template_start:template_end] or expert_data)
    primary_error = ""
    if rep.get("errors"):
        primary_error = str(rep["errors"][0].get("type") or "")

    preferred_phase = frame_selection.get(
        "selected_student_phase") or _preferred_phase_for_error(primary_error)
    expert_strategy = _student_frame_strategy(primary_error)
    selected = _pick_rep_frame(
        expert_candidates,
        strategy=expert_strategy,
        preferred_phase=preferred_phase,
    )

    frame_selection["expert_strategy"] = expert_strategy
    frame_selection["expert_preferred_phase"] = preferred_phase
    frame_selection["selected_expert_frame_idx"] = int(selected["frame_idx"])
    frame_selection["selected_expert_phase"] = str(
        selected.get("rep_phase") or "")
    frame_selection["expert_bottom_frame_idx"] = int(
        _pick_rep_frame(expert_candidates, strategy="max_depth",
                        preferred_phase="bottom")["frame_idx"]
    )
    frame_selection["expert_top_frame_idx"] = int(
        _pick_rep_frame(expert_candidates, strategy="top")["frame_idx"]
    )
    return selected


def _student_frame_strategy(primary_error: str) -> str:
    if primary_error == "not_deep_enough":
        return "max_depth"
    if primary_error == "head_misaligned":
        return "max_head_drop"
    if primary_error == "hip_pike":
        return "max_depth"
    if primary_error == "hip_sag":
        return "min_hip"
    if primary_error == "body_not_straight":
        return "min_body"
    return "max_depth"


def _preferred_phase_for_error(primary_error: str) -> str:
    if primary_error in {"not_deep_enough", "head_misaligned", "hip_pike", "hip_sag", "body_not_straight"}:
        return "bottom"
    return "bottom"


def _annotate_rep_phases(frames: list[dict]) -> list[dict]:
    if not frames:
        return []

    phases = detect_phases(
        [float(frame.get("depth_sig", 0.0)) * 100 for frame in frames])
    annotated = []
    for index, frame in enumerate(frames):
        annotated.append(
            {**frame, "rep_phase": phases[index], "rep_offset": index})
    return annotated


def _frames_in_phase(frames: list[dict], preferred_phase: str | None) -> list[dict]:
    if not preferred_phase:
        return frames
    matched = [frame for frame in frames if frame.get(
        "rep_phase") == preferred_phase]
    return matched or frames


def _pick_rep_frame(frames: list[dict], *, strategy: str, preferred_phase: str | None = None) -> dict:
    if not frames:
        raise ValueError(
            "Cannot pick a representative frame from an empty rep")

    phase_frames = _frames_in_phase(frames, preferred_phase)
    if strategy == "bottom":
        return min(phase_frames, key=lambda frame: float(frame.get("elbow_angle", 9999.0)))
    if strategy == "top":
        return max(phase_frames, key=lambda frame: float(frame.get("elbow_angle", -9999.0)))
    if strategy == "max_head_drop":
        return max(phase_frames, key=lambda frame: float(frame.get("head_drop_norm", 0.0)))
    if strategy == "max_depth":
        return max(phase_frames, key=lambda frame: float(frame.get("depth_sig", -9999.0)))
    if strategy == "min_hip":
        return min(phase_frames, key=lambda frame: float(frame.get("hip_angle", 9999.0)))
    if strategy == "min_body":
        return min(phase_frames, key=lambda frame: float(frame.get("body_line_angle", 9999.0)))
    return max(phase_frames, key=lambda frame: float(frame.get("depth_sig", -9999.0)))


def _build_frame_selection_debug(
    *,
    strategy: str,
    preferred_phase: str,
    primary_error: str,
    student_candidates: list[dict],
    selected_student_frame: dict,
) -> dict:
    return {
        "primary_error_type": primary_error or "none",
        "student_strategy": strategy,
        "student_preferred_phase": preferred_phase,
        "selected_student_frame_idx": int(selected_student_frame["frame_idx"]),
        "selected_student_phase": str(selected_student_frame.get("rep_phase") or ""),
        "student_bottom_frame_idx": int(
            _pick_rep_frame(student_candidates, strategy="max_depth",
                            preferred_phase="bottom")["frame_idx"]
        ),
        "student_top_frame_idx": int(
            _pick_rep_frame(student_candidates, strategy="top")["frame_idx"]
        ),
    }


def _safe_frame_index(index: object, length: int) -> int:
    try:
        parsed = int(index)
    except (TypeError, ValueError):
        parsed = 0
    return _clamp(parsed, 0, length - 1)


def _should_request_rep_visual_feedback(rep: dict, rep_errors: list[dict]) -> bool:
    return bool(rep_errors)


def _empty_rep_visual_feedback() -> dict:
    return {
        "source": "",
        "is_error": False,
        "visual_error_label": "",
        "feedback": "",
        "arrow": None,
    }


def _build_rep_visual_context(rep: dict, rep_errors: list[dict], language: str = "vi") -> dict:
    return {
        "language": _normalize_language(language),
        "rep_num": int(rep["rep_num"]),
        "score_pct": round(float(rep["score"]) * 100, 1),
        "rule_score_pct": round(float(rep["rule_score"]) * 100, 1),
        "dtw_score_pct": round(float(rep["dtw_score"]) * 100, 1),
        "pose_score_pct": round(float(rep.get("pose_score", rep["dtw_score"])) * 100, 1),
        "motion_score_pct": round(float(rep.get("motion_score", 0.0)) * 100, 1),
        "rule_errors": [
            {
                "type": error["type"],
                "label": error["label"],
                "severity": error["severity"],
                "guidance": error["guidance"],
            }
            for error in rep_errors
        ],
        "rule_feedback": _rep_feedback(rep_errors, str(rep_context.get("language") or "vi")),
    }


def _build_rule_arrow(rep_errors: list[dict], landmark_points: list[dict]) -> dict | None:
    if not rep_errors or not landmark_points:
        return None

    for error in rep_errors:
        error_type = error.get("type", "")
        target = _arrow_target_for_error(error_type, landmark_points)
        if target:
            return {
                "x": target["x"],
                "y": target["y"],
                "label": error.get("arrow_label") or error.get("label") or LANGUAGE_COPY["vi"]["technical_error"],
                "source": "rule_landmark",
                "error_type": error_type,
            }
    return None


def _arrow_target_for_error(error_type: str, landmark_points: list[dict]) -> dict | None:
    if error_type in {"hip_sag", "hip_pike", "body_not_straight"}:
        return (
            _average_pose_points(landmark_points, [23, 24])
            or _average_pose_points(landmark_points, [11, 12, 23, 24])
        )

    if error_type == "not_deep_enough":
        shoulder = _average_pose_points(landmark_points, [11, 12])
        hip = _average_pose_points(landmark_points, [23, 24])
        if shoulder and hip:
            return _interpolate_pose_points(shoulder, hip, 0.30)
        return shoulder or _average_pose_points(landmark_points, [13, 14])

    if error_type == "head_misaligned":
        return (
            _average_pose_points(landmark_points, [0, 7, 8])
            or _average_pose_points(landmark_points, [0, 11, 12])
        )

    return _average_pose_points(landmark_points, [11, 12, 23, 24])


def _average_pose_points(landmark_points: list[dict], indices: list[int]) -> dict | None:
    valid_points = [
        point
        for index in indices
        if (point := _pose_point(landmark_points, index)) is not None
        and point["visibility"] >= 0.10
    ]
    if not valid_points:
        valid_points = [
            point
            for index in indices
            if (point := _pose_point(landmark_points, index)) is not None
        ]
    if not valid_points:
        return None

    return {
        "x": _clamp_float(sum(point["x"] for point in valid_points) / len(valid_points), 0.02, 0.98),
        "y": _clamp_float(sum(point["y"] for point in valid_points) / len(valid_points), 0.02, 0.98),
    }


def _pose_point(landmark_points: list[dict], index: int) -> dict | None:
    if index >= len(landmark_points):
        return None

    point = landmark_points[index]
    x = float(point.get("x", -1.0))
    y = float(point.get("y", -1.0))
    if not np.isfinite(x) or not np.isfinite(y) or x < -0.05 or x > 1.05 or y < -0.05 or y > 1.05:
        return None
    return {
        "x": _clamp_float(x, 0.02, 0.98),
        "y": _clamp_float(y, 0.02, 0.98),
        "visibility": float(point.get("visibility", 1.0)),
    }


def _interpolate_pose_points(start: dict, end: dict, ratio: float) -> dict:
    ratio = _clamp_float(ratio, 0.0, 1.0)
    return {
        "x": _clamp_float(start["x"] + (end["x"] - start["x"]) * ratio, 0.02, 0.98),
        "y": _clamp_float(start["y"] + (end["y"] - start["y"]) * ratio, 0.02, 0.98),
    }


def _clamp_float(value: float, lower: float, upper: float) -> float:
    return max(lower, min(value, upper))


def _draw_error_arrow_on_image(image_path: Path, arrow: dict) -> None:
    frame = cv2.imread(str(image_path))
    if frame is None:
        return

    height, width = frame.shape[:2]
    target_x = int(float(arrow["x"]) * width)
    target_y = int(float(arrow["y"]) * height)
    target_x = _clamp(target_x, 0, width - 1)
    target_y = _clamp(target_y, 0, height - 1)
    start_x, start_y = _arrow_start_point(target_x, target_y, width, height)
    label = str(arrow.get("label") or "Lỗi kỹ thuật")

    cv2.arrowedLine(
        frame,
        (start_x, start_y),
        (target_x, target_y),
        (0, 0, 255),
        5,
        tipLength=0.22,
    )
    cv2.circle(frame, (target_x, target_y), 22, (0, 0, 255), 5)
    _draw_label(frame, label, start_x, start_y - 42)
    cv2.imwrite(str(image_path), frame)


def _arrow_start_point(target_x: int, target_y: int, width: int, height: int) -> tuple[int, int]:
    x_offset = _clamp(int(width * 0.24), 150, 240)
    y_offset = _clamp(int(height * 0.20), 90, 150)

    start_x = target_x - x_offset
    if start_x < 20:
        start_x = target_x + x_offset

    start_y = target_y - y_offset
    if start_y < 48:
        start_y = target_y + y_offset

    return (
        _clamp(start_x, 20, width - 40),
        _clamp(start_y, 48, height - 32),
    )


def _draw_label(frame, label: str, x: int, y: int) -> None:
    height, width = frame.shape[:2]
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return

    font = _load_label_font(ImageFont, _clamp(width // 44, 18, 26))
    image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image)
    text_bbox = draw.textbbox((0, 0), label, font=font)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    padding_x = 9
    padding_y = 7
    x = _clamp(x, 8, width - text_w - padding_x * 2 - 8)
    y = _clamp(y, 8, height - text_h - padding_y * 2 - 8)

    draw.rounded_rectangle(
        (x, y, x + text_w + padding_x * 2, y + text_h + padding_y * 2),
        radius=4,
        fill=(220, 0, 0),
    )
    draw.text((x + padding_x, y + padding_y), label,
              font=font, fill=(255, 255, 255))
    frame[:, :] = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)


def _load_label_font(image_font, size: int):
    font_candidates = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    ]
    for font_path in font_candidates:
        if font_path.exists():
            return image_font.truetype(str(font_path), size=size)
    return image_font.load_default()


def _clamp(value: int, lower: int, upper: int) -> int:
    if upper < lower:
        return lower
    return max(lower, min(value, upper))


def _normalize_language(language: str | None) -> str:
    return "en" if str(language or "").strip().lower().startswith("en") else "vi"


def _serialize_error(error: dict, language: str = "vi") -> dict:
    copy = LANGUAGE_COPY[_normalize_language(language)]
    error_type = error["type"]
    payload = {
        "type": error_type,
        "label": copy["labels"].get(error_type, error["message"]),
        "detail": copy["details"].get(error_type, copy["labels"].get(error_type, error["message"])),
        "message": copy["details"].get(error_type, copy["labels"].get(error_type, error["message"])),
        "severity": error["severity"],
        "guidance": copy["guidance"].get(error_type, copy["default_guidance"]),
        "arrow_label": copy["arrow_labels"].get(error_type, copy["technical_error"]),
    }
    if error.get("frames"):
        payload["frames"] = [int(frame) for frame in error["frames"]]
    if error.get("coverage") is not None:
        payload["coverage_pct"] = round(float(error["coverage"]) * 100, 1)
    for field in ("observed", "threshold", "margin"):
        if error.get(field) is not None:
            payload[field] = round(float(error[field]), 4)
    return payload


def _rep_status_label(score: float, errors: list[dict], language: str = "vi") -> str:
    copy = LANGUAGE_COPY[_normalize_language(language)]
    if errors:
        return copy["has_error"]
    return copy["correct_form"]


def _rep_status_tone(score: float, errors: list[dict]) -> str:
    if errors:
        return "danger"
    return "good"


def _rep_feedback(errors: list[dict], language: str = "vi") -> str:
    copy = LANGUAGE_COPY[_normalize_language(language)]
    if not errors:
        return copy["feedback_good"]

    segments = []
    for index, error in enumerate(errors[:2], start=1):
        label = error.get("label", copy["technical_error"])
        detail = error.get("detail", label)
        guidance = error.get(
            "guidance", copy["default_guidance"])
        prefix = copy["primary_error"] if index == 1 else copy["extra_error"]
        detail_prefix = copy["error_detail"] if index == 1 else copy["extra_error_detail"]
        guidance_prefix = copy["fix"] if index == 1 else copy["extra_fix"]
        if index == 1:
            segments.append(copy["coach_error"])
        segments.append(f"{prefix}: {label}")
        segments.append(f"{detail_prefix}: {detail}")
        segments.append(f"{guidance_prefix}: {guidance}")
    return "\n".join(segments)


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
    language: str = "vi",
) -> str:
    copy = LANGUAGE_COPY[_normalize_language(language)]
    if not rep_results:
        return copy["no_valid_rep"]

    trailing_drop = rep_results[-1]["score"] < rep_results[0]["score"] - 0.1
    strongest_rep = max(rep_results, key=lambda rep: rep["score"])

    segments = [copy["summary_completed"].format(total_reps=total_reps)]
    if total_reps < target_reps:
        segments[0] += copy["summary_below_target"].format(target_reps=target_reps)
    else:
        segments[0] += copy["summary_completed_period"]

    if overall_score >= 0.88:
        segments.append(copy["summary_high"])
    elif overall_score >= 0.75:
        segments.append(copy["summary_medium"])
    else:
        segments.append(copy["summary_low"])

    if main_errors:
        top_error, count = main_errors.most_common(1)[0]
        segments.append(
            copy["summary_top_error"].format(
                label=copy["labels"].get(top_error, top_error).lower(),
                count=count,
            )
        )

    if trailing_drop:
        segments.append(copy["summary_trailing_drop"])
    else:
        segments.append(copy["summary_best_rep"].format(
            rep_num=strongest_rep["rep_num"],
            score_pct=strongest_rep["score_pct"],
        ))

    return " ".join(segments)


def _safe_relative_path(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def _project_relative_path(path: Path) -> str:
    try:
        return path.relative_to(BASE_DIR).as_posix()
    except ValueError:
        return path.as_posix()
