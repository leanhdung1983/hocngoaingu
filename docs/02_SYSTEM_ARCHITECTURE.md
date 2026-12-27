# 02. SYSTEM ARCHITECTURE

## 1. Kiến trúc đề xuất

Bắt đầu bằng **modular monolith**, không chia microservices sớm. Frontend và backend tách deployable nhưng backend có module boundaries rõ ràng.

```text
PWA (React + TypeScript)
  ├── UI / Routing / State
  ├── Lesson Player
  ├── Roleplay State Machine
  ├── Speech Client Adapters
  ├── IndexedDB Repository
  ├── Service Worker / Cache
  └── Sync Queue
          │ HTTPS / JSON
          ▼
FastAPI Backend
  ├── Auth & User Profile
  ├── Curriculum & Content
  ├── Lesson Progress
  ├── Vocabulary & SRS
  ├── Roleplay & Assessment
  ├── AI Gateway
  ├── Speech Gateway
  ├── Content Studio
  ├── Analytics
  └── Audit / Admin
          │
          ├── PostgreSQL
          ├── Object Storage (audio/images)
          ├── Optional Redis (later)
          └── External AI / TTS / STT providers
```

## 2. Ranh giới module

- `identity`: user, session, role, consent.
- `curriculum`: framework, version, level, course.
- `content`: lesson, vocabulary, dialogue, audio, exercise.
- `learning`: attempts, progress, bookmarks, notes.
- `speech`: provider abstraction, capabilities, audio metadata.
- `conversation`: roleplay state machine, turns, intents.
- `assessment`: rubric, scores, feedback, confidence.
- `srs`: review item, schedule, answer history.
- `ai_gateway`: provider routing, prompt templates, quota, safety.
- `sync`: device cursor, event queue, conflict resolution.
- `admin`: publishing workflow, audit, configuration.

## 3. Quyết định công nghệ

| Layer | Mặc định | Lý do |
|---|---|---|
| Web | React + TypeScript + Vite | Ecosystem rộng, PWA phù hợp |
| UI | Tailwind + accessible primitives | Tốc độ phát triển, kiểm soát thiết kế |
| API | FastAPI + Pydantic | Typed API, OpenAPI |
| ORM | SQLAlchemy 2.x | PostgreSQL, migration |
| Migration | Alembic | Version schema |
| DB | PostgreSQL | Quan hệ và JSONB khi phù hợp |
| Local DB | IndexedDB | Dữ liệu offline có cấu trúc |
| Cache | Service Worker Cache API | App shell và tài nguyên |
| Storage | S3-compatible | Audio, ảnh, export |
| Tests | Pytest, Vitest, Playwright | Unit/integration/e2e |
| Packaging | Docker Compose | Dev/self-host đơn giản |

Không phụ thuộc vào một nhà cung cấp AI hoặc speech duy nhất.

## 4. Provider adapters

Các interface tối thiểu:

```python
class TTSProvider:
    async def synthesize(self, text: str, locale: str, voice: str | None,
                         rate: float = 1.0) -> AudioAsset: ...

class STTProvider:
    async def transcribe(self, audio: AudioInput, locale: str,
                         hints: list[str] | None = None) -> Transcript: ...

class LLMProvider:
    async def generate(self, messages: list[Message],
                       response_schema: dict | None = None) -> LLMResult: ...
```

Adapter phải trả metadata: provider, model, locale, latency, request ID, cost estimate, confidence nếu provider hỗ trợ. Không giả định confidence giữa các provider có thể so sánh trực tiếp.

## 5. State machine Roleplay

Trạng thái:
`idle → loading → system_turn → awaiting_learner → recording|text_input → processing → feedback → next_turn → completed`

Quy tắc:
- Chỉ phát lượt do hệ thống phụ trách.
- Không tự phát câu trả lời của learner.
- Có nút stop/replay/skip/complete.
- Nếu STT lỗi hoặc không hỗ trợ: chuyển sang text input.
- Chỉ tự chuyển lượt khi transcript/submit đã hoàn tất và learner xác nhận nếu độ tin cậy thấp.
- Role swap đảo vai trò nhưng giữ nguyên nội dung, intent và lesson ID.

## 6. Event model

Các event nội bộ:
- `lesson.started`
- `lesson.completed`
- `audio.playback.started`
- `audio.playback.ended`
- `learner.response.started`
- `learner.response.submitted`
- `speech.transcription.completed`
- `assessment.completed`
- `srs.review.scheduled`
- `sync.push.completed`

Event cần `event_id`, `occurred_at`, `device_id`, `user_id` nullable, `schema_version`. Không đưa raw audio vào event log.

## 7. Deployment topology

Môi trường:
- Local: Docker Compose, frontend dev server, API, PostgreSQL.
- Staging: cùng cấu hình production nhưng dữ liệu giả.
- Production: HTTPS reverse proxy, frontend static hosting, API container, managed/self-host PostgreSQL, object storage, backup.

Tách secrets theo môi trường. Không commit `.env`; cung cấp `.env.example`.

## 8. Scalability

Giai đoạn đầu:
- Một API deployment.
- PostgreSQL.
- Object storage.
- Không cần Redis nếu chưa có job queue thực sự.

Khi tải tăng:
- Tách worker cho audio processing / content generation.
- Redis hoặc queue tương đương.
- CDN cho audio tĩnh.
- Read replica nếu workload đọc lớn.
- Tách service chỉ khi có ranh giới vận hành và tải độc lập.

## 9. ADR bắt buộc

Agent phải tạo `docs/adr/` và ghi quyết định cho:
1. Local-first sync.
2. Speech provider selection.
3. Authentication/session.
4. Audio retention.
5. SRS algorithm.
6. AI model routing/cost.
7. Content versioning.
