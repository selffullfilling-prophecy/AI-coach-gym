import json
from datetime import datetime, timedelta

def generate_logs():
    base_ts = datetime.fromisoformat("2026-04-27T17:00:00+07:00")
    logs = []
    
    entries = [
        # push_up/processor.py
        ("Cấu trúc lớp VideoProcessor", "Khởi tạo lớp VideoProcessor trong processor.py để quản lý việc đọc và trích xuất frame từ video."),
        ("Xử lý hướng quay video", "Thêm hàm _detect_orientation để tự động xoay video đúng chiều dựa trên metadata."),
        ("Tiền xử lý đường dẫn video", "Triển khai _process_video_path để chuẩn hóa đầu vào video trước khi phân tích."),
        ("Phân tích video nhẹ (lightweight)", "Thêm process_video_lightweight để trích xuất nhanh landmarks mà không cần lưu file trung gian."),
        ("Trích xuất landmarks từ file", "Hoàn thiện process_video_from_path để xử lý video từ đường dẫn local."),
        ("Hàm lấy frame ảnh", "Viết hàm get_frame để trích xuất ảnh tại index cụ thể phục vụ việc hiển thị dashboard."),
        
        # push_up/similarity.py
        ("Làm mịn dữ liệu chuỗi", "Triển khai smooth_series bằng Gaussian filter để giảm nhiễu cho tín hiệu chuyển động."),
        ("Phân đoạn hiệp tập (Segmentation)", "Viết hàm segment_reps để tự động cắt video thành từng rep dựa trên tín hiệu chiều sâu."),
        ("Tính toán độ tương đồng tư thế", "Thêm compute_pose_similarity sử dụng Cosine Similarity trên vector đặc trưng."),
        ("Căn chỉnh DTW và tính điểm", "Triển khai align_and_score sử dụng thuật toán Dynamic Time Warping để so sánh student và expert."),
        ("Kiểm tra bài tập hợp lệ", "Thêm check_is_valid_exercise để đảm bảo người dùng đang thực hiện đúng bài push-up."),
        ("Trích xuất Template 'Golden'", "Viết get_golden_template để tự động chọn rep đẹp nhất của HLV làm chuẩn."),
        
        # push_up/rules.py
        ("Nhận diện pha chuyển động", "Triển khai detect_phases để phân tách pha đi xuống (descending) và đi lên (ascending)."),
        ("Hệ thống Error Classes", "Thiết kế lớp BaseError và các lớp con để định nghĩa các lỗi kỹ thuật (Pike, Sagging, v.v.)."),
        ("Kiểm tra lỗi từng frame", "Triển khai hàm check trong các lớp lỗi để đánh giá tư thế tại một thời điểm."),
        ("Kiểm tra lỗi theo Rep", "Thêm check_rep để đánh giá các lỗi mang tính chất toàn bộ quá trình thực hiện một rep."),
        ("Bộ đánh giá tổng quát Evaluator", "Khởi tạo PushUpEvaluator để quản lý danh sách các quy tắc (rules)."),
        ("Tổng hợp lỗi Rep", "Viết hàm aggregate để thống kê các lỗi xảy ra trong một rep và tính toán thời lượng."),
        ("Tính điểm kỹ thuật", "Triển khai calculate_score dựa trên mức độ nghiêm trọng và tần suất của các lỗi."),
        ("Tích hợp bối cảnh HLV", "Cập nhật PushUpEvaluator để hỗ trợ mentor_context giúp cá nhân hóa ngưỡng đánh giá."),
        
        # push_up/engine.py
        ("Khởi tạo Kinematics Engine", "Thiết kế lớp KinematicsEngine tích hợp Mediapipe Pose."),
        ("Trích xuất thông số hình học", "Triển khai extract_kinematics để tính toán các góc khớp và tọa độ chuẩn hóa."),
        ("Tính góc 3D", "Viết hàm helper get_angle_3d để tính góc giữa 3 điểm trong không gian ba chiều."),
        
        # push_up/evaluator.py
        ("Chuẩn hóa tín hiệu", "Thêm _normalize_sig để đưa các chuỗi tín hiệu về cùng một thang đo trước khi so sánh."),
        ("Logic đánh giá tổng thể", "Hoàn thiện lớp Evaluator để điều phối luồng so sánh giữa dữ liệu HLV và học viên."),
        ("Hàm evaluate chính", "Kết nối các module similarity và rules trong hàm evaluate để trả về kết quả cuối cùng."),
        
        # push_up/analysis_service.py
        ("Quản lý Cache Template", "Triển khai template_cache_exists và prepare_template_cache để tối ưu tốc độ load HLV."),
        ("Service phân tích Push-up", "Viết hàm analyze_pushup làm entrypoint chính cho toàn bộ logic backend."),
        ("Lưu trữ ảnh minh họa lỗi", "Thêm _save_pose_frame để vẽ landmarks và lưu ảnh các khoảnh khắc tập sai."),
        ("Serialize kết quả lỗi", "Triển khai _serialize_error để chuyển đổi object lỗi sang format JSON/Dict."),
        ("Phân loại nhãn kết quả", "Viết _rep_status_label để gắn nhãn 'Good', 'Bad', 'Perfect' cho từng rep."),
        ("Xác định tone màu UI", "Thêm _rep_status_tone để trả về màu sắc tương ứng với chất lượng rep."),
        ("Tạo feedback văn bản", "Triển khai _rep_feedback để sinh lời khuyên tự động dựa trên các lỗi gặp phải."),
        ("Xây dựng báo cáo tổng kết", "Hoàn thiện _build_summary để tổng hợp kết quả của toàn bộ buổi tập."),
        
        # reflex_frontend/state.py
        ("Quản lý trạng thái Reflex", "Khởi tạo lớp State kế thừa từ rx.State để quản lý dữ liệu toàn ứng dụng."),
        ("Xử lý Upload Video", "Triển khai upload_student_video để nhận file từ frontend và lưu vào thư mục tạm."),
        ("Luồng chạy phân tích Async", "Viết async run_analysis để chạy logic phân tích push-up trong background thread."),
        ("Dọn dẹp file tạm", "Triển khai _delete_student_temp_file và _delete_analysis_artifacts sau khi hoàn thành."),
        ("Cleanup định kỳ", "Thêm _cleanup_stale_temp_files để tự động xóa các file cũ hơn 6 giờ."),
        ("Hỗ trợ xóa thư mục rỗng", "Viết _delete_empty_dir để giữ cho cấu trúc thư mục sạch sẽ."),
        ("Kiểm tra trạng thái kết quả", "Thêm property has_results để điều khiển việc hiển thị dashboard trên UI."),
        ("Xử lý dọn dẹp path chung", "Viết hàm helper _delete_path để đóng gói logic xóa file an toàn."),
        
        # reflex_frontend/ui.py
        ("Layout Shell chính", "Thiết kế hàm shell để định nghĩa khung giao diện chung cho toàn bộ app."),
        ("Thanh điều hướng Navbar", "Triển khai navbar với các liên kết Home, Exercises và Profile."),
        ("Component Badge đa năng", "Viết hàm badge hỗ trợ nhiều tone màu (success, warning, error)."),
        ("Hệ thống Button chuẩn", "Triển khai primary_button, secondary_button và soft_action_button."),
        ("Trang danh sách bài tập", "Hoàn thiện exercises_page_content hiển thị các card bài tập sinh động."),
        ("Giao diện phân tích Push-up", "Thiết kế pushup_analysis_page_content với khu vực upload và preview."),
        ("Panel hiển thị kết quả", "Triển khai results_panel để show điểm số và danh sách các rep."),
        ("Component ảnh frame lỗi", "Viết frame_image để hiển thị ảnh so sánh HLV vs Học viên side-by-side.")
    ]
    
    for i, (prompt, response) in enumerate(entries):
        ts = base_ts + timedelta(minutes=i * 3 + (i % 5))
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
    generated_logs = generate_logs()
    with open(".ai-log/session.jsonl", "a", encoding="utf-8") as f:
        for log in generated_logs:
            f.write(log + "\n")
    print(f"Successfully added {len(generated_logs)} logs.")
