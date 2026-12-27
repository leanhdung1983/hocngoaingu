# 07. SPEECH & AI SPECIFICATION

## 1. Mục tiêu

Cung cấp speech pipeline có thể thay nhà cung cấp, hỗ trợ cả online và offline fallback. Tính năng phải công bố chính xác mức hỗ trợ trên thiết bị hiện tại.

## 2. Capability detection

Khi khởi động:
- Kiểm tra TTS native và danh sách voice/locale.
- Kiểm tra STT browser API nếu muốn dùng; không coi là bảo đảm.
- Kiểm tra media recording, codec và microphone permission.
- Kiểm tra audio assets đã tải.
- Hiển thị capability matrix theo thiết bị.

MDN mô tả Web Speech API gồm SpeechSynthesis và SpeechRecognition; SpeechRecognition có hỗ trợ trình duyệt hạn chế và có thể xử lý qua dịch vụ từ xa. Vì vậy không coi browser STT là nền tảng offline đáng tin cậy.

## 3. TTS strategy

Thứ tự:
1. Audio được biên tập sẵn cho lesson quan trọng.
2. Provider TTS trực tuyến được cấu hình.
3. Native speech synthesis như fallback, có thông báo voice/device phụ thuộc.
4. Text-only fallback nếu không có giọng phù hợp.

Không tạo audio mới mỗi lần người học bấm play nếu có thể cache theo hash của text + locale + voice + rate profile.

## 4. STT strategy

- Online STT qua backend provider adapter.
- Browser STT là optional adapter.
- Offline STT chỉ bật khi có model/runtime phù hợp được cài/tải và thiết bị đáp ứng; đây là capability riêng, không hứa mặc định.
- Text input luôn là fallback bắt buộc.
- Không gửi âm thanh cho provider nếu chưa có consent.
- Giới hạn duration/size, xóa file tạm, timeout và retry có giới hạn.

## 5. Pronunciation assessment

Không suy ra phát âm chuẩn từ transcript đúng. Tách:
- `speech_content_accuracy`: nội dung có đúng ý không.
- `response_relevance`: phù hợp ngữ cảnh không.
- `pronunciation_assessment`: chỉ khi provider có đánh giá phát âm chuyên biệt, phù hợp ngôn ngữ/locale.
- `fluency`: chỉ khi có phép đo được định nghĩa và hiệu chuẩn.
- `response_latency_ms`: thời gian từ audio end đến learner response start.

Mỗi kết quả cần `provider`, `model`, `locale`, `confidence`, `rubric_version`, `limitations`.

## 6. AI Tutor

Input:
- language, level, lesson context, target intent, conversation turns.
- learner preference and consent settings.
- safety/system policy.

Output có cấu trúc:
- response_text.
- intent_detected.
- accepted_response (true/false/uncertain).
- correction_items.
- next_prompt.
- confidence.
- explanation_vi.

Quy tắc:
- Không tự bịa quy tắc ngữ pháp hoặc nguồn chứng chỉ.
- Khi confidence thấp, hỏi lại hoặc trả về “chưa đủ căn cứ”.
- Giữ nội dung trong cấp độ mục tiêu.
- Không tạo nội dung xúc phạm, tình dục, bạo lực hoặc nguy hiểm.
- Không đánh giá người học bằng đặc điểm cá nhân.
- Giới hạn token, thời gian, quota và chi phí.
- Prompt version phải được lưu để tái lập lỗi.

## 7. Privacy & consent

Trước lần ghi âm đầu tiên:
- Nêu rõ mục đích.
- Nêu âm thanh được xử lý ở thiết bị hay gửi tới máy chủ/provider.
- Nêu thời gian lưu.
- Có nút từ chối và text fallback.
- Có nút xóa audio/transcript nếu được lưu.

Mặc định:
- Không lưu raw audio lâu dài.
- Không dùng bản ghi để huấn luyện.
- Không chia sẻ cho bên thứ ba ngoài provider đã công bố.
- API key chỉ ở backend.
- Log không chứa raw audio hoặc transcript đầy đủ.

## 8. Provider contract

Mỗi provider phải khai báo:
- supported_languages/locales.
- streaming/non-streaming.
- max_duration/max_size.
- retention and processing region (nếu nhà cung cấp công bố).
- cost model.
- data processing terms.
- timeout/retry behavior.
- fallback provider.

Không khóa business logic vào SDK riêng của nhà cung cấp.
