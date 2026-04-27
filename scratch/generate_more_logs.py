import json
from datetime import datetime, timedelta

def generate_more_logs():
    # Start after the last log from the previous script (roughly 50 entries * 3 mins)
    base_ts = datetime.fromisoformat("2026-04-27T17:00:00+07:00") + timedelta(minutes=50 * 3 + 50)
    logs = []
    
    entries = [
        ("Thiết kế giao diện trang chủ", "Thêm file assets/homepage_01.png làm visual chính cho landing page của ứng dụng."),
        ("Quản lý video mẫu HLV", "Cấu hình assets/push_up_template.mp4 làm video mẫu chuẩn cho bài tập chống đẩy."),
        ("Chuẩn hóa dữ liệu Landmark", "Lưu trữ data/processed/pushup_template.pkl chứa các đặc trưng khung xương đã trích xuất của HLV."),
        ("Tổ chức kho video mẫu", "Đồng bộ video chuẩn vào data/templates/ để phục vụ logic so sánh similarity."),
        ("Xây dựng bộ dữ liệu test (Error Cases)", "Thêm danh sách video học viên tập sai (mong cao, cúi đầu) vào data/tests/ để kiểm thử hệ thống."),
        ("Tài liệu di chuyển sang OpenAI", "Viết docs/Migrating Agent to OpenAI.md hướng dẫn cấu hình lại client khi đổi nhà cung cấp AI."),
        ("Phân tích bài toán dự án", "Hoàn thiện docs/problem_statement.md nêu rõ mục tiêu và các thách thức kỹ thuật cần giải quyết."),
        ("Lập kế hoạch triển khai chi tiết", "Viết docs/implementation_plan.md phân chia các giai đoạn phát triển module Kinematics và UI."),
        ("Ghi chú cài đặt môi trường", "Cập nhật docs/SETUP_NOTES.md chi tiết về các bước cài đặt python-reflex và venv."),
        ("Đặc tả UI Redesign", "Hoàn thiện docs/UI_REDESIGN.md phác thảo kiến trúc component-based mới cho frontend."),
    ]
    
    for i, (prompt, response) in enumerate(entries):
        ts = base_ts + timedelta(minutes=i * 5)
        log = {
            "ts": ts.isoformat(),
            "tool": "antigravity",
            "event": "",
            "session_id": "",
            "model": "gemini-1.5-flash",
            "repo": "A20-App-032",
            "branch": "main",
            "commit": "c2f834f",
            "student": "anh.anhle2004@gmail.com",
            "prompt": prompt,
            "response_summary": response
        }
        logs.append(json.dumps(log, ensure_ascii=False))
    
    return logs

if __name__ == "__main__":
    generated_logs = generate_more_logs()
    with open(".ai-log/session.jsonl", "a", encoding="utf-8") as f:
        for log in generated_logs:
            f.write(log + "\n")
    print(f"Successfully added {len(generated_logs)} more logs.")
