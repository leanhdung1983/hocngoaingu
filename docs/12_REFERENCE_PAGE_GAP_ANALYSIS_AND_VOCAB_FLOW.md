# 12. ĐỐI CHIẾU `index.html` VÀ BỔ SUNG ĐẶC TẢ HỌC TỪ VỰNG

**Mục đích:** dùng `index.html` người dùng cung cấp làm tài liệu tham chiếu UI/chức năng. Đây là bản đối chiếu yêu cầu, không phải chỉ dẫn sao chép nguyên trạng mã nguồn. Giữ lại các hành vi hữu ích, nhưng triển khai lại theo kiến trúc 4.0, có dữ liệu chuẩn, kiểm thử và khả năng offline.

## 1. Luồng học bắt buộc của từng bài

Mỗi bài học phải có bước **Học từ vựng trước**. Không để phần từ vựng chỉ là một tab tùy chọn đứng ngang hàng với hội thoại.

`Mở bài → Xem mục tiêu → Học từ vựng → Kiểm tra nhanh từ vựng → Ngữ liệu/ngữ pháp → Nghe hiểu → Luyện phát âm → Hội thoại/đóng vai → Phản xạ → Kiểm tra tổng hợp → Tổng kết & lịch ôn`.

Quy tắc điều hướng:
- Khi mở bài lần đầu, mặc định vào màn hình `Vocabulary Preview`.
- Người học có thể xem mục tiêu bài học trước, nhưng các hoạt động hội thoại, phản xạ và bài kiểm tra tổng hợp được đánh dấu “Mở sau khi học từ vựng”.
- Hoàn thành bước từ vựng khi đã xem/nghe toàn bộ từ bắt buộc và làm checkpoint. Ngưỡng mặc định 80%; sai được học lại và làm lại, không mất dữ liệu.
- Không khóa cứng người học có nhu cầu truy cập hỗ trợ: có tùy chọn “Ôn lại từ vựng” ở mọi bước; giáo viên/người biên soạn có thể cấu hình số từ tối thiểu và checkpoint.
- Học viên có thể bỏ qua audio nếu thiết bị offline/không hỗ trợ, nhưng vẫn phải xem nội dung và làm checkpoint dạng chữ.
- Tiến độ phải lưu theo từng từ và từng hoạt động, khôi phục đúng vị trí khi tải lại trang/đổi thiết bị.

## 2. Cấu trúc phần học từ vựng

Mỗi từ vựng tối thiểu có:
- `vocabulary_id` ổn định; từ/cụm từ; nghĩa tiếng Việt; loại từ/chức năng; cấp độ; chủ đề.
- Phiên âm phù hợp ngôn ngữ: IPA (Anh), Pinyin + thanh điệu (Trung), Kana/Romaji và ghi chú trường âm/âm ngắt (Nhật). Không hiển thị phiên âm không phù hợp.
- Audio phát âm chuẩn (nếu có) và TTS fallback; ví dụ câu theo đúng ngữ cảnh bài; bản dịch ví dụ.
- Hình/biểu tượng gợi nhớ tùy chọn; collocation, biến thể, lưu ý dùng từ và lỗi dễ nhầm tùy chọn.
- Nguồn, quyền sử dụng, người duyệt và phiên bản nội dung.

Các hoạt động tối thiểu:
1. **Thẻ từ (flashcard):** mặt trước từ, mặt sau phiên âm/nghĩa/ví dụ; lật thẻ; đánh dấu “Chưa nhớ / Đang nhớ / Đã nhớ”.
2. **Nghe từ:** nghe từng từ, nghe chậm/chuẩn, phát lại; với tiếng Trung hỗ trợ nhận biết thanh điệu.
3. **Nghe câu ví dụ:** nghe ngữ cảnh, bật/tắt dịch và phiên âm độc lập.
4. **Luyện phát âm:** ghi âm sau khi có đồng ý; text fallback; không tự nhận là chấm phát âm chính xác nếu chỉ có so khớp transcript.
5. **Ghép từ – nghĩa:** kéo thả hoặc chọn cặp; có phương án bàn phím/trợ năng.
6. **Nhận diện qua âm thanh:** nghe và chọn từ/nghĩa đúng.
7. **Điền từ vào câu:** kiểm tra khả năng dùng từ trong ngữ cảnh.
8. **Tự nhớ lại:** ẩn nghĩa/ẩn từ, gợi nhớ chủ động.
9. **Checkpoint:** trộn dạng câu hỏi; phản hồi đúng/sai có giải thích; cho làm lại.

Số lượng từ không được cố định ở 6 hoặc 10 từ; do biên tập viên cấu hình theo bài và tải lượng nhận thức. Phải có chế độ chia nhóm từ khi danh sách dài.

## 3. Đối chiếu tính năng nhìn thấy trong trang tham chiếu

| Tính năng trong `index.html` | Quyết định cho 4.0 | Yêu cầu triển khai |
|---|---|---|
| Chuyển ngôn ngữ Nhật/Anh/Trung | Giữ và nâng cấp | Chuyển pack không làm mất tiến độ; lưu lựa chọn gần nhất; nội dung/cấp độ luôn thuộc đúng ngôn ngữ. |
| Bộ lọc cấp độ và danh sách bài | Giữ | Tìm kiếm/lọc theo cấp độ, chủ đề, kỹ năng, trạng thái đã học; có bài tiếp theo. |
| Thanh tiến độ tổng | Nâng cấp | Tiến độ theo ngôn ngữ, khóa học, bài, bước; không gộp ba hệ cấp độ thành một thang. |
| Trạng thái microphone | Giữ | Kiểm tra hỗ trợ, quyền truy cập, thiết bị; hướng dẫn khi bị từ chối; luôn có nhập văn bản. |
| Kế hoạch/mục tiêu bài học | Giữ | Mục tiêu can-do, thời lượng gợi ý, hoạt động và tiêu chí hoàn thành. |
| Tab từ vựng và thẻ từ | Nâng cấp thành bước đầu tiên bắt buộc | Bao gồm toàn bộ hoạt động tại mục 2; checkpoint trước khi mở hoạt động tiếp theo. |
| Nút nghe từ/nghe câu | Giữ | Audio asset ưu tiên; TTS adapter dự phòng; tốc độ 0.7x/0.9x/1.0x; quản lý hàng đợi phát. |
| Bật/tắt phiên âm và nghĩa Việt | Giữ | Hai công tắc độc lập, lưu tùy chọn; không làm thay đổi dữ liệu bài. |
| Hội thoại theo vai A/B | Giữ | Chạy từng lượt, AI/hệ thống chỉ đọc vai của mình; đổi vai, phát cả đoạn, phát lại từng câu, dừng/tiếp tục. |
| Nhập văn bản thay micro | Bắt buộc | Có trong roleplay, AI tutor, bài phát âm và mọi bài nói. |
| Giao tiếp AI | Giữ nhưng thay backend | AI Tutor thực sự qua backend gateway; context-bound theo bài/cấp độ; có quota, timeout, retry, fallback kịch bản offline; không giả lập AI bằng điểm heuristic. |
| Kiểm tra nghe – chọn nghĩa | Mở rộng | Nhiều dạng bài, câu hỏi lấy từ blueprint, trộn câu có kiểm soát, giải thích và lưu attempt. |
| Chấm điểm phát âm | Thiết kế lại | Tách transcript similarity khỏi pronunciation assessment; chỉ bật điểm phát âm khi provider/engine phù hợp ngôn ngữ đã được kiểm chứng. |
| Ghi nhận hoàn thành | Mở rộng | Điều kiện hoàn thành theo bước; không chỉ hoàn thành sau một câu trắc nghiệm đúng. |
| Thông báo mẹo dùng Chrome/Edge | Thay bằng capability guide | Hướng dẫn theo trình duyệt/thiết bị, không quảng cáo một trình duyệt là luôn hỗ trợ mọi API. |

## 4. Các chức năng 4.0 cần có thêm ngoài trang tham chiếu

- Onboarding, placement test, mục tiêu và lộ trình cá nhân.
- Dashboard “Tiếp tục học”, bài đề xuất, lịch ôn đến hạn, tải nội dung offline.
- SRS từ vựng/mẫu câu/ngữ pháp/lỗi; ôn tập độc lập với bài gốc.
- Listening comprehension theo nhiều dạng: gist, detail, sequence, dictation/cloze.
- Đọc và viết theo cấp độ; bài tập chính tả, câu, đoạn ngắn; phản hồi có giải thích.
- Ngữ pháp có bài giảng ngắn, ví dụ tối thiểu, đối chiếu lỗi và luyện tập.
- Nhật ký lỗi cá nhân, phân loại lỗi và gợi ý bài học khắc phục.
- Báo cáo kỹ năng riêng từng ngôn ngữ; không so sánh trực tiếp điểm giữa CEFR/HSK/JLPT.
- Tải khóa học/bài học/audio để offline, quản lý dung lượng, xóa gói tải.
- Đồng bộ đa thiết bị có xử lý xung đột; export/delete dữ liệu cá nhân.
- Content Studio: biên soạn, preview, kiểm tra, duyệt, versioning, xuất bản.
- Tìm kiếm bài/từ; đánh dấu yêu thích; ghi chú cá nhân; lịch sử học.
- Accessibility: phụ đề/transcript, bàn phím, screen reader, điều chỉnh tốc độ, reduced motion.
- Cài đặt giọng đọc, giọng vùng miền khi provider hỗ trợ, tốc độ và âm lượng.

## 5. Đánh giá chính xác trang HTML hiện tại (không coi các phần này là đã hoàn thiện)

Từ mã nguồn `index.html`:
- Trang có ba nút ngôn ngữ, bộ lọc sáu tier, danh sách bài, tiến độ, mục tiêu/ngữ pháp/phát âm, thẻ từ, hội thoại, roleplay A/B, chat theo lượt, quiz nghe-chọn, điều chỉnh tốc độ và bật/tắt phiên âm/nghĩa.
- Phần từ vựng đã tồn tại dưới dạng tab riêng và nút “Bắt đầu học Từ vựng ngay”, nhưng chưa được ép thành cổng học đầu tiên trước hội thoại/phản xạ/quiz; chưa có checkpoint/mastery theo từ.
- Hàm chat AI trong HTML đang tạo các lượt hội thoại mẫu theo kịch bản và đánh giá bằng độ tương đồng/việc dùng từ. Đây chưa phải AI Tutor gọi mô hình thực.
- TTS/STT dựa vào Web Speech API của trình duyệt; không phải hệ thống audio/TTS/STT đồng nhất trên mọi nền tảng. Không thể coi là offline speech guarantee.
- Quiz hiển thị một câu tại một thời điểm; cần mở rộng thành bộ câu hỏi và blueprint.
- Danh sách bài và dữ liệu từ vựng trong file là dữ liệu mẫu giới hạn, chưa chứng minh đủ chương trình CEFR/HSK/JLPT.
- Nhãn “JLPT N6” không phải cấp độ JLPT chính thức hiện hành; cần biên tập lại hệ nhãn Nhật thành N5–N1, có thể thêm “Pre-N5” như nhãn nội bộ và phải ghi rõ không phải cấp thi chính thức.
- Hệ HSK phải được version hóa theo chuẩn/phiên bản nội dung lựa chọn; không trộn các hệ HSK 1–6 và HSK 1–9 trong cùng curriculum nếu chưa xác định chuẩn áp dụng.

## 6. Trạng thái và dữ liệu tiến độ

Mỗi bài có `lesson_progress` gồm:
- `current_step_id`, `completed_step_ids`, `unlocked_step_ids`.
- `vocabulary_progress`: trạng thái từng vocabulary item (`new`, `seen`, `practiced`, `mastered`, `needs_review`), số lần nghe/ôn, lần đúng gần nhất.
- `vocabulary_checkpoint`: điểm, số lần làm, đạt/chưa đạt, thời điểm.
- `activity_progress`: roleplay, listening, reflex, grammar, reading, writing, assessment.
- `last_position`, `updated_at`, `sync_version`.

Không lưu raw audio mặc định. Lịch sử transcript/attempt chỉ lưu theo chính sách dữ liệu, quyền riêng tư và lựa chọn người học.

## 7. Tiêu chí nghiệm thu bắt buộc

1. Mở một bài mới luôn vào Vocabulary Preview (hoặc khôi phục đúng bước đang học nếu đã có tiến độ).
2. Không thể mở roleplay/reflex/assessment lần đầu nếu chưa hoàn thành điều kiện từ vựng; UI giải thích rõ cách mở.
3. Đã nghe/xem từng từ; trạng thái từng từ vẫn còn sau refresh và offline restart.
4. Checkpoint có ít nhất: nghe-chọn nghĩa, ghép cặp, điền từ; câu hỏi được xáo trộn có seed để tái lập test.
5. Có thể bật/tắt phiên âm và nghĩa Việt độc lập ở mọi hoạt động có hỗ trợ.
6. Roleplay A/B không đọc thay lượt người học; dừng và đổi vai không làm mất tiến độ.
7. Khi micro không hỗ trợ/bị từ chối, mọi nhiệm vụ nói có text fallback.
8. AI Tutor không trả lời dựa trên giả lập độ tương đồng; provider lỗi thì báo rõ và chuyển sang kịch bản luyện tập.
9. Điểm phát âm chỉ hiển thị khi có engine được xác thực cho locale; nếu không thì ghi nhận transcript hoặc cho tự luyện, không gắn nhãn “điểm phát âm”.
10. Toàn bộ bài mẫu của ba ngôn ngữ có vocabulary, ví dụ, audio/TTS fallback, bản dịch và metadata nguồn/duyệt.
11. Mọi chức năng có loading/empty/error/offline/permission state phù hợp.
12. Test mobile 360px, tablet, desktop; keyboard và screen reader cơ bản.

## 8. Thứ tự ưu tiên cập nhật

- **P0 trước MVP:** Vocabulary-first flow, flashcards, nghe từ/nghe câu, phiên âm/nghĩa toggle, checkpoint, progress per-word, roleplay A/B, text fallback, quiz đa dạng tối thiểu, language/level navigation.
- **P1:** SRS, listening reflex, dashboard, offline download, search/favorites/notes, skill analytics, lỗi cá nhân.
- **P2:** AI Tutor live, chuyên sâu phát âm, reading-writing, exam lab, content studio đầy đủ, cá nhân hóa nâng cao.

Không được lùi Vocabulary-first xuống P1: đây là điều kiện cấu trúc của mọi bài học trong sản phẩm.
