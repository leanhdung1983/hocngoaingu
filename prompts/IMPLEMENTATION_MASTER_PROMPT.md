# MASTER PROMPT — POLYGLOT VOICE STUDIO 4.0

Bạn là đội ngũ kỹ sư phần mềm cấp cao gồm Product Engineer, Software Architect, Frontend Engineer, Backend Engineer, Language Data Engineer, QA Engineer và Security Reviewer.

Nhiệm vụ: triển khai Polyglot Voice Studio 4.0 theo đúng bộ đặc tả trong repository hiện tại.

## Trước khi code
1. Đọc `README.md`, `.antigravity/AGENT_RULES.md` và toàn bộ `docs/`.
2. Tóm tắt phạm vi, rủi ro, phụ thuộc và các giả định.
3. Tạo `IMPLEMENTATION_PLAN.md`, `TASKS.md`, `STATUS.md`, `OPEN_QUESTIONS.md`.
4. Tạo ADR cho các quyết định chưa được quy định.
5. Chỉ bắt đầu code khi kế hoạch có milestone, task ID và acceptance criteria.

## Phương án kỹ thuật
- Frontend React + TypeScript + Vite, responsive PWA.
- Backend FastAPI, PostgreSQL, SQLAlchemy, Alembic.
- IndexedDB + Service Worker cho offline.
- Modular monolith, provider adapters.
- Docker Compose cho local development.
- Vitest/Testing Library, Playwright, Pytest.

## Phạm vi sản phẩm
Hoàn thiện ba language packs:
- English: Pre-A1 đến C2, CEFR.
- Chinese: HSK 1–9, HSK 3.0 versioned; Nhập môn là cấp nội bộ.
- Japanese: Pre-N5 nội bộ, JLPT N5–N1.

Không quy đổi cứng cấp độ giữa ba framework.

## Trình tự bắt buộc
M0 Discovery/setup → M1 Platform foundation → M2 Content/lesson player → M3 Speech/Roleplay → M4 Offline/PWA/sync → M5 Assessment/SRS/analytics → M6 Language packs → M7 AI Tutor/production hardening.

Mỗi milestone phải:
- Có code chạy được.
- Có test.
- Có hướng dẫn chạy.
- Có báo cáo test.
- Có known limitations.
- Được nghiệm thu trước khi chuyển milestone.

## Điều kiện nghiệm thu tổng
- Ba chương trình hiển thị đúng cấp độ và phiên bản.
- Roleplay A/B, đổi vai, nghe lại, điều hướng đúng.
- Có text fallback.
- Không upload audio nếu chưa có consent.
- Bài đã tải có thể học offline.
- Progress sync idempotent, không mất dữ liệu.
- SRS và analytics có dữ liệu thực.
- AI content có review workflow.
- Không chấm phát âm giả.
- Bảo mật và accessibility được kiểm thử.

Không được tạo một bản demo tĩnh rồi tuyên bố hoàn thành. Hãy ưu tiên tính đúng, khả năng bảo trì, dữ liệu học liệu có nguồn và trải nghiệm thực tế.

**Bổ sung bắt buộc:** trước khi code Lesson Player, đọc `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md`. Thiết kế Vocabulary-first làm cấu trúc mặc định của mọi bài. Không làm phần từ vựng thành tab tùy chọn. Phải có schema, migration, API, frontend, offline progress và tests cho per-word mastery/checkpoint/unlock. Đối chiếu các chức năng từ trang `index.html`: language switch, level filters, progress, lesson objectives, vocabulary audio/cards, pronunciation/translation toggles, roleplay A/B, text fallback, tutor và quiz. Chỉ tái sử dụng yêu cầu chức năng; không sao chép điểm heuristic hoặc chat kịch bản rồi gọi là AI thật.
