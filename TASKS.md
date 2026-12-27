# TASKS — Polyglot Voice Studio 4.0

Danh sách task triển khai theo milestone. Mỗi task chỉ được đánh dấu done khi có test và tiêu chí nghiệm thu đạt.

## M0 — Discovery & Setup
- [x] **M0-01:** Rà soát toàn bộ đặc tả, sửa mâu thuẫn `lesson.schema.json` (v2.0.0), `curriculum_seed.json`, `openapi.yaml` (v2.0.0).
- [x] **M0-02:** Tạo JSON schemas lưu trữ người dùng và tiến trình (`user_profile.schema.json`, `progress_store.schema.json`).
- [x] **M0-03:** Viết ADR (`0001` JSON-only storage, `0002` local-first sync & merge, `0003` speech/AI/privacy, `0004` auth/versioning/SRS).
- [x] **M0-04:** Tạo `OPEN_QUESTIONS.md`, `IMPLEMENTATION_PLAN.md`, `TASKS.md`.
- [ ] **M0-05:** Chốt các câu hỏi trong `OPEN_QUESTIONS.md` với chủ dự án.
- [ ] **M0-06:** Khởi tạo cấu trúc repo (`apps/web`, `apps/api`, `curricula`, `scripts/validate_curriculum.py`), pin versions, CI workflow và `.env.example`.

## M1 — Platform Foundation (Zero SQL)
- [ ] **M1-01:** Xây dựng lõi `JsonFileStore` (atomic write, `fsync`, `os.replace`, per-owner lock, JSONL append-only, rolling idempotency index). *(Test: concurrency + crash-safe unit tests)*
- [ ] **M1-02:** Cài đặt `CurriculumRepository`, `UserRepository`, `ProgressRepository`, `EventLogRepository`, `SRSRepository`.
- [ ] **M1-03:** Auth APIs (`register`, `login`, `refresh`, `logout`, `me`, `me/export`, `DELETE /me`) hỗ trợ cả anonymous `device_id`.
- [ ] **M1-04:** Curriculum read APIs (`/curricula`, `/curricula/{language_code}/levels`, `/courses`, `/lessons/{id}`).
- [ ] **M1-05:** Khung React + Vite + TypeScript + Tailwind + design tokens + language switcher (EN/ZH/JA).

## M2 — Content & Vocabulary-first Lesson Player
- [ ] **M2-01:** Viết `scripts/validate_curriculum.py` kiểm tra mọi JSON trong `curricula/` theo `contracts/lesson.schema.json`.
- [ ] **M2-02:** Biên soạn 3 bài mẫu (`en`, `zh`, `ja`) có `vocabulary_set`, ví dụ, phiên âm chuẩn và `learning_flow`.
- [ ] **M2-03:** API Vocabulary-first: `GET /learning-flow`, `GET /vocabulary`, `PUT /vocabulary/{id}/progress`, `POST /vocabulary-checkpoints`, `PUT /steps/{id}/progress`.
- [ ] **M2-04:** UI `Vocabulary Preview`: flashcard, audio/TTS fallback, tốc độ 0.7x/0.9x/1.0x, công tắc phiên âm & nghĩa Việt độc lập, đánh dấu mức nhớ.
- [ ] **M2-05:** UI & chấm điểm checkpoint (nghe-chọn, ghép cặp, điền từ) + kiểm soát unlock bước sau.
- [ ] **M2-06:** E2E tests cho bài mới, resume sau refresh, không bỏ qua được từ vựng.

## M3 — Speech & Roleplay
- [ ] **M3-01:** Roleplay state machine + unit tests (không tự phát vai người học, role swap giữ nguyên nội dung).
- [ ] **M3-02:** UI Roleplay A/B, nghe toàn đoạn, dừng/phát lại, text fallback bắt buộc.
- [ ] **M3-03:** Browser capability detection + consent gate trước khi upload audio.
- [ ] **M3-04:** Backend speech adapters (STT/TTS interface + mock provider + consent enforcement).

## M4 — Offline PWA & Sync
- [ ] **M4-01:** Manifest, Service Worker, cache versioning, offline fallback page.
- [ ] **M4-02:** IndexedDB mirror cho lesson packages, progress, vocab mastery, SRS, JSONL queue.
- [ ] **M4-03:** Course download manager (checksum SHA-256, dung lượng, xóa gói tải).
- [ ] **M4-04:** Sync engine (`/progress/events`, `/progress/snapshot`), offline checkpoint re-grading, anonymous→account merge.

## M5 — Assessment, SRS & Analytics
- [ ] **M5-01:** SM-2 SRS scheduler trên `srs/items.json` (`GET /srs/due`, `POST /srs/reviews`).
- [ ] **M5-02:** Listening Reflex Arena (đo latency sau `audio.ended`).
- [ ] **M5-03:** Dashboard kỹ năng theo từng ngôn ngữ (không gộp CEFR/HSK/JLPT) + error records.

## M6 — Language Packs & Review Workflow
- [ ] **M6-01:** Mở rộng học liệu EN (CEFR), ZH (HSK 3.0), JA (Pre-N5, N5–N1) kèm metadata nguồn & reviewer.
- [ ] **M6-02:** Quy trình chuyển trạng thái `draft` → `expert_review` → `approved` → `published` (chặn bài `draft` ở learner API).

## M7 — AI Tutor & Hardening
- [ ] **M7-01:** AI Tutor gateway (context-bound, prompt versioning, quota, fallback kịch bản).
- [ ] **M7-02:** Automated backup/restore drill cho thư mục `data/` JSON.
- [ ] **M7-03:** Kiểm thử bảo mật (ASVS), accessibility (WCAG 2.2 AA), ma trận trình duyệt/thiết bị.
