from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv


load_dotenv()

NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_NVIDIA_MODEL = "deepseek-ai/deepseek-v4-flash"

FEEDBACK_COPY = {
    "vi": {
        "system": (
            "Bạn là huấn luyện viên Taekwondo. Chỉ dựa trên dữ liệu được cung cấp, "
            "không tự phát minh lỗi mới. Trả lời bằng tiếng Việt, tối đa 180 từ, "
            "tập trung vào nhận xét tổng quan và hướng sửa kỹ thuật cụ thể."
        ),
        "joint_fallback": "- Chưa có khớp nào cần nhấn mạnh.",
        "prompt": (
            "Hãy viết nhận xét coach cho bài tập Taekwondo dựa trên dữ liệu sau:\n"
            "- Độ tương đồng tổng thể: {similarity:.2f}%\n"
            "- JS trung bình: {avg_js:.4f}\n"
            "- Tóm tắt hệ thống: {summary}\n"
            "- 3 khớp lệch nhiều nhất:\n{joint_lines}\n\n"
            "Yêu cầu:\n"
            "1. Mở đầu bằng 1 câu đánh giá tổng quan.\n"
            "2. Nêu rõ 2-3 điểm cần sửa ưu tiên.\n"
            "3. Đưa ra lời khuyên kỹ thuật cụ thể, ngắn gọn, dễ tập lại.\n"
            "4. Không nhắc đến dữ liệu ngoài phạm vi được cung cấp."
        ),
        "high": "Tổng thể bài tập khá sát mẫu, nên tiếp tục giữ nhịp và độ ổn định.",
        "medium": "Bài tập đã có nền kỹ thuật tốt, nhưng vẫn cần chỉnh thêm ở vài pha và hướng lực.",
        "low": "Độ lệch với bài mẫu còn khá rõ, nên ưu tiên làm chậm và chỉnh lại trục động tác.",
        "focus_joints": "Tập trung sửa trước ở các khớp: {joints}.",
        "focus_general": "Tập trung giữ biên độ và nhịp động tác ổn định hơn qua từng pha.",
        "closing": "Ưu tiên tập chậm, đối chiếu với video mẫu, và lặp lại từng khoảnh khắc để giảm độ lệch tổng thể.",
        "joint_default": "Khớp",
    },
    "en": {
        "system": (
            "You are a Taekwondo coach. Use only the provided data and do not invent new issues. "
            "Reply in English, up to 180 words, focused on the overall assessment and concrete technical corrections."
        ),
        "joint_fallback": "- No specific joint needs emphasis yet.",
        "prompt": (
            "Write coach feedback for this Taekwondo analysis using the data below:\n"
            "- Overall similarity: {similarity:.2f}%\n"
            "- Average JS distance: {avg_js:.4f}\n"
            "- System summary: {summary}\n"
            "- Top 3 highest-deviation joints:\n{joint_lines}\n\n"
            "Requirements:\n"
            "1. Start with one overall assessment sentence.\n"
            "2. Clearly name 2-3 priority corrections.\n"
            "3. Give concrete, concise technique advice that is easy to practice.\n"
            "4. Do not mention data outside the provided analysis."
        ),
        "high": "Overall, the movement is close to the sample, so keep the rhythm and stability.",
        "medium": "The technique has a solid base, but a few phases and force directions still need correction.",
        "low": "The movement still differs clearly from the sample, so slow down and rebuild the movement line.",
        "focus_joints": "Focus first on these joints: {joints}.",
        "focus_general": "Focus on keeping range of motion and rhythm steadier through each phase.",
        "closing": "Practice slowly, compare against the sample video, and repeat each moment to reduce the overall deviation.",
        "joint_default": "Joint",
    },
}


def generate_taekwondo_coach_feedback(analysis_result: dict[str, Any], language: str | None = None) -> str:
    language = _normalize_language(language or str(analysis_result.get("language") or "vi"))
    fallback = _fallback_feedback(analysis_result, language)
    api_key = os.getenv("NVIDIA_API_KEY", "").strip()
    if not api_key or api_key == "nvapi-...":
        return fallback

    try:
        from openai import OpenAI

        client = OpenAI(
            base_url=os.getenv("NVIDIA_BASE_URL", NVIDIA_BASE_URL),
            api_key=api_key,
        )
        model = os.getenv("NVIDIA_MODEL", DEFAULT_NVIDIA_MODEL)
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": FEEDBACK_COPY[language]["system"],
                },
                {"role": "user", "content": _feedback_prompt(analysis_result, language)},
            ],
            temperature=0.25,
            top_p=0.9,
            max_tokens=500,
        )
        content = (completion.choices[0].message.content or "").strip()
        return content or fallback
    except Exception:
        return fallback


def _feedback_prompt(analysis_result: dict[str, Any], language: str) -> str:
    copy = FEEDBACK_COPY[_normalize_language(language)]
    top_joints = analysis_result.get("top_joints", [])[:3]
    joint_lines = "\n".join(
        f"- {item.get('joint', copy['joint_default'])}: JS {float(item.get('js_distance', 0.0)):.4f}"
        for item in top_joints
    )
    if not joint_lines:
        joint_lines = copy["joint_fallback"]

    return copy["prompt"].format(
        similarity=float(analysis_result.get("overall_similarity_pct", 0.0)),
        avg_js=float(analysis_result.get("avg_js_distance", 0.0)),
        summary=analysis_result.get("summary", ""),
        joint_lines=joint_lines,
    )


def _fallback_feedback(analysis_result: dict[str, Any], language: str) -> str:
    copy = FEEDBACK_COPY[_normalize_language(language)]
    similarity = float(analysis_result.get("overall_similarity_pct", 0.0))
    top_joints = analysis_result.get("top_joints", [])[:3]

    if similarity >= 85:
        opening = copy["high"]
    elif similarity >= 70:
        opening = copy["medium"]
    else:
        opening = copy["low"]

    if top_joints:
        joint_text = ", ".join(str(item.get("joint", "")).lower() for item in top_joints if item.get("joint"))
        focus = copy["focus_joints"].format(joints=joint_text)
    else:
        focus = copy["focus_general"]

    return (
        f"{opening}\n\n"
        f"{focus} {copy['closing']}"
    )


def _normalize_language(language: str | None) -> str:
    return "en" if str(language or "").lower().startswith("en") else "vi"
