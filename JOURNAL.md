### Tuần 1 — 03/04/2026 - 05/04/2026

**Thành viên:** Lê Hoàng Long, Lê Hồng Anh, Hoàng Đức Hưng

#### Đã làm
- Đã chốt và ổn định được đội hình thành viên của team.

#### Khó nhất tuần này
- Tiềm kiếm, ổn định thành viên và lựa chọn đề tài phù hợp.

#### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Gemini | Tóm tắt, giải thích các việc cần làm như Daily Standup, Weekly Update | Đọc hiểu nhanh hơn nhờ tóm tắt, giảm thời gian đọc hiểu |

#### Học được
- Cách làm Weekly Update trên Discord và github thì qua Journal và Worklog ngay từ những ngày đầu.

#### Nếu làm lại, sẽ làm khác
- Chưa có dự định làm lại khác

#### Kế hoạch tuần tới
- Xác định rõ bài toán, nghiên cứu người dùng và thiết kế kiến trúc hệ thống.

## Tuần 2 — 06/04/2026 - 12/04/2026

**Thành viên:** Lê Hoàng Long, Lê Hồng Anh, Hoàng Đức Hưng

### Đã làm
- Thử nghiệm thành công core function: phát hiện và đánh giá sự khác nhau giữa video mẫu và video truy vấn. 
- Thiết lập thành công hệ thống Auto-logging cho Antigravity Agent thông qua Workspace Rules để tự động nộp log.

### Khó nhất tuần này
- Lựa chọn và thiết kế model phù hợp để đưa ra các bình luận (comments) chính xác và tự nhiên dựa trên kết quả so sánh video truy vấn.
- Cấu hình hook cho Antigravity: Do công cụ này không dùng file config JSON truyền thống, nhóm đã phải nghiên cứu cách dùng file Markdown Rule để kích hoạt lệnh bash ngầm.

### AI tool đã dùng
| Tool | Dùng để làm gì | Kết quả |
|---|---|---|
| Antigravity | Code core function so sánh video | Đã chạy được prototype cơ bản |
| Gemini | Hướng dẫn cấu hình Auto-log và debug lệnh bash | Hệ thống log hoạt động 100% |

### Học được
- Cách trích xuất đặc trưng (features) từ video để so sánh hiệu quả hơn.
- Hiểu sâu về cơ chế Workspace Rules của Antigravity để tự động hóa quy trình làm việc.

### Kế hoạch tuần tới
- Hoàn thiện module LLM để sinh comment tự động.
- Tích hợp module so sánh video vào Agent loop chính.