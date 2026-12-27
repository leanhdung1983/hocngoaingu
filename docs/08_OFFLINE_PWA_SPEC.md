# 08. OFFLINE & PWA SPECIFICATION

## 1. Mục tiêu offline

PWA phải mở được app shell và cho phép học các lesson đã tải. Không tuyên bố toàn bộ ứng dụng offline nếu AI Tutor, cloud STT hoặc nội dung chưa cache.

## 2. Offline capability matrix

| Tính năng | Offline |
|---|---|
| Mở app shell | Có |
| Bài học đã tải | Có |
| Transcript/giải thích đã tải | Có |
| Audio đã tải | Có |
| Từ vựng/SRS local | Có |
| Roleplay scripted với audio cache | Có |
| Nhập text và lưu tiến độ | Có |
| Native TTS | Tùy thiết bị/voice đã cài |
| Cloud STT | Không |
| AI Tutor cloud | Không |
| Đồng bộ tài khoản | Không, queue chờ online |
| Pronunciation scoring cloud | Không |

## 3. Storage layers

- Cache Storage: app shell, static assets, immutable audio.
- IndexedDB: lesson package, progress events, SRS queue, user settings.
- Do not cache: auth responses, private profile APIs, signed URLs beyond expiry, AI responses with personal content unless policy permits.
- Quota: show storage estimate where supported; allow remove downloaded packs.

## 4. Download package

Manifest per course:
- pack ID/version.
- list lesson IDs/version.
- asset URLs/checksum/size/content type.
- locale.
- minimum app schema version.
- estimated total size.

Download must be resumable where feasible and verify checksums. Publish new version without destroying the currently usable offline version until update succeeds.

## 5. Sync

- Local event queue with unique event IDs.
- Retry with exponential backoff and jitter.
- Idempotent server ingestion.
- Display pending sync count.
- Do not block learning while sync is pending.
- Conflict policy defined in database spec.
- Handle logout on shared device: clear account-private local data or lock it behind account session.

## 6. Service worker

- Cache-first for versioned static assets.
- Stale-while-revalidate for public curriculum metadata where safe.
- Network-first for mutable API data.
- Never cache authenticated/private API by default.
- Explicit cache version and cleanup migration.
- Offline fallback route.
- Update notification with “Update now” and “Later”.

## 7. PWA acceptance

- Valid manifest and icons.
- HTTPS in production.
- Service worker lifecycle tested.
- Install prompt behavior documented per browser.
- Offline app shell works.
- Downloaded lesson works after force close/reopen.
- Update does not corrupt existing package.
- Storage quota failure handled gracefully.
