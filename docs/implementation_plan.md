# Kế hoạch Thực thi Dự án: Huấn luyện viên thể thao AI (Taekwondo)

Dựa trên yêu cầu từ `problem_statement.md`, dưới đây là bản phân tích và kế hoạch xây dựng phần mềm chi tiết.

## 1. Tổng quan Dự án (Project Overview)
- **Sản phẩm:** Ứng dụng Web/Mobile Web hỗ trợ sinh viên Taekwondo tự luyện tập bài quyền thông qua việc so sánh đối chiếu với video chuẩn.
- **Công nghệ cốt lõi (Core Tech):** 
  - **AI / Computer Vision:** MediaPipe Holistic/Pose & Hand (cho khả năng nhận diện bộ khung xương cơ thể 33 điểm và chi tiết cử động các khớp bàn tay/ngón tay).
  - **Logic so sánh:** Biomechanics analysis (tính toán Vector, góc giữa các khớp như Cùi chỏ, Vai, Đầu gối, Hông, và chi tiết cấu hình Bàn tay).
  - **Video Processing:** OpenCV / Video overlay engine (Kỹ thuật gióng lề khung xương, vẽ đè khung xương hoặc overlay 2 video lên nhau, xuất video kết quả).
  - **Frontend / Giao diện người dùng:** Streamlit (phiên bản responsive hỗ trợ giao diện Mobile).
  - **Ngôn ngữ / Môi trường:** Python 3.14.

## 2. Kiến trúc Hệ thống (System Architecture)

```mermaid
graph TD
    A[Người dùng - Mobile Web] -->|Upload Video| B(Streamlit App / Frontend)
    B -->|Tiền xử lý| C[Hệ thống Phân tích Video cốt lõi]
    
    subgraph AI/CV Core
        C --> D{Trích xuất Landmark}
        D -->|Video User| E[MediaPipe Pose]
        D -->|Video Mẫu| F[MediaPipe Pose/Cache DB]
        E --> G[Biomechanics Matcher]
        F --> G
        G -->|Dynamic Time Warping / Angle Compare| H[Tính toán Độ Lệch %]
    end
    
    H --> I[Video Engine - Overlay]
    I -->|Frames| J[Tạo Video Kết quả MP4]
    J --> B
    B -->|Hiển thị Video & Metrics| A
```

## 3. Lộ trình Triển khai (Implementation Phases)

### Giai đoạn 1: Chuẩn bị Môi trường & Khai phá dữ liệu (Setup & Data Pre-processing)
- Thiết lập môi trường Python 3.14, cài đặt các thư viện: `mediapipe`, `opencv-python`, `numpy`, `streamlit`, `scipy`.
- **Dữ liệu Video Mẫu:** Chuẩn bị tối thiểu một vài video thực hiện bài quyền Taekwondo (phân giải ổn định, FPS chuẩn).
- **Trích xuất thông số Mẫu:** Viết một script chạy MediaPipe để lấy ra toàn bộ tọa độ các khớp xương theo từng frame của video mẫu và lưu dưới dạng JSON/CSV hoặc Numpy Array để tải nhanh ở lần đối chiếu sau.

### Giai đoạn 2: Xây dựng Bộ Module Phân tích Cốt lõi (Core AI & Biomechanics Engine)
- **Module Nhận diện Khung xương:** Bọc (wrap) BlazePose để trích xuất 33 điểm tọa độ 3D.
- **Tính toán Sinh cơ học (Biomechanics):** 
  - Hàm tính toán góc giữa 3 điểm landmark (VD: vai - khuỷu tay - cổ tay).
  - Hàm chuẩn hóa khung hình (Padding/Scaling) vì chiều cao của người dùng và người mẫu trong video có thể khác nhau.
- **Thuật toán Đồng bộ hóa Video (Synchronization):** 
  - Vì thời điểm bắt đầu thực hiện bài quyền của sinh viên có thể trễ (ví dụ: đứng yên chuẩn bị ở những giây đầu tiên) và tốc độ ra đòn không khớp, cần áp dụng thuật toán tìm kiếm Frame bắt đầu (Start Frame Detection / Keypose Matching) kết hợp với **DTW (Dynamic Time Warping)** để gióng hàng chính xác 2 chuỗi video frames.

### Giai đoạn 3: Phân tích Lỗi và Overlay Video (Correction & Result Generation)
- **Scoring (Tính tỷ lệ % lỗi):**
  - Đánh giá sự khác biệt của các góc khớp so sánh với video mẫu.
  - Trung bình hóa sự khác biệt để cho ra phần trăm độ lệch tổng quan.
- **Video Overlay:** 
  - Làm mờ (alpha blending) video của sinh viên với video của chuyên gia.
  - Hiển thị thông số tĩnh (Text/HUD) và **khoanh vùng màu đỏ** trực tiếp tại vị trí khớp xương bị lỗi (ví dụ: khoanh tròn đỏ ở cánh tay nếu "Tay đang nâng quá cao") để tạo hiệu ứng trực quan rõ rệt điểm cần sửa trên khung hình.
  - Xuất frame sang file `.mp4` trả về cho UI.

### Giai đoạn 4: Giao diện Người dùng Streamlit (Frontend & Mobile Mode)
- **Giao diện chính (UI/UX):**
  - Section 1: Hướng dẫn sử dụng & Lựa chọn bài quyền Taekwondo.
  - Section 2: Upload Video (hoặc Quay video trực tiếp bằng Mobile Camera thông qua plugin Streamlit webrtc, nếu khả thi).
  - Section 3: Hiển thị thanh tiến trình xử lý (Progress bar).
  - Section 4: Màn hình Kết quả (Dashboard) bao gồm: Video Overlay (nhấn Play), Biểu đồ thể hiện độ lệch xương, Điểm tổng kết.
- Tối ưu hóa UI bằng Vanilla CSS tích hợp vào Streamlit (thông qua `st.markdown(unsafe_allow_html=True)`) giúp các layout thân thiện với màn hình dọc của Mobile.

### Giai đoạn 5: Tối ưu hóa hiệu năng & Kiểm thử (Testing & Optimization)
- Xử lý vấn đề bộ nhớ/RAM khi parse video lớn trên Streamlit. Cắt giới hạn video tải lên (VD: tối đa 60 giây / 50MB).
- Tối ưu UI/UX: Áp dụng hiệu ứng skeleton loading và UX mượt mà.
- Kiểm thử các trường hợp video chất lượng thấp, môi trường ánh sáng yếu ảnh hưởng tới BlazePose.

## 4. Cấu trúc thư mục dự kiến
```text
/
├── src/
│   ├── app.py              # File chạy chính của trang Streamlit
│   ├── core/
│   │   ├── pose.py         # MediaPipe BlazePose logic
│   │   ├── compare.py      # Logic DTW & Biomechanic Vectors
│   │   └── overlay.py      # Xử lý render OpenCV Video
│   └── data/
│       └── reference_vids/ # Chứa video chuyên nghiệp & JSON frames
├── requirements.txt
├── README.md
└── problem_statement.md
```
