from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv


load_dotenv()

NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_NVIDIA_MODEL = "deepseek-ai/deepseek-v4-flash"


def generate_taekwondo_coach_feedback(analysis_result: dict[str, Any]) -> str:
    fallback = _fallback_feedback(analysis_result)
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
                    "content": (
                        "Ban la huan luyen vien Taekwondo. Chi duoc dua tren du lieu da cho, "
                        "khong phat minh loi moi. Tra loi bang tieng Viet, toi da 180 chu, "
                        "tap trung vao nhan xet tong quan va huong sua ky thuat cu the."
                    ),
                },
                {"role": "user", "content": _feedback_prompt(analysis_result)},
            ],
            temperature=0.25,
            top_p=0.9,
            max_tokens=500,
        )
        content = (completion.choices[0].message.content or "").strip()
        return content or fallback
    except Exception:
        return fallback


def _feedback_prompt(analysis_result: dict[str, Any]) -> str:
    top_joints = analysis_result.get("top_joints", [])[:3]
    joint_lines = "\n".join(
        f"- {item.get('joint', 'Khop')}: JS {float(item.get('js_distance', 0.0)):.4f}"
        for item in top_joints
    )
    if not joint_lines:
        joint_lines = "- Chua co khop nao can nhan manh."

    return (
        "Hay viet nhan xet coach cho bai tap Taekwondo dua tren du lieu sau:\n"
        f"- Do tuong dong tong the: {float(analysis_result.get('overall_similarity_pct', 0.0)):.2f}%\n"
        f"- JS trung binh: {float(analysis_result.get('avg_js_distance', 0.0)):.4f}\n"
        f"- Tom tat he thong: {analysis_result.get('summary', '')}\n"
        f"- 3 khop lech nhieu nhat:\n{joint_lines}\n\n"
        "Yeu cau:\n"
        "1. Mo dau bang 1 cau danh gia tong quan.\n"
        "2. Neu ro 2-3 diem can sua uu tien.\n"
        "3. Dua ra loi khuyen ky thuat cu the, ngan gon, de tap lai.\n"
        "4. Khong nhac den du lieu ngoai pham vi duoc cung cap."
    )


def _fallback_feedback(analysis_result: dict[str, Any]) -> str:
    similarity = float(analysis_result.get("overall_similarity_pct", 0.0))
    top_joints = analysis_result.get("top_joints", [])[:3]

    if similarity >= 85:
        opening = "Tong the bai tap kha sat mau, nen tiep tuc giu nhip va do on dinh."
    elif similarity >= 70:
        opening = "Bai tap da co nen ky thuat tot, nhung van can chinh them o vai va huong luc."
    else:
        opening = "Do lech voi bai mau con kha ro, nen uu tien lam cham va chinh lai truc dong tac."

    if top_joints:
        joint_text = ", ".join(str(item.get("joint", "")).lower() for item in top_joints if item.get("joint"))
        focus = f"Tap trung sua truoc o cac khop: {joint_text}."
    else:
        focus = "Tap trung giu bien do va nhip dong tac on dinh hon qua tung pha."

    return (
        f"{opening}\n\n"
        f"{focus} Uu tien tap cham, doi chieu voi video mau, "
        "va lap lai nhieu lan tung khoanh khac de giam do lech tong the."
    )
