# 03. DATABASE SCHEMA

## 1. Nguyên tắc

- UUID cho ID công khai.
- Timestamps UTC.
- Nội dung có version bất biến sau publish.
- Tiến độ tách khỏi nội dung.
- Mỗi bài học có `language_code`, `framework`, `framework_version`, `level_code`.
- JSONB chỉ dùng cho payload linh hoạt; quan hệ chính vẫn là bảng quan hệ.
- Không lưu audio binary trong PostgreSQL; lưu object key và metadata.
- Mọi thao tác đồng bộ có idempotency key.

## 2. ERD logic

```text
users ──< user_language_profiles
users ──< devices
users ──< lesson_progress >── lesson_versions
users ──< learning_events
users ──< srs_items ──< srs_reviews
frameworks ──< curriculum_versions ──< levels
courses ──< course_versions ──< lessons ──< lesson_versions
lesson_versions ──< lesson_assets
lesson_versions ──< lesson_exercises
lesson_versions ──< dialogue_lines
content_reviews ──> lesson_versions
speech_sessions ──< speech_results
```

## 3. Bảng cốt lõi

### Identity
- `users`: id, email, password_hash nullable, display_name, status, created_at.
- `user_roles`: user_id, role.
- `user_language_profiles`: user_id, language_code, priority, goal, current_level_id, target_date.
- `devices`: id, user_id nullable, device_label, last_seen_at, app_version.
- `user_consents`: user_id, consent_type, policy_version, granted_at, revoked_at.

### Curriculum
- `frameworks`: id, language_code, code, name.
- `curriculum_versions`: id, framework_id, version, effective_from, source_url, status.
- `levels`: id, curriculum_version_id, code, display_name, sort_order, is_internal.
- `courses`: id, language_code, slug, title, description.
- `course_versions`: id, course_id, version, status, published_at.

### Content
- `lessons`: id, course_version_id, slug, title, level_id, order_index.
- `lesson_versions`: id, lesson_id, version, content_json, schema_version, review_status, published_at.
- `lesson_assets`: id, lesson_version_id, asset_type, object_key, locale, checksum, license, attribution.
- `content_reviews`: id, lesson_version_id, reviewer_id, status, comments, reviewed_at.

### Learning
- `lesson_progress`: id, user_id nullable, device_id, lesson_version_id, status, progress_json, started_at, completed_at, updated_at, sync_version.
- `learning_events`: id, event_id unique, user_id nullable, device_id, event_type, payload_json, occurred_at, received_at.
- `exercise_attempts`: id, user_id nullable, device_id, exercise_id, answer_json, result_json, created_at.
- `error_records`: id, user_id nullable, language_code, error_code, source_lesson_id, evidence_json, created_at, resolved_at.

### Speech / SRS
- `speech_sessions`: id, user_id nullable, device_id, language_code, provider_code, consent_id, started_at, ended_at, retention_state.
- `speech_results`: id, session_id, transcript, locale, confidence_json, processing_ms, created_at.
- `srs_items`: id, user_id nullable, device_id, language_code, item_type, item_ref, due_at, interval_days, ease_factor, repetitions, lapses, state.
- `srs_reviews`: id, srs_item_id, rating, response_ms, reviewed_at, result_json.

## 4. Sync conflict policy

- Content: server is authoritative; client only caches published versions.
- Progress: append events, then derive latest state; never blindly overwrite.
- Same lesson progress: merge monotonic fields (completed_at, completed exercise IDs) and preserve event history.
- User preferences: last-write-wins using server timestamp plus version, with UI notification if concurrent changes conflict.
- Deletion: tombstone event until all active devices acknowledge or retention period expires.
- Every push endpoint accepts `Idempotency-Key`.

## 5. Data retention

- Raw audio: ephemeral by default; delete after transcription/assessment unless explicit save consent.
- Transcript: retain only when needed for history and user enabled it; provide delete control.
- Operational logs: redact email/token/transcript/audio.
- Account deletion: delete or anonymize user data according to documented retention and legal requirements.
- Backups: encrypted, access controlled, documented retention and restore drills.
