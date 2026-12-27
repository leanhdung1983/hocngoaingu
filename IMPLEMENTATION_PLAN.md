# IMPLEMENTATION PLAN — Polyglot Voice Studio 4.0

**Phiên bản:** 2.0 (JSON-only storage, Vocabulary-first integrated)  
**Ngày:** 27/12/2026

## 1. Mục tiêu kiến trúc

- **Zero SQL:** Toàn bộ bài học, hồ sơ học sinh, tiến trình, từ vựng, SRS, và sự kiện học tập lưu bằng **JSON / JSONL** qua lớp Repository trừu tượng (chi tiết: [0001-json-only-storage.md](file:///d:/MultiLang_Voice/docs/adr/0001-json-only-storage.md)).
- **Frontend:** React + TypeScript + Vite + Tailwind CSS + PWA (Service Worker + IndexedDB).
- **Backend:** FastAPI + Pydantic + Repository Layer (atomic JSON file store + per-user lock).
- **Nội dung:** `curricula/` versioned JSON validated against `contracts/lesson.schema.json` (schema v2.0.0).
- **Nguyên tắc lõi:** Vocabulary-first là bước bắt buộc đầu tiên (`learning_flow[0].type === "vocabulary_preview"`).

## 2. Lộ trình điều chỉnh (gộp M2A vào M2, dùng CLI import trước Content Studio UI)

| Milestone | Mục tiêu chính | Thời lượng dự kiến | Tiêu chí hoàn thành (DoD) |
|---|---|---|---|
| **M0 — Discovery & Setup** | Chốt schema v2, ADRs, scaffold monorepo, CI, pin dependency, script validate JSON | 1 tuần | Build/lint/typecheck chạy sạch; JSON schemas hợp lệ |
| **M1 — Platform Foundation** | App shell React, FastAPI + JSON Repository (atomic write, lock, JSONL), Auth/anonymous profile, curriculum read APIs (`en`/`zh`/`ja`) | 2 tuần | Đăng nhập/ẩn danh chạy được; hiển thị đúng cấp CEFR/HSK/JLPT từ JSON; unit test pass |
| **M2 — Content & Vocabulary-first Lesson Player** | (Đã gộp M2A) CLI validate/import JSON bài học, Lesson Player mở `Vocabulary Preview` mặc định, flashcard, audio/TTS fallback, toggles phiên âm/nghĩa, checkpoint (nghe-chọn, ghép cặp, điền từ), unlock logic server+offline | 3–4 tuần | 3 bài mẫu (`en`/`zh`/`ja`) chạy end-to-end; resume đúng từ/bước; không bỏ qua được bước từ vựng |
| **M3 — Speech & Roleplay** | State machine Roleplay A/B, đổi vai, nghe lại, text fallback bắt buộc, capability detection, consent gate, STT/TTS adapter | 3–4 tuần | AT-004 đến AT-006, AT-011 pass; không tự đọc vai người học; không chấm phát âm giả |
| **M4 — Offline PWA & Sync** | Service Worker, manifest, download pack checksum, IndexedDB mirror, queue JSONL event, anonymous→account merge, export/import `.json` | 2–3 tuần | AT-008 đến AT-010 pass; mở bài đã tải khi mất mạng sau khi reload |
| **M5 — Assessment, SRS & Analytics** | SM-2 scheduler (`srs/items.json`), Listening Reflex timer (tính sau `audio.ended`), error records, skill dashboard riêng từng ngôn ngữ | 2–3 tuần | Reflex timer đúng; SRS & dashboard đọc từ dữ liệu thực |
| **M6 — Language Packs & Review Workflow** | Mở rộng bài học EN/ZH/JA có nguồn & reviewer duyệt; CLI/workflow chuyển `draft`→`published` | 3–5 tuần (song song) | Bài `draft` bị ẩn khỏi learner; không nhãn JLPT N6; HSK 3.0 rõ version |
| **M7 — AI Tutor & Hardening** | AI Gateway (context-bound, quota, fallback), backup/restore JSON snapshot, security ASVS, accessibility WCAG 2.2 AA | 2–3 tuần | Fallback rõ khi provider lỗi/offline; backup & restore JSON test pass |

## 3. Chiến lược nâng cấp sau MVP
Nếu lượng người học vượt ngưỡng phù hợp cho file JSON cục bộ (> 100 người dùng đồng thời hoặc deploy đa container), chỉ cần viết adapter mới thực thi cùng `Repository` interface trỏ sang **Document DB (MongoDB / Firestore / CouchDB)** — không cần sửa business logic hay dùng SQL.
