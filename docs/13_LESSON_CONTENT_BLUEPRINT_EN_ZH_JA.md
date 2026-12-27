# 13. BLUEPRINT NỘI DUNG BÀI HỌC CHI TIẾT — ANH (CEFR), TRUNG (HSK 3.0), NHẬT (JLPT)

**Phiên bản:** 1.0  
**Ngày:** 27/12/2026  
**Mục đích:** Chuẩn hóa số lượng từ vựng, độ dài/ngữ vực hội thoại, trọng tâm ngữ âm – ngữ pháp, số bài học và ma trận bài tập cho từng cấp độ của cả 3 ngôn ngữ trong Polyglot Voice Studio 4.0. Mọi bài học JSON trong `curricula/` phải tham chiếu tài liệu này và hợp lệ theo [lesson.schema.json](file:///d:/MultiLang_Voice/contracts/lesson.schema.json) (`v2.0.0`).

> [!IMPORTANT]
> **Nguyên tắc học thuật bắt buộc**
> - **Không quy đổi cứng** CEFR ↔ HSK ↔ JLPT. Mỗi ngôn ngữ dùng một hệ khung năng lực độc lập.
> - **HSK 3.0** có số liệu chính thức về từ vựng, chữ Hán (nhận diện / viết tay) và điểm ngữ pháp.
> - **JLPT** (từ 2010) và **CEFR** **không** công bố danh sách từ vựng/Kanji thi chính thức; các con số dưới đây là **ước lượng sư phạm tham chiếu** từ tài liệu giáo dục chuẩn.
> - **JLPT tuyệt đối không gọi là N6.** `Pre-N5` và `Pre-HSK1` (Nhập môn) là cấp nội bộ (`internal: true`).

---

## 1. Quy chuẩn sư phạm chung (Vocabulary-first cho người Việt)

### 1.1. Tải lượng nhận thức mỗi bài (`vocabulary_set`)
Nghiên cứu tiếp thu ngôn ngữ thứ hai (SLA) cho thấy người học trưởng thành nhớ hiệu quả nhất khi mỗi phiên học nạp **từ 6–15 mục từ/cụm từ mới** (tùy cấp độ và độ trừu tượng). Vì vậy:
- **Từ vựng không chỉ là từ đơn** mà bao gồm **collocation / cụm giao tiếp (lexical chunks)** (ví dụ: EN *Could you repeat that?*, ZH *请问洗手间在哪儿？*, JA *もう一度お願いします*).
- Khi một bài cấp cao có > 15 từ, UI bắt buộc **chia nhóm (`group_label`)** 6–8 từ/nhóm.
- **Tỉ lệ tái xuất hiện (Recycling):** mỗi bài mới phải lồng ghép lại **30–40% từ vựng/mẫu câu từ 3 bài liền trước** trong hội thoại và bài nghe để tránh học trước quên sau.

### 1.2. Cấu trúc luồng học chuẩn trong JSON (`learning_flow`)
1. `vocabulary_preview` (`order: 0`, bắt buộc) — Flashcard, nghe từ, nghe câu ví dụ, bật/tắt phiên âm & nghĩa Việt, đánh dấu mức nhớ.
2. `vocabulary_checkpoint` — Trộn tối thiểu 3 dạng: nghe-chọn (`listen_choose`), ghép cặp (`match_pairs`), điền từ (`fill_blank`). Ngưỡng mở khóa mặc định: **≥ 80%**.
3. `grammar` — Ngữ liệu & điểm ngữ pháp cốt lõi của bài (1–3 điểm/bài), giải thích ngắn gọn kèm so sánh lỗi người Việt hay mắc.
4. `listening` — Nghe hiểu theo tình huống (lần 1 ẩn dịch; lần 2 mở transcript/giải thích).
5. `pronunciation` — Trọng tâm ngữ âm đặc thù từng ngôn ngữ (có consent trước khi ghi âm + text fallback bắt buộc).
6. `roleplay` — Hội thoại đóng vai A/B (không tự phát lượt người học, hỗ trợ đổi vai).
7. `reflex` — Nghe phản xạ (bắt đầu tính latency sau khi `audio.ended`, biến thể cùng intent).
8. `reading` / `writing` — Đọc hiểu ngắn & luyện viết/đặt câu theo cấp.
9. `assessment` — Kiểm tra tổng hợp (nhiều dạng câu hỏi, có giải thích tiếng Việt).
10. `summary` / `review` — Tổng kết từ cần ôn, đẩy vào hàng đợi SRS (`srs/items.json`).

---

## 2. TIẾNG ANH — CEFR (2020 Companion Volume)

*(Lưu ý: CEFR là khung năng lực “can-do”, không có danh sách từ vựng chính thức. Số từ dưới đây là ước lượng tích lũy tham chiếu theo English Vocabulary Profile / Cambridge.)*

| Cấp độ | Từ vựng tích lũy (ước lượng) | Từ mới / bài | Số bài đề xuất (lộ trình lõi) | Thời lượng / bài | Hội thoại giao tiếp (số lượt, độ dài, tốc độ, ngữ vực) | Trọng tâm ngữ âm & ngữ pháp |
|---|---|---|---|---|---|---|
| **Pre-A1** | ~100–250 | 6–8 | 15–20 | 12–15 phút | 4–6 lượt; câu 3–6 từ; tốc độ 0.75–0.85×; tình huống sinh tồn (chào, số, đồ vật, hỏi tên) | Bảng chữ cái, âm đơn dễ nhầm của người Việt (`/θ ð ʃ ʒ r l/`), âm cuối `/s z t d/`; `to be`, đại từ, mệnh lệnh đơn |
| **A1** | ~500–600 | 8–10 | 30–40 | 15–20 phút | 6–8 lượt; câu 5–9 từ; 0.85×; đời sống cơ bản (mua sắm, gọi món, chỉ đường, gia đình, giờ giấc) | Trọng âm từ 2 âm tiết, nối âm cơ bản, `-s/-ed`; Present Simple/Continuous, `can`, `there is/are`, giới từ `in/on/at` |
| **A2** | ~1.000–1.200 | 10–12 | 40–50 | 20–25 phút | 8–10 lượt; câu 7–12 từ; 0.9×; giao tiếp quen thuộc (đặt phòng, đi khám, công việc cơ bản, kể chuyện cuối tuần) | Weak forms (`/ə/`, `to`, `for`, `can`), ngữ điệu câu hỏi Yes/No vs Wh-; Past Simple, `going to`, so sánh, lượng từ |
| **B1** | ~2.000–2.500 | 12–14 | 50–60 | 25–30 phút | 10–14 lượt; câu 10–18 từ; 1.0× (đa giọng US/UK); xử lý phát sinh (phỏng vấn, khiếu nại, họp nhóm, giải thích ý kiến) | Connected speech (linking, assimilation, elision), sentence stress nhấn ý; Present Perfect, câu điều kiện 0–2, bị động, mệnh đề quan hệ |
| **B2** | ~4.000–5.000 | 12–15 (chia 2 nhóm) | 50–60 | 30–35 phút | 12–16 lượt; tranh luận/thuyết trình ngắn; 1.0–1.05×; 2 ngữ vực (bán trang trọng & công sở/học thuật) | Ngữ điệu biểu cảm (hedging, politeness, irony nhẹ), giảm âm nhanh; điều kiện 3/hỗn hợp, đảo ngữ cơ bản, modal suy luận, collocations & phrasal verbs |
| **C1** | ~7.000–8.000 | 12–15 (chia 2 nhóm) | 40–50 | 35–45 phút | 14–18 lượt; đa người nói (3 người), podcast/họp chiến lược; 1.0–1.1×; trang trọng/chuyên sâu | Nhịp điệu câu dài, contrastive stress, nhận diện ẩn ý & thái độ người nói; cleft sentences, đảo ngữ nâng cao, nominalisation, idioms đúng ngữ cảnh |
| **C2** | ~10.000–15.000+ | 10–15 (cụm sắc thái) | 30–40 | 40–50 phút | 16–20+ lượt hoặc monologue học thuật/báo chí/phản biện; tốc độ tự nhiên; chuyển đổi ngữ vực linh hoạt | Sắc thái từ gần nghĩa (connotation/register), hài hước/châm biếm, lập luận học thuật và tổng hợp nguồn (mediation) |

### Lỗi chuyển di điển hình của người Việt cần đưa vào bài tập tiếng Anh
- Nuốt âm cuối (`nice` vs `nine`, `like` vs `light`, `-s/-es/-ed`).
- Không phân biệt nguyên âm dài/ngắn (`ship/sheep`, `full/fool`).
- Đọc đều từng âm tiết kiểu tiếng Việt thay vì **stress-timed rhythm** (nhấn trọng âm từ & nuốt âm yếu).
- Nhầm thì quá khứ/hiện tại hoàn thành do tiếng Việt dùng trạng từ (`đã`, `rồi`, `vừa`) thay vì chia động từ.

---

## 3. TIẾNG TRUNG — HSK 3.0 (Chuẩn 3 chiều: Từ – Chữ – Ngữ pháp)

Số liệu **tích lũy chính thức HSK 3.0**:

| Cấp độ | Từ vựng tích lũy | Chữ nhận diện | Chữ viết tay | Điểm ngữ pháp tích lũy | Từ mới / bài | Số bài đề xuất | Hội thoại (lượt, tốc độ, đặc trưng) |
|---|---|---|---|---|---|---|---|
| **Pre-HSK1 (Nhập môn — nội bộ)** | ~60–80 | 30–50 nét/bộ thủ | 0 (làm quen nét cơ bản) | ~10 | 6–8 | 10–12 | 4–6 lượt; câu rất ngắn 2–5 chữ; 0.7–0.8×; Pinyin mặc định bật; chào hỏi, số đếm, cảm ơn/xin lỗi |
| **HSK 1** | 300 | 246 | — | 70 | 8–10 | 25–30 | 6–8 lượt; câu 4–8 chữ; 0.8×; Pinyin bật/tắt tùy chọn; sinh hoạt tối thiểu (tên, quốc tịch, ăn uống, mua bán, thời gian) |
| **HSK 2** | 500 (+200) | 371 | 100 | 148 (+78) | 8–10 | 25–30 | 6–10 lượt; câu 6–10 chữ; 0.85×; giao tiếp thường ngày (đi lại, thời tiết, đặt lịch, sở thích, hỏi đường) |
| **HSK 3** | 1.000 (+500) | 655 | 250 | 244 (+96) | 10–12 | 40–45 | 8–12 lượt; câu 8–14 chữ; 0.9×; mô tả kinh nghiệm, so sánh, thuê nhà, công việc/học tập đơn giản |
| **HSK 4** | 2.000 (+1.000) | 1.096 | 400 | 339 (+95) | 12–14 | 55–65 | 10–14 lượt; hội thoại nhiều đoạn, 0.95–1.0×; bắt đầu **ẩn Pinyin mặc định** khi nghe/đọc; bàn luận kế hoạch, văn hóa, xã hội gần gũi |
| **HSK 5** | 3.600 (+1.600) | 1.527 | 550 | 409 (+70) | 12–15 (chia 2 nhóm) | 70–80 | 12–16 lượt; tin tức, phỏng vấn, tranh luận ngắn; 1.0×; xuất hiện thành ngữ 4 chữ (成语) thông dụng & từ nối văn viết |
| **HSK 6** | 5.400 (+1.800) | 1.940 | 700 | 459 (+50) | 14–16 (chia 2 nhóm) | 80–90 | 14–18 lượt; đa ngữ cảnh xã hội, kinh tế, công nghệ, ý kiến trái chiều; phân biệt sắc thái từ đồng nghĩa gần nhau |
| **HSK 7** | *(nhóm 7–9: 11.000)* | *(3.088)* | *(1.200)* | *(593)* | 12–15 (chuyên đề) | 60–70 | Chuyển sang chuyên môn/học thuật/công sở cao cấp; hội thoại + bản tin/bài giảng dài; bắt đầu tiếp cận cấu trúc bán văn ngôn |
| **HSK 8** | *(nhóm 7–9: 11.000)* | *(3.088)* | *(1.200)* | *(593)* | 12–15 (chuyên đề) | 60–70 | Thảo luận chính sách, nghiên cứu, phân tích văn bản phức tạp; phân biệt ngữ vực khẩu ngữ/chính luận/văn chương |
| **HSK 9** | 11.000 (tích lũy) | 3.088 | 1.200 | 593 | 12–15 (tinh hoa) | 60–70 | Giao tiếp/dịch thuật/lập luận cấp chuyên gia, điển cố, thành ngữ sâu, hiểu sắc thái hàm ngôn và văn hóa đa vùng |

*(Ghi chú UI/Data: trong [curriculum_seed.json](file:///d:/MultiLang_Voice/database/seeds/curriculum_seed.json), `HSK7`, `HSK8`, `HSK9` được giữ thành 3 bản ghi riêng biệt với `ui_group: "HSK7-9"` để vừa đúng bài thi chung HSK 7–9 vừa giữ được phân tầng bài học sâu dần.)*

### Lưu ý sư phạm đặc thù tiếng Trung cho người Việt
- **Khai thác Hán-Việt thông minh (nhưng chống “bẫy giả bạn”):**
  - Tích cực: giúp đoán nghĩa nhanh (ví dụ *经济* kinh tế, *准备* chuẩn bị).
  - Bẫy cần đánh dấu trong `usage_notes`: từ đồng âm khác nghĩa hoặc lệch nghĩa (*紧张* ≠ khẩn trương theo nghĩa tiếng Việt mà là lo lắng/hồi hộp; *容易* dễ chứ không phải dung dị; *便宜* rẻ).
- **Ngữ âm & Thanh điệu bắt buộc ở Pre-HSK1 → HSK 2:**
  - Âm bật hơi (`p/t/k/q/ch/c`) vs không bật hơi (`b/d/g/j/zh/z`).
  - Nhóm mặt lưỡi (`j/q/x`) vs uốn lưỡi (`zh/ch/sh/r`) vs đầu lưỡi (`z/c/s`).
  - **Biến điệu (Tone sandhi):** hai thanh 3 đi liền (`你好`), biến điệu của `不` và `一`, thanh nhẹ (`东西`, `妈妈`).
- **Chữ Hán:** ưu tiên nhận diện (recognition) ở mọi cấp; viết tay/gõ Pinyin tách thành hai chế độ để không làm nản người học giao tiếp.

---

## 4. TIẾNG NHẬT — Pre-N5 (Nội bộ) & JLPT N5 → N1

*(Ghi chú chính thức: Japan Foundation & JEES không công bố danh sách từ vựng/Kanji thi JLPT kể từ 2010. Các con số dưới đây là ước lượng tham chiếu phổ biến. JLPT không trực tiếp kiểm tra Nói/Viết nên ứng dụng xây rubric nội bộ riêng.)*

| Cấp độ | Từ vựng tích lũy (ước lượng) | Kanji tích lũy (ước lượng) | Từ mới / bài | Số bài đề xuất | Hội thoại (lượt, tốc độ, thể câu / kính ngữ) | Trọng tâm ngữ âm, chữ viết & ngữ pháp |
|---|---|---|---|---|---|---|
| **Pre-N5 (Nội bộ — không gọi N6)** | ~100–150 | 0 (Hiragana + Katakana) | 6–8 | 12–16 | 4–6 lượt; câu cực ngắn; 0.7–0.8×; Romaji + Kana (tắt dần Romaji từ cuối Pre-N5) | 46 Hiragana, 46 Katakana, âm đục/bán đục, âm ghép (`きゃ/しゅ`), **trường âm** (`おばさん` vs `おばあさん`), **âm ngắt** (`きて` vs `きって`), chào hỏi sinh tồn |
| **N5** | ~800 | ~100 | 8–10 | 35–40 | 6–8 lượt; câu ngắn; 0.8–0.85×; thể lịch sự (`です/ます`); mua sắm, hỏi đường, giờ giấc, gia đình, thói quen | Mora đều nhịp (khác âm tiết Việt), khử thanh nguyên âm (`です`, `ました` cuối câu), trợ từ nền (`は/が/を/に/で/へ/と`), chia thể `て/ない/た` cơ bản |
| **N4** | ~1.500 | ~300 | 10–12 | 40–45 | 8–10 lượt; 0.85–0.9×; song song **thể lịch sự** (người lạ/công sở) và **thể thường** (bạn bè); nhờ vả, xin phép, kế hoạch, kinh nghiệm | Pitch accent cơ bản (phân biệt từ đồng âm như `橋/箸/雨/飴` khi có dữ liệu tin cậy), câu cho–nhận (`あげる/くれる/もらう`), bị động, sai khiến, điều kiện (`たら/ば/なら/と`) |
| **N3** | ~3.700 | ~650 | 12–14 | 60–70 | 10–14 lượt; 0.95–1.0×; bắt đầu **giảm Furigana mặc định** ở từ đã học; hội thoại công sở cơ bản, bạn bè, dịch vụ, phản hồi tự nhiên (**あいづち**: `なるほど/そうですね/たしかに`) | Khẩu ngữ rút gọn (`ちゃう/なきゃ/てる`), kính ngữ nền tảng (`尊敬語/謙譲語` phổ biến), biểu đạt cảm xúc/giả định/nhượng bộ |
| **N2** | ~6.000 | ~1.000 | 12–15 (chia 2 nhóm) | 75–85 | 12–16 lượt; 1.0×; họp nhóm, email/trình bày báo cáo, tin tức xã hội, tranh luận mức trung–cao; **chuyển đổi ngữ vực** lịch sự ↔ trang trọng | Cấp độ từ ghép Hán-Nhật (kango) & từ tượng thanh/tượng hình (onomatopoeia), câu lồng nhiều mệnh đề, văn viết báo chí & kính ngữ công sở (`Keigo` chuẩn) |
| **N1** | ~10.000 | ~2.000 | 12–15 (chia 2 nhóm) | 85–100 | 14–18 lượt; tốc độ tự nhiên; thảo luận chuyên sâu, bài giảng, văn bản pháp lý/xã luận/văn học, hiểu hàm ý từ chối gián tiếp kiểu Nhật | Phân biệt sắc thái tinh vi giữa các cấu trúc ngữ pháp cổ/trang trọng, kính ngữ phức hợp, `音読み/訓読み` theo ngữ cảnh và đọc nhanh không Furigana |

### Lưu ý sư phạm đặc thù tiếng Nhật cho người Việt
- **Chữ Kanji theo ngữ cảnh (không học rời rạc 1 âm):** mỗi `vocabulary_item` gắn reading (`kana`) theo đúng từ ghép trong câu ví dụ.
- **Lợi thế Hán-Việt:** giúp nhớ nghĩa gốc Kanji nhanh hơn hẳn học viên phương Tây, nhưng cần cảnh báo từ **Wasei-kango / lệch nghĩa** (*勉強* học tập chứ không phải miễn cưỡng; *手紙* thư tay chứ không phải giấy vệ sinh; *丈夫* khỏe mạnh chứ không phải chồng).
- **Nhịp Mora:** người Việt hay nuốt trường âm (`おおきい` thành `おきい`) và bỏ qua âm ngắt `っ` (`きって` thành `きて`) — bắt buộc có bài tập nghe cặp tối thiểu (minimal pairs) ở Pre-N5 và N5.
- **Không dùng Romaji kéo dài:** tắt Romaji mặc định từ cuối Pre-N5/đầu N5; chỉ giữ công tắc hỗ trợ khi người học cần.

---

## 5. Ma trận định lượng bài tập (Exercise Blueprint) theo từng cấp

Áp dụng cho **1 bài học hoàn chỉnh** trong mảng `learning_flow`:

| Loại bước / Bài tập | Sơ cấp (Pre-A1/A1, Pre-HSK1/HSK1–2, Pre-N5/N5–N4) | Trung cấp (A2–B1, HSK 3–4, N3) | Cao cấp (B2–C2, HSK 5–9, N2–N1) |
|---|---|---|---|
| **Vocabulary Checkpoint** | 6–8 câu (nghe-chọn 40%, ghép cặp 30%, điền từ 30%) | 8–10 câu (nghe-chọn 30%, ghép cặp 20%, điền từ/collocation 50%) | 10–12 câu (điền sắc thái từ 40%, nghe nhanh chọn ý 30%, chọn ngữ vực phù hợp 30%) |
| **Nghe hiểu (`listening`)** | 3–4 câu (ý chính + chi tiết số/giờ/địa điểm) | 4–5 câu (ý chính, trình tự, thái độ người nói, cloze) | 5–6 câu (hàm ý, ý kiến trái chiều, tổng hợp đa người nói, tốc độ tự nhiên) |
| **Phát âm (`pronunciation`)** | 4–6 từ/cặp tối thiểu (âm cuối EN, thanh điệu ZH, trường âm/âm ngắt JA) | 3–4 câu (trọng âm câu EN, biến điệu/uốn lưỡi ZH, nối câu & pitch JA) | 2–3 đoạn ngắn (shadowing giữ ngữ điệu, nhấn tương phản, nhịp điệu tự nhiên) |
| **Roleplay A/B (`roleplay`)** | 1 kịch bản chính × 2 vai (B rồi A), câu gợi ý rõ | 1 kịch bản chính + 1 biến thể tình huống × 2 vai | 1 kịch bản mở/phản biện + đổi ngữ vực (thân mật ↔ trang trọng) |
| **Phản xạ (`reflex`)** | 4–6 câu hỏi ngắn, mục tiêu gợi ý ≤ 5–6s (không phạt nếu vượt) | 5–6 câu biến thể cùng intent, gợi ý ≤ 4–5s | 5–6 câu xử lý tình huống bất ngờ / hỏi lại lịch sự, gợi ý ≤ 4s |
| **Đọc hiểu (`reading`)** | 1 đoạn ngắn 40–80 từ/chữ + 2–3 câu hỏi | 1 đoạn 120–250 từ/chữ + 3–4 câu hỏi | 1–2 đoạn 300–600+ từ/chữ (bài báo/email/báo cáo) + 4–5 câu hỏi suy luận |
| **Viết / Tạo câu (`writing`)** | 2–3 câu theo mẫu (`fill_blank`/sắp xếp/đặt câu) | 1 đoạn ngắn 40–80 từ/chữ (tin nhắn, email đơn giản, mô tả) | 1 bài ngắn 120–250+ từ/chữ (tóm tắt, email trang trọng, phản biện ngắn) |
| **Kiểm tra tổng hợp (`assessment`)** | 6–8 câu trộn kỹ năng | 8–10 câu trộn kỹ năng | 10–12 câu trộn kỹ năng (có giải thích lỗi & ngữ vực) |

---

## 6. Quy tắc đặt mã bài học & cấu trúc thư mục JSON

Để đồng bộ với [0001-json-only-storage.md](file:///d:/MultiLang_Voice/docs/adr/0001-json-only-storage.md) và [lesson.schema.json](file:///d:/MultiLang_Voice/contracts/lesson.schema.json):

```text
curricula/
  en/
    cefr-a1/
      en-a1-shopping-01@1.0.0.json
  zh/
    hsk3-hsk1/
      zh-hsk1-ordering-01@1.0.0.json
  ja/
    jlpt-n5/
      ja-n5-direction-01@1.0.0.json
```

**Checklist kiểm duyệt chuyên môn trước khi chuyển `content_review_status` từ `draft` → `published`:**
1. Đúng số lượng từ vựng theo dải cấp độ (không nhồi > 15 từ không chia nhóm).
2. 100% mục từ có câu ví dụ đúng ngữ cảnh, bản dịch tiếng Việt tự nhiên (không dịch máy cứng) và phiên âm đúng chuẩn ngôn ngữ (`ipa` / `pinyin` + `tone_pattern` / `kana` + `romaji` + `notes`).
3. Hội thoại khớp độ dài, ngữ vực, tốc độ theo cấp; mỗi lượt roleplay có `intent` và danh sách `accepted_responses` đa dạng.
4. Có ghi chú bẫy người Việt hay mắc (âm cuối EN, giả bạn Hán-Việt ZH/JA, trường âm/âm ngắt JA).
5. `vocabulary_checkpoint` có tối thiểu 3 dạng câu hỏi (`listen_choose`, `match_pairs`, `fill_blank`) và ngưỡng `pass_score: 80`.
6. Đầy đủ `source`, `license`, `attribution` cho mọi văn bản và file âm thanh.
7. Đã có reviewer ngôn ngữ chuyên môn xác nhận.
