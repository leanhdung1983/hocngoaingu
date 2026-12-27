# STATUS — Polyglot Voice Studio 4.0

**Cập nhật:** 27/12/2026  
**Kiến trúc lưu trữ:** 100% JSON / JSONL (Zero SQL — xem [0001-json-only-storage.md](file:///d:/MultiLang_Voice/docs/adr/0001-json-only-storage.md))

## Tổng kết hoàn thiện & kiểm chứng

| Thành phần | Trạng thái | Kết quả kiểm chứng |
|---|---|---|
| **Đặc tả & JSON Schemas v2.0.0** (`lesson`, `user_profile`, `progress_store`, `curriculum_seed`, `openapi.yaml` 31 paths, `docs/13` blueprint) | Hoàn thành | Hợp lệ JSON/YAML |
| **Học liệu mẫu (6 bài)** — `EN` (`Pre-A1`, `A1`), `ZH` (`Pre-HSK1`, `HSK1`), `JA` (`Pre-N5`, `N5`) | Hoàn thành (`draft`) | `validate_curriculum.py`: **6/6 passed** |
| **Backend FastAPI (`apps/api`)** — `JsonFileStore` (atomic write, lock, JSONL), Curriculum, Vocabulary-first unlock & grading, Roleplay, SRS SM-2, Auth (PBKDF2-SHA256, gộp tiến trình ẩn danh→tài khoản), Export/Import `.json` | Hoàn thành | `test_api_json_store.py`: **7/7 passed** (`0.536s`) |
| **Frontend React + TS + Vite + PWA (`apps/web`)** — 3 tab (**Học bài**, **Ôn tập SRS**, **Tài khoản & Sao lưu JSON**), chọn ngôn ngữ & bài học, Vocabulary Preview, Checkpoint, Grammar, Roleplay A/B (text fallback, đổi vai), `manifest.webmanifest`, `sw.js` | Hoàn thành | `tsc && vite build`: **passed** (`512ms`) |

## Hướng dẫn khởi chạy local

```powershell
# Terminal 1 — Backend API (JSON-only, không cần SQL)
cd d:\MultiLang_Voice\apps\api
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend Web/PWA
cd d:\MultiLang_Voice\apps\web
npm run dev
```

Mở trình duyệt tại `http://localhost:5173`.

## Lưu ý / Hạn chế còn lại (khi đưa lên production)
- 6 bài học mẫu đang ở trạng thái `draft` (cần chuyên gia ngôn ngữ duyệt trước khi đổi sang `published` và tắt `INCLUDE_DRAFT_LESSONS`).
- Khi tích hợp STT/TTS cloud và AI Tutor thật, cần cấu hình API key ở backend (không đặt ở frontend) và bổ sung modal đồng ý ghi âm (`consent_id`) trước khi gửi audio.
- `sw.js` hiện cache app shell tĩnh; gói tải audio/bài học lớn vào IndexedDB có thể mở rộng thêm khi có file audio thật.
