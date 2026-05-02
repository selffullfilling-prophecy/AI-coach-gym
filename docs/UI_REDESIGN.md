Mục tiêu: thiết kế lại toàn bộ bố cục giao diện Reflex cho app AI Coach Gym để app trông đẹp hơn, dễ hiểu hơn, giống sản phẩm AI fitness coach hơn, nhưng PHẢI tương thích với backend/state/core hiện tại.

QUAN TRỌNG:
- Chỉ tập trung sửa giao diện.
- Không thay đổi core phân tích trong push_up/*.
- Không đổi logic MediaPipe, DTW, rule engine, VLM, template cache.
- Không đổi database schema.
- Không đổi route hiện có.
- Không đổi tên state field/event hiện có trong AnalysisState.
- Không thêm dependency mới nếu không thật sự cần.
- Không đổi upload id:
  - UPLOAD_ID = "student-upload"
  - ADMIN_TEMPLATE_UPLOAD_ID = "admin-template-upload"
- Không đổi tên field payload hiện tại như:
  - overall_score_pct
  - student_reps
  - good_reps
  - serious_reps
  - summary
  - coach_feedback
  - main_errors
  - rep_results
  - primary_error
  - rule_feedback
  - llm_feedback
  - llm_feedback_source
  - llm_feedback_error
  - student_frame_path
  - expert_frame_path
  - rule_score_pct
  - dtw_score_pct
- Đặc biệt: KHÔNG rename llm_feedback thành vlm_feedback, vì state/payload hiện tại vẫn dùng llm_feedback.

Các file chính cần sửa:
- reflex_frontend/ui.py là file chính cần redesign.
- reflex_frontend/reflex_frontend.py chỉ sửa nếu thật sự cần cập nhật import component mới.
- reflex_frontend/state.py không sửa, trừ khi cực kỳ cần thiết cho UI và không phá contract cũ.
- Không sửa push_up/*.

Bối cảnh app:
AI Coach Gym hiện là web app Reflex phân tích video hít đất. User upload video, hệ thống phân tích từng rep, chấm điểm, phát hiện lỗi như chưa hạ đủ sâu, võng lưng, cơ thể không thẳng, cúi đầu quá mức, mông quá cao. UI cần làm rõ app là gì, cách dùng thế nào, và kết quả phân tích có ý nghĩa gì.

Hiện app có route:
- /
- /exercises
- /login
- /exercises/pushup
- /admin/templates

Yêu cầu thiết kế tổng thể:
1. Giữ style sáng, hiện đại, fitness/AI coach.
2. Dùng xanh lá làm màu chính.
3. Dùng card trắng, bo góc lớn, shadow nhẹ.
4. Tăng spacing, hierarchy, readability.
5. UI phải responsive desktop/mobile.
6. Không để giao diện giống tool debug kỹ thuật.
7. Wording phải hướng tới người dùng phổ thông, không quá kỹ thuật.

========================================
PHẦN 1: DESIGN TOKENS
========================================

Trong reflex_frontend/ui.py, cập nhật hoặc mở rộng COLORS hiện có theo hướng:

- bg: #F6F8FB
- surface: #FFFFFF
- surface_soft: #F1F5F9
- border: #E2E8F0
- text: #0F172A
- muted: #64748B
- primary: #16A34A
- primary_dark: #15803D
- primary_soft: #DCFCE7
- blue/info: #2563EB
- blue_soft/info_soft: #DBEAFE
- warning: #F59E0B hoặc #B45309
- warning_soft: #FEF3C7
- danger: #DC2626
- danger_soft: #FEE2E2

Tạo các helper component nếu phù hợp:
- shell()
- navbar()
- page_header()
- section_header()
- badge()
- primary_button()
- secondary_button()
- metric_card()
- info_card()
- empty_state()
- error_card()
- loading_steps_card()

Không cần tách file nếu không muốn; có thể giữ trong ui.py nhưng code nên có nhóm rõ ràng.

========================================
PHẦN 2: NAVBAR + SHELL
========================================

Redesign navbar:
- Brand: "AI Coach Gym" thay vì chỉ "AI Coach" nếu hợp lý.
- Có icon activity/dumbbell.
- Link:
  - Trang chủ -> /
  - Bài tập -> /exercises
  - Phân tích -> /exercises/pushup
  - Admin -> /admin/templates chỉ khi AnalysisState.is_admin
- Nếu đã đăng nhập: hiển thị username + role badge + nút Đăng xuất.
- Nếu chưa đăng nhập: nút Đăng nhập nổi bật.
- Sticky top, background mờ nhẹ, border bottom nhẹ.
- Mobile-friendly: nếu chưa làm hamburger cũng được, nhưng phải wrap tốt, không vỡ layout.

Shell:
- Main container max_width khoảng 1180px.
- Padding page thoáng hơn.
- Nền bg sáng, có thể dùng radial-gradient/linear-gradient nhẹ nhưng không quá lòe loẹt.
- Thêm footer nhỏ cuối trang:
  "AI Coach Gym · Phân tích kỹ thuật hít đất bằng AI"

========================================
PHẦN 3: HOME PAGE /
========================================

Redesign home_page_content().

Mục tiêu: người dùng hiểu app làm gì trong 5 giây.

Bố cục:
1. Hero section 2 cột:
   - Trái: badge, heading, mô tả, CTA.
   - Phải: visual mockup hoặc ảnh hiện có /homepage_01.png trong card đẹp.
2. Benefit cards.
3. How it works section.
4. Demo result preview.
5. Final CTA.

Hero copy:
Heading:
"AI Coach phân tích video hít đất của bạn"

Description:
"Tải video tập luyện lên, nhận điểm kỹ thuật từng rep, phát hiện lỗi như võng lưng, mông quá cao, chưa xuống đủ sâu và nhận gợi ý sửa lỗi bằng tiếng Việt."

CTA chính:
"Phân tích video ngay" -> /exercises/pushup

CTA phụ:
"Xem bài tập" -> /exercises

Benefit cards:
- "Phát hiện lỗi kỹ thuật"
  Text: "Nhận biết các lỗi phổ biến như võng lưng, mông quá cao, chưa hạ đủ sâu."
- "Chấm điểm từng rep"
  Text: "Xem điểm số và trạng thái của từng lần hít đất."
- "Gợi ý sửa lỗi"
  Text: "Nhận hướng dẫn ngắn gọn, dễ hiểu để cải thiện form."

How it works:
4 bước:
1. Upload video
2. AI nhận diện tư thế
3. So sánh với video mẫu
4. Nhận kết quả và gợi ý sửa

Demo result preview:
Tạo card giả lập đẹp, KHÔNG cần dữ liệu backend:
- Score: 82/100
- 12 reps
- 8 rep tốt
- Lỗi chính: Mông quá cao
- Một timeline nhỏ: Rep 1 tốt, Rep 2 cần chú ý, Rep 3 có lỗi

Lưu ý:
- Không dùng dữ liệu giả này ở trang result thật, chỉ là preview trên Home.

========================================
PHẦN 4: EXERCISES PAGE /exercises
========================================

Redesign exercises_page_content().

Mục tiêu:
- User thấy bài tập đang hỗ trợ rõ ràng.
- Admin vẫn có cơ chế thêm bài tập.
- Không coi cơ chế admin thêm bài tập là lỗi UX.

Bố cục:
1. Header:
   Badge: "Bài tập"
   Heading: "Chọn bài tập để phân tích"
   Text: "Hiện tại AI Coach Gym hỗ trợ phân tích hít đất từ video."
2. Available exercise grid:
   Dùng AnalysisState.exercise_options như hiện tại.
   Giữ exercise_list_card(exercise), nhưng làm card đẹp hơn.
3. Admin add exercise panel:
   Chỉ hiện khi AnalysisState.is_admin.
   Đặt trong section riêng tên "Công cụ admin".
   Không đặt lẫn quá nổi với user flow.

Sửa wording:
- Với bài chưa available, không dùng "Chưa có core" ở UI user-facing.
- Dùng "Đang phát triển" hoặc "Sắp hỗ trợ".
- Admin panel vẫn có thể ghi kỹ thuật hơn một chút nhưng không quá thô.

========================================
PHẦN 5: PUSH-UP ANALYSIS PAGE /exercises/pushup
========================================

Redesign pushup_analysis_page_content().

Bố cục mới:
1. Page header.
2. Stepper 3 bước.
3. Main analysis grid: video mẫu + video của bạn.
4. Recording tips card.
5. Action bar.
6. Loading state hoặc error state.
7. Results dashboard nếu có kết quả.

Header copy:
Badge: "Hít đất"
Heading: "Phân tích hít đất"
Text:
"Upload video của bạn để AI Coach nhận diện tư thế, chấm điểm từng rep và chỉ ra lỗi kỹ thuật."

Stepper:
Tạo component analysis_stepper():
- Bước 1: "Xem mẫu"
- Bước 2: "Upload video"
- Bước 3: "Nhận kết quả"
Trạng thái dựa trên state hiện có:
- Chưa có video: step 1 active
- Có video nhưng chưa result: step 2 active/done
- is_processing: step 3 loading
- has_results: step 3 done
Không cần thêm state mới nếu có thể dùng has_student_video, is_processing, has_results.

Main grid:
- sample_video_card() bên trái.
- upload_video_card() bên phải.
- Desktop 2 cột, mobile 1 cột.

sample_video_card():
- Title: "Video mẫu"
- Subtitle: selected_template_title
- Badge: AnalysisState.template_status
- Video player dùng AnalysisState.selected_template_public_url như hiện tại.
- Template picker giữ nguyên logic AnalysisState.template_options và select_template().
- Với admin, giữ nút "Thêm mẫu" -> /admin/templates.

upload_video_card():
Trước upload:
- Dropzone lớn, đẹp.
- Copy:
  "Tải video hít đất lên"
  "MP4/MOV · nên quay ngang, rõ toàn thân"
  "Bấm để chọn hoặc kéo thả"
- Phải giữ rx.upload với id=UPLOAD_ID, accept hiện tại, on_drop=AnalysisState.upload_student_video(rx.upload_files(upload_id=UPLOAD_ID)).

Sau upload:
- Preview video dùng rx.get_upload_url(AnalysisState.student_video_preview_relpath) như hiện tại.
- Copy privacy:
  "Video của bạn chỉ dùng để phân tích trong phiên hiện tại và không được công khai."
- Nút "Đổi video" gọi AnalysisState.clear_student_video.

Recording tips:
Tạo tips card đẹp:
- Quay rõ toàn thân
- Đặt camera ngang thân người
- Đủ sáng, ít rung
- Không che khuất vai, hông, tay
- Thực hiện 5-10 rep rõ ràng

Action bar:
- Nếu chưa login:
  Text: "Đăng nhập để phân tích video của bạn"
  Button: "Đăng nhập" -> /login
- Nếu login nhưng chưa upload:
  Text: "Hãy tải video của bạn lên trước"
  Button "Phân tích" disabled
- Nếu đã upload:
  Text: "Sẵn sàng phân tích video"
  Button "Phân tích" gọi AnalysisState.start_analysis
- Giữ disabled=AnalysisState.analysis_disabled và loading=AnalysisState.is_processing.

Loading state:
Khi AnalysisState.is_processing:
- Hiển thị card "Đang phân tích video"
- Dùng AnalysisState.progress_label và AnalysisState.progress_value
- Có step list:
  - Kiểm tra video
  - Nhận diện tư thế
  - Tách từng rep
  - So sánh với video mẫu
  - Tạo kết quả
Có thể dùng progress_value để đánh dấu tương đối, không cần thêm state.

Error state:
Khi AnalysisState.analysis_error != "":
- Hiển thị error card đẹp.
- Title: "Không thể phân tích video"
- Body: AnalysisState.analysis_error
- Tips:
  - Quay rõ toàn thân
  - Đủ ánh sáng
  - Camera ít rung
  - Người tập không bị che khuất
- Button "Đổi video" gọi AnalysisState.clear_student_video.

========================================
PHẦN 6: RESULTS DASHBOARD
========================================

Redesign results_panel().

Mục tiêu:
Kết quả phải giống dashboard phân tích, không giống log kỹ thuật.

Bố cục:
1. Result score hero.
2. Metrics grid.
3. Main errors section.
4. Rep timeline.
5. Rep detail cards.

result_score_hero():
- Heading: "Kết quả phân tích"
- Score lớn: AnalysisState.overall_score_pct + "/100" hoặc "%"
  Nếu giữ backend trả 0-100 thì hiển thị "82/100" hoặc "82%"; chọn một kiểu nhất quán.
- Summary: AnalysisState.summary
- Nếu AnalysisState.coach_feedback != "", hiện thêm card "Nhận xét của AI Coach".
- Button "Phân tích video khác" gọi AnalysisState.clear_student_video.

Metrics grid:
Dùng state hiện có:
- AnalysisState.student_reps -> "Số rep"
- AnalysisState.good_reps -> "Rep tốt"
- AnalysisState.serious_reps -> "Cần chú ý" hoặc "Lỗi nặng"
- AnalysisState.overall_score_pct -> "Điểm kỹ thuật"

Main errors section:
Dùng AnalysisState.main_errors.
Mỗi item có thể có:
- error["label"]
- error["count"]
- error["severity"]
- error["guidance"]
Nếu không có lỗi, hiển thị empty state:
"Chưa phát hiện lỗi kỹ thuật nghiêm trọng."

Rep timeline:
Dùng AnalysisState.rep_results.
Mỗi rep compact item:
- rep_num
- score_pct
- status
- primary_error
Tone theo status_tone nếu có.
Không cần click/expand nếu phức tạp; chỉ cần timeline scan nhanh.

Rep detail card:
Dùng rep_result_item(rep) hoặc viết lại.
Mỗi card:
- Header: "Rep N", badge status, score_pct
- Lỗi chính: primary_error
- Ảnh:
  - student_frame_path nếu có: rx.image(src=rx.get_upload_url(rep["student_frame_path"]))
  - expert_frame_path nếu có: rx.image(src=rx.get_upload_url(rep["expert_frame_path"]))
  - Nếu không có ảnh, hiển thị empty placeholder.
- Gợi ý sửa lỗi:
  - Ưu tiên rep["rule_feedback"] nếu có
  - Nếu không có, dùng rep["feedback"] nếu có
- Nhận xét bổ sung từ AI:
  - Chỉ hiện nếu rep["llm_feedback"] != ""
  - Label user-facing: "Nhận xét bổ sung từ AI"
  - Không gọi là VLM/debug ở UI mặc định.
- Nếu rep["llm_feedback_error"] có, không làm card đỏ lớn; có thể hiện note nhỏ "AI bổ sung chưa khả dụng" hoặc ẩn để tránh rối.
- Có phần "Chi tiết kỹ thuật" nhỏ ở cuối:
  - rule_score_pct
  - dtw_score_pct
  Nhưng trình bày gọn, không làm nổi hơn gợi ý sửa lỗi.

Không đổi dữ liệu backend.

========================================
PHẦN 7: LOGIN PAGE
========================================

Redesign login_page_content().

Bố cục 2 cột:
- Trái: giải thích vì sao cần đăng nhập.
- Phải: form login/register hiện tại.

Copy:
Heading:
"Đăng nhập AI Coach Gym"

Description:
"Đăng nhập để sử dụng chức năng phân tích video và quản lý phiên làm việc của bạn."

Benefit list:
- Upload video tập luyện
- Nhận kết quả phân tích từng rep
- Quản lý quyền admin nếu được cấp

Form:
- Giữ AnalysisState.auth_username, auth_password, set_auth_username, set_auth_password.
- Giữ AnalysisState.login và AnalysisState.register_user.
- Giữ hiển thị AnalysisState.auth_error.

Lưu ý:
App hiện chưa có history, nên không hứa "theo dõi tiến bộ qua thời gian" trừ khi chỉ dùng như định hướng nhẹ. Tốt nhất dùng wording an toàn.

========================================
PHẦN 8: ADMIN TEMPLATES PAGE
========================================

Redesign admin_templates_page_content() nếu đang tồn tại trong ui.py.

Mục tiêu:
- Admin quản lý video mẫu rõ ràng.
- Không đổi backend.
- Giữ upload_admin_template, admin_template_title, admin_template_description, admin_template_error, admin_uploading_template, template_options.

Bố cục:
1. Header:
   Badge: "Admin"
   Heading: "Quản lý video mẫu"
   Text: "Video mẫu dùng để so sánh kỹ thuật hít đất của người dùng."
2. Upload panel:
   - Input tên video mẫu
   - Textarea mô tả
   - Upload MP4/MOV
   - Button thêm video mẫu
3. Template list:
   - Dùng AnalysisState.template_options
   - Mỗi item: title, description, id, badge active/đang dùng nếu selected_template_id trùng
   - Button "Dùng" gọi AnalysisState.select_template(template["id"]) nếu chưa selected
4. Admin add exercise panel có thể giữ ở /exercises như hiện tại, không cần đưa vào admin templates.

Nếu admin_templates_page_content hiện chưa đầy đủ, bổ sung nhưng không đổi state/backend.

========================================
PHẦN 9: RESPONSIVE + ACCESSIBILITY
========================================

Yêu cầu:
- Grid dùng repeat(auto-fit, minmax(...)).
- Mobile không bị overflow ngang.
- Video/image có width 100%, border radius, object_fit hợp lý.
- Button đủ lớn, text dễ đọc.
- Không dùng màu quá nhạt cho text quan trọng.
- Các trạng thái success/warning/danger có badge rõ.

========================================
PHẦN 10: TEST / VALIDATION
========================================

Sau khi sửa:
1. Chạy:
   python -m compileall reflex_frontend push_up
2. Chạy:
   reflex run
3. Kiểm tra thủ công các route:
   - /
   - /exercises
   - /login
   - /exercises/pushup
   - /admin/templates
4. Kiểm tra các flow:
   - User chưa login vào /exercises/pushup thấy nút đăng nhập.
   - Login/register vẫn hoạt động.
   - Upload video vẫn dùng đúng UPLOAD_ID.
   - Nút Phân tích vẫn gọi AnalysisState.start_analysis.
   - Loading vẫn dùng is_processing/progress_label/progress_value.
   - Error vẫn dùng analysis_error.
   - Result vẫn render từ overall_score_pct, student_reps, good_reps, serious_reps, summary, main_errors, rep_results.
   - Admin vẫn thấy /admin/templates và thêm video mẫu.
   - Admin vẫn thấy panel thêm bài tập trong /exercises.
5. Không được làm mất chức năng:
   - chọn video mẫu
   - upload video user
   - phân tích
   - xem rep cards
   - xem ảnh student/expert nếu có
   - đăng nhập/đăng xuất
   - tạo user
   - admin upload template

========================================
KẾT QUẢ MONG MUỐN
========================================

Sau khi hoàn thành, giao diện cần đạt:
- Home page giới thiệu rõ app làm gì.
- Analysis page có bố cục 3 bước dễ hiểu.
- Upload/video/sample cards đẹp, rõ ràng.
- Loading/error states chuyên nghiệp.
- Results dashboard dễ scan:
  score -> metrics -> lỗi cần sửa -> timeline -> rep cards.
- UI không dùng thuật ngữ kỹ thuật quá nhiều với user.
- Backend/state/core hiện tại không bị phá.

