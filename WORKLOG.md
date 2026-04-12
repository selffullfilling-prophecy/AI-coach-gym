### Sprint 1 — 02/04 → 05/04/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Ổn định đội hình Team 023 | Cả nhóm | 03/04 | ✅ Xong |
| Brainstorm và thảo luận đề tài | Cả nhóm | 05/04 | 🔄 Đang làm |
| Làm báo cáo nộp cho mentor Duty | Cả nhóm | 04/04 | 🔄 Đang làm |

## Phân công công việc

### Sprint 2 — 06/04 → 12/04/2026

| Task | Người làm | Deadline | Trạng thái |
|---|---|---|---|
| Thử nghiệm core function (video comparison) | Cả nhóm | 10/04 | ✅ Xong |
| Tìm hiểu model, phát triển module LLM sinh comment | Cả nhóm | 11/04 | 🔄 Đang làm |
| Tích hợp Auto-logging Hook cho Antigravity | Lê Hồng Anh | 12/04 | ✅ Xong |
| Cập nhật JOURNAL.md và WORKLOG.md | Hoàng Đức Hưng | 12/04 | ✅ Xong |
| Nghiên cứu và triển khai thử nghiệm 1 số phương pháp| Lê Hoàng Long | 12/04 | ✅ Xong |
---

## Quyết định kỹ thuật (ADRs)

### [ADR-1] Sử dụng Workspace Rules để Auto-log cho Antigravity — 12/04/2026

**Bối cảnh:** Cần tự động ghi lịch sử chat (prompt/response) vào file `session.jsonl` để nộp bài, nhưng Antigravity không hỗ trợ file `hooks.json` như Cursor.

**Các lựa chọn đã xem xét:**
- **Option A (Thủ công):** User tự copy log vào file. (Dễ quên, không hiệu quả).
- **Option B (Workspace Rules):** Tạo rule Markdown ép AI tự thực thi lệnh `echo` và pipe vào script Python.

**Quyết định:** Chọn **Option B** vì đảm bảo tính tự động hoàn toàn, không phụ thuộc vào trí nhớ của thành viên.

**Hệ quả:** Phải cấu hình thêm file `.agents/rules/log_hook.md` và chỉnh sửa script `log_hook.py` để parse dữ liệu từ Antigravity.

---