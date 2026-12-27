# 10. IMPLEMENTATION ROADMAP

## 1. Cách tổ chức

Ước lượng 17–24 tuần cho nhóm nhỏ có kinh nghiệm, tùy tốc độ biên soạn và tích hợp speech. Đây là kế hoạch lập lịch, không phải cam kết thời hạn. Các nhánh nội dung có thể làm song song với nền tảng.

## 2. Milestones

### M0 — Discovery & setup (1 tuần)
Deliverables:
- Confirm assumptions and product decisions.
- Repo, branching, CI, lint, typecheck.
- Architecture Decision Records.
- `IMPLEMENTATION_PLAN.md`, `TASKS.md`.

Exit criteria:
- Local environment starts from documented commands.
- CI green on empty skeleton.

### M1 — Platform foundation (2–3 tuần)
- React app shell, routing, design tokens.
- FastAPI app, PostgreSQL, Alembic.
- Auth/profile/device.
- Curriculum/level/course read APIs.
- Seed CEFR/HSK/JLPT framework metadata.

Exit criteria:
- User can sign in, choose language and see correct level taxonomy.
- Migration and API tests pass.

### M2 — Content & lesson player (2–3 tuần)
- Lesson schema validator.
- Content repository and publishing status.
- Lesson player.
- Audio assets and TTS adapter.
- Transcript/romanization/translation toggles.

Exit criteria:
- Sample lesson per language runs end-to-end.
- Draft content is hidden from learner.

### M3 — Roleplay & speech foundation (3–4 tuần)
- Roleplay state machine.
- Scripted A/B, role swap, replay, manual navigation.
- Recording permissions and text fallback.
- STT provider adapter and browser capability detection.
- Consent and retention enforcement.

Exit criteria:
- AT-004 to AT-006 pass.
- No hidden upload; all audio paths consent-gated.

### M4 — PWA/offline/local-first (2–3 tuần)
- Manifest, service worker, IndexedDB.
- Course package download.
- Offline scripted lesson and roleplay.
- Event queue and sync API.
- Conflict handling.

Exit criteria:
- AT-008 to AT-010 pass on target devices.
- App survives offline restart.

### M5 — Assessment, SRS, analytics (2–3 tuần)
- Exercise attempts and error taxonomy.
- SRS scheduler.
- Listening reflex timer.
- Skill dashboard.
- Explainable recommendations.

Exit criteria:
- Reflex starts timer after audio end.
- SRS and analytics derive from stored attempts/events.
- No uncalibrated pronunciation scores.

### M6 — Three language packs (3–5 tuần, song song)
- English curriculum and phonology.
- Chinese HSK versioned data and tone learning.
- Japanese Pre-N5/N5–N1 and mora/reading support.
- Content review workflow and sample content.
- Course pack manifest and QA.

Exit criteria:
- Each language has reviewed sample course across beginner/intermediate/advanced representative levels.
- Framework/version correctness tests pass.
- No false certificate equivalence.

### M7 — AI Tutor & production hardening (2–3 tuần)
- AI gateway and prompt versioning.
- Context-bounded tutor.
- Quota/cost controls.
- Monitoring, backup/restore, security QA.
- Browser/device QA and accessibility.

Exit criteria:
- Provider outage handled.
- Cost/usage visible to admin.
- Security checklist signed.
- Restore drill completed.

## 3. Release strategy

- Alpha: internal team, sample lessons.
- Beta: limited users, collect opt-in telemetry and content feedback.
- Release Candidate: freeze schema/content contract, regression suite.
- Production: staged rollout, monitoring, rollback plan.

## 4. Definition of Done cho mỗi task

- Code implemented and reviewed.
- Tests added and passing.
- Types/schema/migrations updated.
- Error/loading/offline states handled.
- Accessibility considered.
- Documentation updated.
- No secret or user data in logs.
- Acceptance criteria demonstrated.

## 5. Release blockers

- Roleplay reads learner's line automatically.
- No text fallback for microphone/STT failure.
- Offline content corrupts or loses progress.
- Wrong framework/level metadata.
- Audio uploaded without consent.
- AI-generated content bypasses review.
- Security critical/high unresolved.
- No backup restore test.

## 6. M2A — Vocabulary-first và lesson flow (bổ sung bắt buộc, 1–2 tuần)

Thực hiện ngay sau hoặc song song M2, trước khi mở rộng roleplay diện rộng:
- Bổ sung lesson schema vocabulary set, examples, pronunciation, audio, metadata.
- Vocabulary Preview mặc định; flashcards; nghe từ/nghe câu; phiên âm/nghĩa toggle; đánh dấu mức nhớ.
- Checkpoint nghe-chọn, ghép cặp, điền từ; điều kiện unlock bước sau có cấu hình.
- Lưu tiến độ per-word/per-activity, resume và offline.
- Test flow bài mới, bài đã học dở, refresh, offline restart, chuyển ngôn ngữ.

Exit criteria: 100% bài mẫu có vocabulary set hợp lệ; người học không thể vô tình bỏ qua bước từ vựng; tiến độ được khôi phục chính xác; các tiêu chí 1–5 trong tài liệu 12 đều đạt.
