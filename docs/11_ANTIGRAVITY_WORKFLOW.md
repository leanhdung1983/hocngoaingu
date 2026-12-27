# 11. ANTIGRAVITY IDE WORKFLOW

## 1. Agent roles

Dùng một Agent điều phối và các vai trò tác vụ (có thể là subagents nếu môi trường hỗ trợ):
- Product analyst: chuyển PRD thành acceptance criteria.
- Architect: giữ ranh giới module và ADR.
- Frontend engineer: React/PWA/UI.
- Backend engineer: FastAPI/database/API.
- Language data engineer: curriculum packs/schema/import.
- QA engineer: test strategy, fixtures, E2E.
- Security reviewer: threat model, ASVS checklist.

Không để nhiều Agent cùng sửa một file hoặc migration đồng thời nếu không có cơ chế điều phối.

## 2. Thứ tự giao việc

1. Đọc toàn bộ README, docs và AGENT_RULES.
2. Phân tích điểm chưa rõ; ghi `OPEN_QUESTIONS.md`, không tự bịa quyết định có ảnh hưởng lớn.
3. Tạo `IMPLEMENTATION_PLAN.md`, `TASKS.md`, `docs/adr/`.
4. Scaffold repo và chạy CI.
5. Thực hiện M1; chứng minh bằng test.
6. Tiếp tục milestone theo roadmap.
7. Cuối mỗi milestone cập nhật `STATUS.md`, `CHANGELOG.md`, test report.

## 3. Quy tắc task

Mỗi task cần:
- ID.
- Mục tiêu.
- Files/module được phép sửa.
- Acceptance criteria.
- Test command.
- Dependencies.
- Risks.

Task không được mô tả chung chung kiểu “hoàn thiện toàn bộ app”.

## 4. Lệnh/command phải được ghi trong README của codebase

- Cài dependencies.
- Chạy frontend.
- Chạy backend.
- Chạy migration.
- Seed data.
- Chạy unit/integration/e2e.
- Build production.
- Docker compose up/down.
- Tạo backup/restore.

Agent phải xác minh lệnh thực sự chạy; không chỉ viết hướng dẫn dự kiến.

## 5. Quy trình review

Sau mỗi milestone:
- Build/typecheck/lint.
- Unit + integration tests.
- E2E critical path.
- Kiểm tra diff và migration.
- Kiểm tra responsive và keyboard.
- Kiểm tra secrets/dependency.
- Demo luồng thực tế.
- Cập nhật trạng thái và known limitations.

## 6. Không được làm

- Không sinh mock UI rồi tuyên bố tính năng hoàn tất.
- Không hardcode nội dung bài học trong component.
- Không gọi thẳng provider SDK trong domain logic.
- Không để API key ở client.
- Không xóa test để làm CI xanh.
- Không bỏ qua lỗi migration.
- Không tự tạo dữ liệu chứng chỉ/giáo trình không có nguồn.
- Không tự đánh dấu content approved.
