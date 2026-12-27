# 06. LANGUAGE CURRICULUM SPECIFICATION

## 1. Nguyên tắc chung

- Một curriculum engine, ba language packs.
- Không quy đổi cứng CEFR ↔ HSK ↔ JLPT.
- Framework/version phải được lưu cùng bài học và kết quả.
- Cấp nội bộ phải đánh dấu `is_internal=true`.
- Mọi nội dung có source, license, attribution, reviewer, review status.
- “Can-do” là đầu ra nhiệm vụ cụ thể, không chỉ là danh sách ngữ pháp.

## 2. English Pack

Framework: CEFR Pre-A1, A1, A2, B1, B2, C1, C2.

Năng lực theo kỹ năng:
- Reception: listening, reading.
- Production: spoken production, writing.
- Interaction: spoken/written interaction.
- Mediation.
- Phonological control.

Pronunciation adapter:
- IPA, phoneme, word stress, sentence stress.
- Weak forms, connected speech, intonation.
- Accent selection chỉ là lựa chọn nguồn audio; không coi một accent là chuẩn duy nhất.
- Multi-speaker listening.

## 3. Chinese Pack

Framework: HSK 3.0, HSK 1–9; lưu version đề cương. Nhập môn là cấp nội bộ.

Mỗi lexical item tối thiểu:
`hanzi`, `pinyin`, `meaning_vi`, `part_of_speech`, `level`, `syllabus_version`, `example`, `audio_asset_id`, `source`, `license`.

Pronunciation adapter:
- Initial/final.
- Four tones và neutral tone.
- Minimal pairs.
- Tone sandhi khi phù hợp.
- Simplified mặc định; Traditional là chế độ bổ trợ.
- Pinyin có thể bật/tắt.
- Stroke order chỉ hiển thị nếu dữ liệu đáng tin cậy và có giấy phép.

Không gắn bộ từ HSK phiên bản cũ vào HSK 3.0 nếu chưa được đối chiếu và gắn nhãn chính xác.

## 4. Japanese Pack

Framework: JLPT N5–N1; Pre-N5 là cấp nội bộ, không gọi N6.

Pronunciation adapter:
- Hiragana/Katakana.
- Mora, long vowels, sokuon っ.
- Pitch accent khi có nguồn dữ liệu đáng tin cậy.
- Kanji reading gắn theo lexical item/context.
- Furigana bật/tắt; Romaji chỉ hỗ trợ giai đoạn đầu.
- Keigo theo quan hệ và tình huống.

JLPT không trực tiếp đánh giá speaking/writing; ứng dụng cần rubric nội bộ riêng và không tuyên bố tương đương chứng chỉ.

## 5. Cấu trúc curriculum pack

```text
curricula/
  en/
    manifest.json
    levels/
    vocabulary/
    grammar/
    lessons/
    pronunciation/
  zh/
    manifest.json
    levels/
    vocabulary/
    grammar/
    lessons/
    pronunciation/
  ja/
    manifest.json
    levels/
    vocabulary/
    grammar/
    lessons/
    pronunciation/
```

Manifest:
```json
{
  "language_code": "zh-CN",
  "framework": "HSK",
  "framework_version": "3.0",
  "pack_version": "1.0.0",
  "levels": ["HSK1", "HSK2", "HSK3"],
  "content_locale": "vi-VN",
  "review_status": "draft"
}
```

## 6. Lesson learning flow

1. Warm-up: can-do, tình huống, 3–5 từ khóa.
2. First listen: không hiện bản dịch.
3. Decode: transcript, giải thích, phrase chunks.
4. Pronunciation: listen → repeat → feedback phù hợp.
5. Roleplay B: hệ thống A, learner B.
6. Roleplay A: learner A, hệ thống B.
7. Reflex: ẩn transcript, biến thể cùng intent.
8. Transfer: trả lời tự do.
9. Review: lỗi, từ cần ôn, bài tiếp theo.

## 7. Content QA checklist

- Đúng framework/version/level.
- Ngôn ngữ tự nhiên, không dịch máy nguyên xi.
- Transcript khớp audio.
- Pinyin/Kana/Furigana đúng.
- Nghĩa tiếng Việt đúng ngữ cảnh.
- Intent và accepted responses có kiểm thử.
- Có source/license/attribution.
- Audio đúng locale và speaker metadata.
- Không dùng nội dung bản quyền vượt quyền cấp phép.
- Reviewer chuyên môn phê duyệt trước publish.

## 8. Chuẩn dữ liệu từ vựng bắt buộc

Mỗi lesson phải có `vocabulary_set` với ID ổn định, headword/phrase, nghĩa, part of speech hoặc function, level, topic, locale-specific pronunciation, example sentence + translation, audio reference/TTS fallback, source/licence/review metadata. Anh dùng IPA khi phù hợp; Trung dùng Pinyin và thanh điệu; Nhật dùng kana/romaji và ghi chú mora/âm dài/âm ngắt khi cần. Từ vựng phải được học trước các hoạt động giao tiếp chính. Không tự sinh phiên âm bằng quy tắc chung nếu cần xác nhận chuyên môn.

Lưu ý taxonomy: JLPT chính thức dùng N5–N1; “Pre-N5” chỉ được dùng như nhãn nội bộ, không gọi N6 là cấp JLPT. HSK phải gắn curriculum version và ghi rõ hệ chuẩn được chọn.
