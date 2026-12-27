# OPEN QUESTIONS — Polyglot Voice Studio 4.0

Các quyết định cần chủ dự án xác nhận trước hoặc trong quá trình triển khai M1.

| ID | Chủ đề | Câu hỏi / Quyết định cần chốt | Đề xuất mặc định | Trạng thái |
|---|---|---|---|---|
| OQ-001 | Lưu trữ không dùng SQL | Chốt lưu toàn bộ dữ liệu người học bằng **file JSON cục bộ + JSONL** (qua Repository interface) cho MVP, hay cần kết nối **Document DB (MongoDB/Firestore)** ngay từ đầu? | File JSON + atomic write + lock (xem `docs/adr/0001-json-only-storage.md`) | Pending review |
| OQ-002 | Số lượng người dùng dự kiến | Ứng dụng phục vụ cá nhân/gia đình/nhóm nhỏ (< 50–100 người) hay triển khai public nhiều server? | Cá nhân / nhóm nhỏ tự host (single instance) | Pending review |
| OQ-003 | Nhà cung cấp TTS/STT/LLM | Sử dụng provider nào (Azure/Google/OpenAI/Whisper/Gemini) và giới hạn ngân sách hàng tháng? | Adapter abstraction + mock provider trong dev/CI | Pending review |
| OQ-004 | Nguồn học liệu & âm thanh | Ai chịu trách nhiệm biên soạn và duyệt nội dung `en`/`zh`/`ja`? Có audio bản quyền sẵn không hay dùng TTS cache? | Bộ bài mẫu được gắn `draft` cho đến khi reviewer duyệt | Pending review |
| OQ-005 | Chế độ ẩn danh vs tài khoản | Có bắt buộc đăng nhập để học không, hay mở chế độ học cục bộ (anonymous) mặc định? | Mở anonymous local-first; đăng nhập tùy chọn để đồng bộ | Pending review |
| OQ-006 | Thuật toán SRS | Giữ SM-2 cho MVP rồi nâng cấp FSRS sau hay triển khai FSRS ngay? | SM-2 kèm `scheduler_version` (`docs/adr/0004-auth-versioning-srs.md`) | Pending review |
| OQ-007 | Lưu trữ file audio/ảnh local | Dùng filesystem cục bộ (`data/media/`) hay MinIO/S3 cho dev & self-host? | Local filesystem adapter + checksum SHA-256 | Pending review |
| OQ-008 | File tham chiếu `index.html` | `docs/12` tham chiếu `index.html` nhưng file này không có trong workspace. Yêu cầu trong `docs/12` đã đủ làm chuẩn chưa? | Dùng `docs/12` làm chuẩn chính thức | Pending review |
