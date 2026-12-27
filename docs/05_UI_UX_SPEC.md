# 05. UI/UX SPECIFICATION

## 1. Nguyên tắc

- Học tập là trọng tâm; tránh dashboard quá nhiều số liệu.
- Một hành động chính rõ ràng trên mỗi màn hình.
- Listening/Roleplay tối ưu thao tác một tay trên điện thoại.
- Phiên âm và bản dịch có thể ẩn độc lập.
- Trạng thái mạng, microphone, quyền ghi âm và sync phải hiển thị rõ.
- Không dùng màu sắc làm phương tiện duy nhất truyền đạt trạng thái.
- Có keyboard focus, screen-reader labels, reduced motion.

## 2. Sitemap

```text
/
├── onboarding
├── dashboard
├── learn
│   ├── languages/:code
│   ├── courses/:id
│   ├── lessons/:id
│   ├── listening
│   ├── roleplay
│   ├── reflex
│   ├── vocabulary
│   ├── grammar
│   ├── reading-writing
│   └── exam-lab
├── progress
│   ├── skills/:language
│   ├── mistakes
│   └── review
├── downloads
├── settings
└── studio (editor/reviewer)
```

## 3. Màn hình bắt buộc

### Dashboard
- Ba thẻ EN/ZH/JA; ngôn ngữ chính nổi bật.
- Cấp hiện tại, mục tiêu, bài tiếp theo.
- “Tiếp tục học” là CTA chính.
- Lịch ôn đến hạn.
- Tóm tắt kỹ năng theo từng ngôn ngữ, không trộn radar.

### Lesson Player
- Mục tiêu can-do.
- Tiến trình từng bước.
- Audio player: play/pause/replay/speed.
- Transcript, pronunciation, translation toggles.
- Nội dung offline badge chỉ khi asset đã tải đầy đủ.
- Nút tiếp tục và lưu trạng thái.

### Roleplay Studio
- Vai A/B, chỉ rõ lượt hiện tại.
- Audio của hệ thống.
- Nút record/stop; text fallback.
- Hiển thị trạng thái xin quyền microphone.
- Không tự động gửi bản ghi trước khi người học bấm hoàn tất.
- Feedback phân loại: ý nghĩa, ngữ pháp, từ vựng, phát âm (nếu đủ năng lực đánh giá).
- Role swap giữ nguyên phiên.

### Listening Reflex
- Chuẩn bị → phát audio → audio ended → bắt đầu đo latency.
- Không tính thời gian audio đang phát.
- Có chế độ không giới hạn thời gian.
- Cho phép bỏ qua; không phạt người học vì latency đơn lẻ.

### Progress & Mistakes
- Biểu đồ xu hướng và lỗi lặp.
- Giải thích điểm là chỉ báo nội bộ.
- Gợi ý bài ôn có lý do (“đề xuất vì lỗi X lặp lại”), không gán nhãn tiêu cực.
- Có thể bỏ qua/đánh dấu đã xử lý.

### Content Studio
- Danh sách draft/review/published.
- Editor theo cấu trúc; không bắt người biên soạn sửa JSON thô.
- Preview như learner.
- Validate schema, audio locale, attribution, level.
- Review diff giữa version.
- Publish có xác nhận.

## 4. Responsive breakpoints

Đề xuất:
- Mobile: < 640px.
- Tablet: 640–1023px.
- Desktop: ≥ 1024px.

Không khóa xoay màn hình. Roleplay có layout dọc trên mobile, hai cột trên desktop. Bảng quản trị chuyển thành card/list trên màn hình nhỏ.

## 5. Design system

- Typography: font hỗ trợ Latin, Hanzi, Kana; fallback rõ ràng.
- Tokens: spacing, radius, elevation, color, type scale.
- Màu thương hiệu trung tính; màu trạng thái success/warning/error chỉ dùng có ý nghĩa.
- Touch target mục tiêu tối thiểu 44×44 CSS px.
- Có dark/light theme.
- Animation ngắn, có reduced-motion alternative.

## 6. UI states

Mọi màn hình dữ liệu phải thiết kế:
- Loading/skeleton.
- Empty state.
- Error + retry.
- Offline.
- Permission denied.
- Provider unavailable.
- Partial sync.
- Conflict.
- Content update available.
- Expired session.

## 7. Microcopy mẫu

- “Bạn có thể nhập câu trả lời nếu không muốn dùng micro.”
- “Âm thanh chỉ được gửi để xử lý sau khi bạn xác nhận.”
- “Bài này đã tải xuống và có thể học ngoại tuyến.”
- “Chưa thể chấm phát âm ở thiết bị/trình duyệt này; bạn vẫn có thể luyện nội dung.”

## 8. Vocabulary-first trong Lesson Player

- Mặc định mở `Vocabulary Preview` cho bài mới; nếu có tiến độ thì khôi phục bước gần nhất.
- Thanh tiến trình hiển thị rõ: Từ vựng → Ngữ liệu/Ngữ pháp → Nghe → Phát âm → Roleplay → Phản xạ → Kiểm tra → Tổng kết.
- Vocabulary Preview có danh sách từ theo nhóm, flashcard, audio, ví dụ, phiên âm/nghĩa bật tắt, đánh dấu mức độ nhớ và checkpoint.
- Tab từ vựng luôn truy cập lại được; các bước nâng cao hiện trạng thái khóa/mở và lý do.
- Có các khu vực bổ sung: tìm kiếm bài/từ, yêu thích, ghi chú, lịch ôn, lịch sử, tải offline, dashboard kỹ năng.
- Tham chiếu hành vi và acceptance criteria tại `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md`.
