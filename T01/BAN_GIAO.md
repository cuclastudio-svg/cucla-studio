# Bàn giao thu giọng · Tần Số 47 · T01

Người nhận có thể là người hoặc AI. Làm theo đúng file này là đủ, không cần đọc gì thêm trong repo.

## Việc cần làm
Thu các file `dau.wav`, `lam.wav`, `mam.wav`, `tin.wav`, `vien.wav`. Mỗi nhân vật là **một file duy nhất chứa trọn lời của tập**, đọc lần lượt từ trên xuống. Không cắt câu, không thêm nhạc. Bên Cục Lạ sẽ tự cắt và ghép vào phim.

Các giọng khác đã có, **đừng thu lại**. Bíp chỉ có tiếng kêu, không thu.

## Yêu cầu chung
- Model: `gemini-3.8-flash-tts`. Giữ đúng tên giọng ghi bên dưới, đổi giọng là lệch nhân vật.
- Đọc đúng từng chữ trong `loi_doc/<id>.txt`, đúng thứ tự, mỗi dòng một câu. Giữa hai dòng nghỉ khoảng 0,7 giây.
- Không đọc tên nhân vật, không đọc chỉ dẫn giọng.
- Lưu WAV, mono, 24 kHz, 16 bit.

## Cách 1: chạy script (khuyên dùng)
1. Cần Python 3 và một khóa Gemini API còn hạn mức. Khóa chỉ đặt trong biến môi trường `GEMINI_API_KEY`, không ghi vào file, không đẩy lên GitHub, không gửi vào chat.
2. Trong thư mục này chạy `python3 lay_giong.py`.
3. Mỗi người đúng một lượt gọi. Thu dở thì chạy lại, script bỏ qua file đã có.

Google báo 429 là dừng. Không xoay qua nhiều khóa hay tài khoản miễn phí để vượt hạn mức, vì điều khoản Google API cấm việc đó. Hạn mức miễn phí mở lại khoảng 15h giờ Việt Nam.

## Cách 2: làm tay trên Google AI Studio
1. Mở phần tạo giọng nói (Generate speech), chế độ một người nói, chọn đúng model.
2. Chọn đúng tên giọng, dán chỉ dẫn giọng vào ô phong cách, dán toàn bộ `loi_doc/<id>.txt` vào ô lời.
3. Tạo một lần, tải về, đổi tên thành `<id>.wav`.

## Từng giọng
### Bác Tín → lưu tên `tin.wav`
- Giọng: **Algenib**. 41 câu, dài chừng 151 giây. Nghe mẫu: `giong_mau/tin_mau.wav`.
- Lời: `loi_doc/tin.txt`
- Chỉ dẫn giọng (dán nguyên văn):

```
Speak natural Southern Vietnamese (Saigon accent). Act the line as real conversation in an animated mystery drama, never as narration or advertising. Keep exactly the same voice, age and accent in every line. Character: a lighthouse keeper in his mid forties. Deep, slightly husky, slow and economical with words, gruff outside and warm inside, dry humor.
```

### Anh Dấu → lưu tên `dau.wav`
- Giọng: **Fenrir**. 7 câu, dài chừng 34 giây. Nghe mẫu: `giong_mau/dau_mau.wav`.
- Lời: `loi_doc/dau.txt`
- Chỉ dẫn giọng (dán nguyên văn):

```
Speak natural Southern Vietnamese (Saigon accent). Act the line as real conversation in an animated mystery drama, never as narration or advertising. Keep exactly the same voice, age and accent in every line. Character: a lively young man of twenty four. Fast, warm, slightly restless, friendly teasing; when hurt he becomes quiet and tense.
```

### Chị Lam → lưu tên `lam.wav`
- Giọng: **Erinome**. 10 câu, dài chừng 48 giây. Nghe mẫu: `giong_mau/lam_mau.wav`.
- Lời: `loi_doc/lam.txt`
- Chỉ dẫn giọng (dán nguyên văn):

```
Speak natural Southern Vietnamese (Saigon accent). Act the line as real conversation in an animated mystery drama, never as narration or advertising. Keep exactly the same voice, age and accent in every line. Character: a woman in her late twenties, a sound technician. Clear, calm, precise, quietly caring; serious but never cold.
```

### Bà Mầm → lưu tên `mam.wav`
- Giọng: **Gacrux**. 7 câu, dài chừng 20 giây. Nghe mẫu: `giong_mau/mam_mau.wav`.
- Lời: `loi_doc/mam.txt`
- Chỉ dẫn giọng (dán nguyên văn):

```
Speak natural Southern Vietnamese (Saigon accent). Act the line as real conversation in an animated mystery drama, never as narration or advertising. Keep exactly the same voice, age and accent in every line. Character: an elderly woman fish seller. Aged, slow, warm, slightly trembling voice of a Southern grandmother, with sadness behind her kindness.
```

### Anh Viễn → lưu tên `vien.wav`
- Giọng: **Charon**. 10 câu, dài chừng 25 giây.
- Lời: `loi_doc/vien.txt`
- Chỉ dẫn giọng (dán nguyên văn):

```
Speak natural Southern Vietnamese (Saigon accent). Act the line as real conversation in an animated mystery drama, never as narration or advertising. Keep exactly the same voice, age and accent in every line. Character: a man of thirty five who has lived through a great loss. Mature, seasoned, low chest voice, calm authority, unhurried, few words, warm but reserved. Sounds older and steadier than the young people around him. Pauses before painful words. He must not sound like a villain and must not sound boyish.
```

## Tự kiểm trước khi giao
- Nghe câu đầu và câu cuối: có đủ, không bị ngắt giữa chừng.
- Độ dài gần với số giây ghi ở trên (lệch khoảng một phần ba vẫn được).
- Một giọng xuyên suốt, giọng miền Nam.

## Giao lại
**Có quyền vào repo `cuclastudio-svg/cucla-studio`:** đặt các file `<id>.wav` vào thư mục `T01/` của nhánh `voice-inbox` (không đẩy vào `main` hay `voice-bank`), rồi chạy:

```
gh workflow run phim-dai.yml --ref main -f film=T01
```

Hoặc trên web: Actions → "Cục Lạ · Phim dài" → Run workflow → ô tên tập ghi `T01`. Workflow tự nhận file, kiểm, cắt, dựng và gửi bản duyệt riêng cho chủ kênh. Nếu vẫn thiếu giọng thì nó thử lấy nốt, không được thì dừng chờ.

**Không có quyền vào repo:** gửi các file WAV cho chủ kênh, chủ kênh thả vào chat với Claude.

Không sửa file nào khác trong repo, không đăng công khai.
