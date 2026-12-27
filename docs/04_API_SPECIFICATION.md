# 04. API SPECIFICATION

Base path: `/api/v1`. JSON over HTTPS. OpenAPI is the machine-readable contract.

## 1. Authentication

Recommended initial pattern:
- Email/password or trusted OIDC provider.
- Short-lived access token in memory; refresh token in Secure, HttpOnly, SameSite cookie when same-site deployment permits.
- CSRF protection for cookie-authenticated state-changing requests.
- Rate limit login, password reset, AI and speech endpoints.
- Never store long-lived bearer tokens in localStorage.
- Device-local anonymous profile is allowed; linking to account must merge safely.

## 2. Common response

Success:
```json
{"data": {}, "meta": {"request_id": "uuid"}}
```

Error:
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Dữ liệu không hợp lệ.",
    "details": [{"field": "locale", "reason": "unsupported"}]
  },
  "meta": {"request_id": "uuid"}
}
```

## 3. Endpoint catalogue

| Method | Endpoint | Mục đích |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/auth/register` | Tạo tài khoản |
| POST | `/auth/login` | Đăng nhập |
| POST | `/auth/refresh` | Làm mới phiên |
| POST | `/auth/logout` | Đăng xuất |
| GET | `/me` | Hồ sơ |
| PATCH | `/me` | Cập nhật hồ sơ |
| GET | `/curricula` | Danh sách chương trình |
| GET | `/curricula/{id}/levels` | Cấp độ |
| GET | `/courses` | Danh sách khóa học |
| GET | `/courses/{id}` | Chi tiết khóa |
| GET | `/lessons/{id}` | Bài học đã publish |
| GET | `/lessons/{id}/manifest` | Asset và offline package |
| POST | `/progress/events` | Push event tiến độ |
| GET | `/progress/snapshot` | Lấy snapshot đồng bộ |
| POST | `/speech/transcriptions` | STT qua adapter |
| POST | `/speech/synthesis` | TTS hoặc lấy audio đã cache |
| POST | `/roleplay/sessions` | Tạo phiên |
| POST | `/roleplay/sessions/{id}/turns` | Nộp câu trả lời |
| POST | `/assessment/evaluate` | Đánh giá |
| GET | `/srs/due` | Mục đến hạn |
| POST | `/srs/reviews` | Gửi kết quả ôn |
| POST | `/ai/tutor/messages` | AI Tutor |
| GET | `/analytics/overview` | Dashboard |
| POST | `/content/lessons` | Tạo draft (editor) |
| POST | `/content/lessons/{id}/submit-review` | Gửi duyệt |
| POST | `/content/lessons/{id}/publish` | Publish (reviewer/admin) |

## 4. Speech upload contract

Ưu tiên upload trực tiếp tới object storage bằng signed URL nếu file lớn. API chỉ nhận metadata và object key. Nếu gửi multipart qua API:
- Giới hạn dung lượng/thời lượng.
- Validate MIME bằng nội dung thực, không chỉ extension.
- Không nhận executable.
- Xóa file tạm sau xử lý.
- Có consent ID hợp lệ.
- Rate limit và quota theo user/device.

## 5. Roleplay turn payload

```json
{
  "client_turn_id": "uuid",
  "input_mode": "text",
  "text": "Could you tell me the way to the station?",
  "audio_asset_id": null,
  "started_at": "2026-12-27T02:00:00Z",
  "submitted_at": "2026-12-27T02:00:04Z"
}
```

Response:
```json
{
  "data": {
    "accepted": true,
    "assessment": {
      "response_relevance": "appropriate",
      "content_feedback": "Câu trả lời phù hợp tình huống.",
      "language_feedback": [],
      "confidence": "medium"
    },
    "next_turn_available": true
  }
}
```

Không trả về điểm pronunciation nếu adapter không có bộ đánh giá phù hợp.

## 6. API rules

- Validate input bằng Pydantic.
- Pagination cursor cho danh sách lớn.
- Filter/sort được allowlist.
- Idempotency cho progress, attempts, review.
- `429` khi vượt quota; `503` khi provider tạm lỗi.
- Không trả stack trace hoặc secret.
- Mọi endpoint admin/editor cần RBAC.
- API breaking change phải tăng version hoặc giữ tương thích.

## 7. Vocabulary-first APIs (bổ sung)

- `GET /lessons/{lesson_id}/vocabulary`: danh sách từ theo thứ tự, kèm pronunciation, examples, audio metadata và trạng thái cá nhân.
- `PUT /vocabulary/{vocabulary_id}/progress`: cập nhật seen/listen/practice/mastered; idempotent theo event ID.
- `POST /lessons/{lesson_id}/vocabulary-checkpoints`: nộp checkpoint, trả score, passed, sai ở đâu và bước được mở tiếp.
- `GET /lessons/{lesson_id}/learning-flow`: trả thứ tự bước, trạng thái locked/available/in_progress/completed và quy tắc mở.
- `PUT /lessons/{lesson_id}/steps/{step_id}/progress`: lưu vị trí/tiến độ từng bước.

Server phải xác thực điều kiện mở bước, không chỉ dựa vào trạng thái UI. Offline client được phép ghi event vào hàng đợi; khi sync server xác minh và reconcile. API không cho client tự gửi `passed=true` mà không có đáp án/điểm có thể kiểm chứng.
