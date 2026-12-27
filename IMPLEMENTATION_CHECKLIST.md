# IMPLEMENTATION CHECKLIST

## Before coding
- [ ] Read all specs
- [ ] Record assumptions and open questions
- [ ] Create implementation plan, task list, ADRs
- [ ] Pin dependency versions and create lockfiles
- [ ] Configure CI

## Platform
- [ ] Auth/profile/device
- [ ] Curriculum versioning
- [ ] Content publishing workflow
- [ ] Lesson player
- [ ] Speech adapters
- [ ] Roleplay state machine
- [ ] Offline package manager
- [ ] Sync queue
- [ ] SRS and analytics
- [ ] Three language packs
- [ ] AI Tutor gateway
- [ ] Admin and content studio

## Release
- [ ] Unit/integration/E2E pass
- [ ] Device/browser matrix pass
- [ ] Security review pass
- [ ] Accessibility review pass
- [ ] Backup restore drill pass
- [ ] Production runbook and rollback ready

## Vocabulary-first release gate
- [ ] Lesson schema yêu cầu `vocabulary_set` và `learning_flow`.
- [ ] Bài mới mở Vocabulary Preview đầu tiên.
- [ ] Flashcard, nghe từ, nghe câu ví dụ, phiên âm/nghĩa toggle.
- [ ] Luyện phát âm có text fallback và consent rõ ràng.
- [ ] Checkpoint gồm nghe-chọn, ghép cặp, điền từ.
- [ ] Điều kiện unlock được kiểm tra ở backend.
- [ ] Tiến độ từng từ/từng bước resume sau refresh và offline restart.
- [ ] Có bài mẫu được reviewer duyệt cho EN/ZH/JA.
- [ ] Regression tests cho roleplay A/B, AI Tutor fallback, quiz và progress.
