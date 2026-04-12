# AI Sports Coach - Taekwondo Biomechanics Analysis

Ứng dụng sử dụng AI để phân tích và hướng dẫn tập luyện Taekwondo thông qua video.

## Tính năng
- Trích xuất khung xương 3D (33 điểm) và bàn tay bằng MediaPipe Holistic.
- Đồng bộ hóa động tác giữa người dùng và chuyên gia bằng thuật toán DTW.
- Tính toán góc sinh cơ học (Biomechanics) để phát hiện lỗi sai.
- Video Overlay: Chồng hình và khoanh đỏ vị trí lỗi trực quan.

## Cài đặt

1. Cài đặt các thư viện cần thiết:
```bash
pip install -r requirements.txt
```

2. Chạy ứng dụng Streamlit:
```bash
streamlit run app.py
```

## Cấu trúc dự án
- `src/core/pose.py`: Xử lý AI nhận diện khung xương.
- `src/core/compare.py`: Thuật toán so sánh và đồng bộ hóa.
- `src/core/overlay.py`: Engine vẽ và chồng video.
- `src/core/preprocess_reference.py`: Công cụ tạo dữ liệu mẫu từ video chuyên gia.
