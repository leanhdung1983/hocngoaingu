# 09. TESTING & QUALITY ASSURANCE

## 1. Test pyramid

### Unit
- Curriculum resolver.
- Roleplay state machine.
- SRS scheduler.
- Scoring aggregation.
- Sync merge logic.
- Locale/phonetic format validators.
- API schemas.

### Integration
- API + PostgreSQL.
- Migration up/down.
- Object storage adapter.
- AI/STT/TTS provider mock.
- Consent enforcement.
- Event idempotency.
- Content publish workflow.

### E2E
- Onboarding.
- Lesson flow.
- Roleplay A/B and role swap.
- Text fallback.
- Offline download/use/sync.
- Account delete/export.
- Editor-review-publish.

### Manual/device matrix
- Chrome/Edge desktop.
- Safari macOS/iOS.
- Chrome Android.
- iPad Safari.
- Low bandwidth, offline, permission denied, no microphone.

## 2. Critical acceptance tests

| ID | Kịch bản | Kết quả bắt buộc |
|---|---|---|
| AT-001 | Mở course EN | Chỉ hiển thị CEFR levels |
| AT-002 | Mở course ZH | HSK version được thể hiện |
| AT-003 | Mở course JA | Pre-N5 nội bộ; JLPT chỉ N5–N1 |
| AT-004 | Roleplay learner chọn B | App chỉ phát lượt A |
| AT-005 | Role swap | Vai đổi, nội dung/intent giữ nguyên |
| AT-006 | Không có STT | Text input hoạt động |
| AT-007 | Reflex timer | Bắt đầu sau `audio.ended` |
| AT-008 | Offline lesson | Nội dung/audio đã tải mở được |
| AT-009 | Offline progress | Ghi local và sync sau |
| AT-010 | Lặp sync event | Không tạo bản ghi trùng |
| AT-011 | STT consent bị từ chối | Không upload audio |
| AT-012 | AI content draft | Không xuất hiện trong learner app |
| AT-013 | Audio sai locale | Publish bị chặn hoặc cảnh báo bắt buộc |
| AT-014 | User xóa dữ liệu | Xóa theo chính sách, có xác nhận |
| AT-015 | Provider timeout | Có retry giới hạn và fallback |

## 3. Quality gates

- Unit test coverage mục tiêu ≥ 80% cho domain logic quan trọng; không dùng coverage thay chất lượng.
- Không có lỗi lint/typecheck/build.
- Không có migration chưa kiểm thử.
- E2E critical path pass.
- Không có secret trong repository.
- Dependency scan và security checks pass.
- WCAG review các luồng chính.
- PWA offline tests pass.
- Nội dung phát hành có reviewer và source/license.
- Không có điểm phát âm nếu thiếu chuyên biệt/hiệu chuẩn.

## 4. Security QA

Dùng OWASP ASVS 5.0.0 làm baseline kiểm tra, điều chỉnh phạm vi theo rủi ro ứng dụng. Kiểm tra:
- Auth/session/CSRF.
- RBAC và IDOR.
- Injection/XSS.
- Upload validation.
- Rate limit/abuse.
- Secret management.
- Data encryption in transit/at rest.
- Audit logs.
- Account deletion and backup policy.
- AI prompt injection/data exfiltration boundaries.

## 5. Content QA scorecard

Mỗi bài được review theo:
- Accuracy (ngôn ngữ, phiên âm, dịch).
- Naturalness.
- Level fit.
- Audio-transcript alignment.
- Task clarity.
- Accepted answer coverage.
- License/source completeness.
- Accessibility.

Bài chưa đạt phải quay lại draft; không publish chỉ vì JSON hợp lệ.
