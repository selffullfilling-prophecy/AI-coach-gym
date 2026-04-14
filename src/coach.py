import logging
from openai import OpenAI
from .config import OPENAI_API_KEY, DEFAULT_MODEL

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Bạn là một chuyên gia võ thuật Taekwondo (Tam đẳng huyền đai trở lên). 
Nhiệm vụ của bạn là đưa ra những lời khuyên chuyên môn để giúp học viên cải thiện kỹ thuật dựa trên dữ liệu phân tích sinh cơ học từ video.
Hãy đưa ra nhận xét bằng tiếng Việt, súc tích, chuyên nghiệp và đầy tính khích lệ.
Tập trung vào các bộ phận có độ lệch cao (lỗi)."""

def get_coaching_feedback(score, avg_errors, feature_labels):
    """
    Tạo phản hồi từ chuyên gia AI dựa trên dữ liệu phân tích.
    
    Args:
        score: Điểm tổng thể (0-100)
        avg_errors: List chứa sai số trung bình cho mỗi tính năng (góc khớp/vị trí)
        feature_labels: Dict mapping index sang tên bộ phận
        
    Returns:
        Xâu văn bản chứa lời khuyên của chuyên gia.
    """
    if not OPENAI_API_KEY:
        return "⚠️ OpenAI API Key chưa được cấu hình. Vui lòng kiểm tra file .env."

    client = OpenAI(api_key=OPENAI_API_KEY)
    
    # Chuẩn bị dữ liệu cho AI
    error_summary = []
    for i, err in enumerate(avg_errors):
        label = feature_labels.get(i, f"Bộ phận {i}")
        status = "Tốt" if err < 30 else "Trung bình" if err < 60 else "Cần cải thiện nhiều"
        error_summary.append(f"- {label}: Độ lệch trung bình {err:.1f}° ({status})")
    
    error_details = "\n".join(error_summary)
    
    user_prompt = f"""
Dữ liệu phân tích kỹ thuật học viên:
- Điểm chính xác tổng thể: {score:.1f}/100
- Chi tiết độ lệch theo từng bộ phận:
{error_details}

Dựa trên dữ liệu trên, hãy đưa ra:
1. Nhận xét tổng quát về bài thực hiện.
2. 2-3 điểm cụ thể nhất cần sửa đổi ngay lập tức để tăng độ chính xác so với video mẫu.
3. Đề xuất 1-2 bài tập bổ trợ cụ thể để khắc phục các lỗi lớn nhất (ghi rõ thời lượng tập luyện ví dụ: 10-15 phút mỗi ngày trong 1 tuần).
4. Một lời khuyên ngắn gọn để giữ vững tinh thần tập luyện.
"""

    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error calling OpenAI: {e}")
        return f"Không thể lấy tư vấn từ AI: {str(e)}"
