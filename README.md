# Polyglot Voice Studio 4.0
## Bộ đặc tả và kế hoạch triển khai bằng Antigravity IDE

**Phiên bản tài liệu:** 1.0  
**Ngày:** 27/12/2026  
**Nền tảng:** Responsive Web + PWA  
**Ngôn ngữ sản phẩm:** Tiếng Việt  
**Phạm vi:** English (CEFR), Chinese (HSK 1–9), Japanese (Pre-N5–N1)

## 1. Mục tiêu

Xây dựng một nền tảng học ngoại ngữ đa thiết bị, dùng chung lõi học tập nhưng tách riêng curriculum pack và pronunciation adapter cho tiếng Anh, Trung, Nhật. Trọng tâm là:

**Nghe → hiểu → phản xạ → nói → nhận phản hồi → ôn tập thích ứng.**

Sản phẩm phải hoạt động được khi mất mạng đối với các nội dung đã tải xuống; tính năng cần AI/TTS/STT trực tuyến phải thông báo rõ trạng thái và có phương án thay thế.

## 2. Tài liệu trong bộ

| Tệp | Nội dung |
|---|---|
| `docs/01_PRODUCT_REQUIREMENTS.md` | PRD, người dùng, phạm vi, yêu cầu chức năng |
| `docs/02_SYSTEM_ARCHITECTURE.md` | Kiến trúc logic, triển khai, quyết định kỹ thuật |
| `docs/03_DATABASE_SCHEMA.md` | Mô hình dữ liệu, quan hệ, quy tắc lưu trữ |
| `docs/04_API_SPECIFICATION.md` | API REST, payload, lỗi, xác thực |
| `docs/05_UI_UX_SPEC.md` | Sitemap, màn hình, tương tác, responsive |
| `docs/06_LANGUAGE_CURRICULUM_SPEC.md` | CEFR, HSK, JLPT, adapter theo ngôn ngữ |
| `docs/07_SPEECH_AI_SPEC.md` | TTS, STT, audio, AI tutor, quyền riêng tư |
| `docs/08_OFFLINE_PWA_SPEC.md` | PWA, cache, IndexedDB, đồng bộ |
| `docs/09_TESTING_QA.md` | Kiểm thử, tiêu chí nghiệm thu, chất lượng học liệu |
| `docs/10_IMPLEMENTATION_ROADMAP.md` | Giai đoạn, đầu ra, Definition of Done |
| `docs/11_ANTIGRAVITY_WORKFLOW.md` | Quy trình giao việc cho Antigravity Agent |
| `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md` | Đối chiếu `index.html` và luồng Vocabulary-first |
| `docs/13_LESSON_CONTENT_BLUEPRINT_EN_ZH_JA.md` | Blueprint chi tiết số từ vựng, hội thoại, ngữ âm & bài tập theo cấp độ EN/ZH/JA |
| `specs/PROJECT_STRUCTURE.md` | Cấu trúc thư mục mục tiêu |
| `database/migrations/001_initial_schema.sql` | Migration PostgreSQL khởi tạo |
| `database/seeds/curriculum_seed.json` | Seed cấp độ chương trình |
| `contracts/lesson.schema.json` | JSON Schema bài học |
| `contracts/openapi.yaml` | Hợp đồng API khung |
| `.antigravity/AGENT_RULES.md` | Quy tắc bắt buộc cho coding agent |
| `prompts/IMPLEMENTATION_MASTER_PROMPT.md` | Prompt điều phối triển khai |

## 3. Cách dùng với Antigravity IDE

1. Giải nén thư mục dự án.
2. Mở thư mục gốc `d:\MultiLang_Voice` trong Antigravity IDE.
3. Đọc `README.md`, sau đó yêu cầu Agent đọc `.antigravity/AGENT_RULES.md` và toàn bộ tài liệu trong `docs/`.
4. Yêu cầu Agent lập `IMPLEMENTATION_PLAN.md` và `TASKS.md` trước khi viết mã.
5. Triển khai từng milestone theo `docs/10_IMPLEMENTATION_ROADMAP.md`.
6. Sau mỗi milestone, chạy test, cập nhật trạng thái và không chuyển tiếp nếu Definition of Done chưa đạt.

Không yêu cầu Agent sinh toàn bộ sản phẩm trong một lượt. Mỗi milestone phải tạo mã chạy được, migration, test và hướng dẫn khởi chạy.

## 4. Stack mặc định

- Frontend: React + TypeScript + Vite.
- UI: Tailwind CSS + accessible component primitives.
- Backend: Python + FastAPI + Pydantic.
- Database: PostgreSQL; SQLAlchemy 2.x + Alembic.
- Offline: PWA Service Worker + IndexedDB (Dexie hoặc wrapper tương đương).
- Background jobs: bắt đầu bằng task queue đơn giản; chỉ bổ sung Redis/Celery khi có nhu cầu thực.
- Tests: Vitest/Testing Library, Playwright, Pytest.
- Deployment: Docker Compose cho môi trường self-host; reverse proxy HTTPS.

Các phiên bản package cụ thể phải được khóa tại thời điểm khởi tạo dự án, dùng lockfile và CI. Không dùng `latest` trong production.

## 5. Nguyên tắc không được vi phạm

- Không gộp ba chương trình thành một thang cấp độ quy đổi.
- Không tuyên bố điểm ứng dụng tương đương điểm chứng chỉ chính thức.
- Không mặc định trình duyệt có STT hoặc TTS giống nhau.
- Không gửi âm thanh lên máy chủ nếu chưa có thông báo và sự đồng ý rõ ràng.
- Không lưu API key của nhà cung cấp AI trong frontend.
- Không đánh dấu bài học là offline-ready nếu thiếu nội dung/audio cần thiết.
- Không chấm phát âm bằng so khớp chuỗi transcript đơn thuần.
- Nội dung AI tạo phải ở trạng thái `draft` cho đến khi được kiểm duyệt.
- Mọi thay đổi schema phải có migration và test.
- Không ghi đè dữ liệu tiến độ đã đồng bộ bằng bản cũ từ thiết bị khác.

## 6. Các giả định cần được xác nhận trong dự án

- Sản phẩm ban đầu là một ứng dụng cho người học cá nhân; chưa triển khai LMS/trường học đa tenant.
- Có thể bổ sung tài khoản đồng bộ; học cục bộ vẫn dùng được khi chưa đăng nhập.
- Nội dung học liệu được cung cấp/biên soạn hợp pháp; audio và hình ảnh phải có quyền sử dụng.
- AI/TTS/STT có thể phát sinh chi phí theo nhà cung cấp; cần quota, giới hạn và theo dõi ngân sách.

## Bổ sung theo trang tham chiếu `index.html`

Đã thêm đặc tả đối chiếu và luồng học từ vựng bắt buộc tại `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md`. Đọc tài liệu này trước khi triển khai Lesson Player. Điểm quan trọng: mỗi bài mở đầu bằng Vocabulary Preview, có checkpoint và lưu tiến độ đến từng từ; roleplay/phản xạ/kiểm tra tổng hợp mở sau điều kiện từ vựng. Các tính năng hữu ích của trang HTML được đưa vào yêu cầu 4.0, nhưng AI chat giả lập, chấm điểm heuristic và giả định Web Speech API phổ quát không được bê nguyên trạng.
