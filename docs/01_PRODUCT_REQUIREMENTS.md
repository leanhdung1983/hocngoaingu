# 01. PRODUCT REQUIREMENTS DOCUMENT (PRD)

## 1. Tầm nhìn sản phẩm

Polyglot Voice Studio là nền tảng học tiếng Anh, tiếng Trung và tiếng Nhật lấy nghe-nói và phản xạ giao tiếp làm lõi. Người học không chỉ hoàn thành bài mà phải chứng minh được khả năng hiểu và phản hồi trong tình huống thực tế.

## 2. Nhóm người dùng

### 2.1 Learner
- Chọn ngôn ngữ chính và tối đa hai ngôn ngữ phụ.
- Làm kiểm tra đầu vào, đặt mục tiêu.
- Học bài, nghe, ghi âm, roleplay, làm bài đọc/viết.
- Xem lỗi lặp lại, tiến độ, lịch ôn.
- Tải khóa học để học ngoại tuyến.

### 2.2 Content Editor
- Tạo/sửa khóa học, bài học, từ vựng, hội thoại, câu hỏi.
- Quản lý audio, nguồn, giấy phép, phiên bản.
- Gửi bài qua quy trình kiểm duyệt.

### 2.3 Reviewer
- Kiểm tra độ chính xác ngôn ngữ, phiên âm, dịch, cấp độ.
- Duyệt/từ chối và ghi lý do.
- Không thể tự ý thay đổi nội dung đã phát hành mà không tạo version mới.

### 2.4 Administrator
- Quản lý tài khoản, vai trò, cấu hình nhà cung cấp, quota, audit log.
- Không mặc định được nghe bản ghi cá nhân; quyền truy cập audio cần cấp riêng và có audit.

## 3. Phạm vi chức năng

### P0 — MVP sử dụng được
1. Onboarding, tài khoản tùy chọn, hồ sơ người học.
2. Ba curriculum pack với đúng hệ cấp độ.
3. Danh mục khóa học/chủ đề/bài học.
4. Bài học JSON có ID ổn định và version.
5. TTS adapter, phát audio có sẵn, tốc độ nghe.
6. Transcript/phiên âm/dịch bật tắt.
7. Roleplay scripted A/B, đổi vai, nghe lại, điều hướng thủ công.
8. Nhập câu trả lời bằng bàn phím khi không có micro.
9. Lưu tiến độ local-first; đồng bộ khi đăng nhập và online.
10. PWA cài đặt được; tải bài học để dùng offline.

### P1 — Luyện phản xạ và cá nhân hóa
1. STT qua provider adapter; kiểm tra hỗ trợ trước khi bật.
2. Listening Reflex Arena; tính thời gian từ audio end đến response start.
3. SRS cho từ, mẫu câu, lỗi.
4. Dashboard theo kỹ năng từng ngôn ngữ.
5. Ghi nhận lỗi và gợi ý bài ôn.
6. Import/export nội dung học liệu.

### P2 — Nâng cao
1. AI Tutor/free conversation có giới hạn chủ đề và độ khó.
2. Phân tích phát âm chuyên biệt theo ngôn ngữ.
3. Exam Lab cho mục tiêu CEFR-style, HSK, JLPT.
4. Professional tracks: IT, kinh doanh, du lịch, học thuật.
5. Tạo biến thể bài nghe/hội thoại có kiểm duyệt.
6. Đồng bộ nhiều thiết bị nâng cao và khôi phục phiên học.

## 4. Ngoài phạm vi giai đoạn đầu

- Mạng xã hội, bảng xếp hạng công khai, chat người lạ.
- Lớp học trực tuyến, giáo viên quản lý lớp, chấm điểm trường học.
- Thi chứng chỉ chính thức hoặc cấp chứng nhận.
- Dịch đồng thời cuộc gọi thực.
- Huấn luyện mô hình speech riêng từ đầu.
- Tải lên và chia sẻ công khai bản ghi giọng nói.

## 5. Yêu cầu chức năng và mã

| ID | Yêu cầu | Ưu tiên |
|---|---|---|
| FR-001 | Người học chọn EN/ZH/JA và mục tiêu riêng từng ngôn ngữ | P0 |
| FR-002 | Hệ thống hiển thị đúng framework và level của từng pack | P0 |
| FR-003 | Bài học có thể tải và mở offline | P0 |
| FR-004 | Roleplay A/B không tự đọc lời người học | P0 |
| FR-005 | Người học có thể nhập text thay cho ghi âm | P0 |
| FR-006 | Transcript, romanization, translation có thể bật/tắt độc lập | P0 |
| FR-007 | Lưu tiến độ theo user/device + language + course version + lesson | P0 |
| FR-008 | Đồng bộ không làm mất tiến độ mới hơn | P0 |
| FR-009 | Hệ thống ghi nhận lỗi theo taxonomy ngôn ngữ | P1 |
| FR-010 | SRS lên lịch ôn theo lịch sử trả lời | P1 |
| FR-011 | AI Tutor chỉ dùng context bài học và chính sách đã cấu hình | P2 |
| FR-012 | Nội dung AI sinh mặc định là draft | P0 |

## 6. Phi chức năng

- Responsive từ màn hình nhỏ 360px đến desktop.
- Hỗ trợ keyboard navigation, screen reader labels, reduced motion.
- Mục tiêu WCAG 2.2 AA.
- API có version prefix `/api/v1`.
- Mật khẩu không lưu dạng rõ; dùng thư viện password hashing hiện hành.
- HTTPS bắt buộc ở production.
- Không lưu raw audio mặc định; chỉ lưu khi user chủ động bật chức năng lưu.
- Có export và delete account/data.
- Có structured logging, error tracking, audit log cho thao tác quản trị.
- Không ghi PII hoặc transcript nhạy cảm vào log mặc định.

## 7. Chỉ số sản phẩm

Không dùng streak làm chỉ số năng lực duy nhất. Theo dõi:
- Lesson completion.
- Listening comprehension accuracy.
- Response relevance.
- Median response latency (chỉ dùng trong cùng dạng nhiệm vụ).
- SRS retention.
- Error recurrence rate.
- Roleplay completion.
- Offline lesson success rate.
- Tỷ lệ người học quay lại sau khi được đề xuất bài ôn.

Các điểm số là chỉ báo nội bộ, không phải điểm chứng chỉ.

## 8. User journeys

### Journey A — Bắt đầu học
Onboarding → chọn ngôn ngữ → mục tiêu → placement → đề xuất cấp độ → chọn bài → học → lưu tiến độ.

### Journey B — Roleplay
Chọn bài → chọn vai → nghe lượt hệ thống → trả lời bằng nói hoặc text → xác nhận/đánh giá → đổi vai → tổng kết.

### Journey C — Offline
Online → chọn khóa học → tải pack → xác nhận dung lượng → offline → học bài đã tải → queue tiến độ → online → đồng bộ → xử lý xung đột nếu có.

### Journey D — Content publishing
Editor tạo draft → kiểm tra schema → reviewer kiểm tra ngôn ngữ và quyền nội dung → approve → publish version → client nhận manifest cập nhật.

## 9. Bổ sung bắt buộc: Vocabulary-first lesson

Mọi bài học phải bắt đầu bằng phần học từ vựng có cấu trúc, gồm flashcard, nghe từ, nghe câu ví dụ, phiên âm, nghĩa, luyện phát âm/text fallback và checkpoint. Các hoạt động hội thoại, phản xạ và đánh giá tổng hợp chỉ mở sau khi hoàn tất điều kiện từ vựng của bài. Tiến độ lưu đến từng từ; xem chi tiết `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md`.

## 10. Bổ sung chức năng theo trang tham chiếu

- Chuyển ngôn ngữ; lọc cấp độ; danh sách bài; tiến độ theo ngôn ngữ.
- Mục tiêu, ngữ pháp, trọng tâm phát âm và kế hoạch thời lượng.
- Điều khiển tốc độ audio; bật/tắt phiên âm và nghĩa Việt độc lập.
- Roleplay A/B, nghe toàn đoạn, dừng/đổi vai và nhập text thay micro.
- AI Tutor qua backend thực (không dùng chat giả lập); quiz nghe-chọn và các dạng bài mở rộng.
- Trạng thái microphone/capability và hướng dẫn fallback.
- Thêm dashboard, SRS, lỗi cá nhân, offline downloads, tìm kiếm, yêu thích, ghi chú, đọc-viết và Content Studio theo ưu tiên trong tài liệu đối chiếu.
