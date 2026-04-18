import logging
from .gemini_client import gemini_client

logger = logging.getLogger(__name__)

# Balanced prompt: concise but MUST include all sections
SYSTEM_PROMPT = """Bạn là huấn luyện viên võ thuật chuyên nghiệp. 
Nhiệm vụ: Phân tích kết quả tập luyện và đưa ra lời khuyên ngắn gọn.
Yêu cầu bắt buộc phải có đầy đủ 4 phần sau:
1. Nhận xét: (1 câu đánh giá chung)
2. Phân tích lỗi: (Liệt kê 2 lỗi chính và cách khắc phục súc tích)
3. Bài tập bổ trợ: (Tên bài tập và thời lượng)
4. Lời khuyên: (1 câu thúc đẩy tinh thần)

Lưu ý: Tổng bài viết không quá 150 chữ. Trình bày bằng gạch đầu dòng rõ ràng."""

def get_coaching_feedback(score, avg_errors, feature_labels):
    """
    Tạo phản hồi súc tích nhưng đầy đủ 4 phần.
    """
    error_summary = []
    # Identify top 2 errors
    sorted_indices = sorted(range(len(avg_errors)), key=lambda i: avg_errors[i], reverse=True)
    
    for i in sorted_indices[:2]:
        err = avg_errors[i]
        if err > 15: # Lowered threshold to ensure we have errors to talk about
            label = feature_labels.get(i, f"Bộ phận {i}")
            error_summary.append(f"- {label}: Sai lệch {err:.1f}°")
    
    error_details = "\n".join(error_summary)
    
    user_prompt = f"""
Điểm số: {score:.1f}/100.
Dữ liệu sai lệch:
{error_details}

Hãy thực hiện phân tích ngay (không chào hỏi):
"""

    try:
        response = gemini_client.generate_content(
            prompt=user_prompt,
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
            max_output_tokens=1024
        )
        return response.text if response.text else "AI không đưa ra được nhận xét."
    except Exception as e:
        logger.error(f"Error calling Gemini in coach: {e}")
        return f"Không thể lấy tư vấn từ AI: {str(e)}"
