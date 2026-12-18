# Bàn giao thu giọng · {TAP}

Người nhận có thể là người hoặc AI. Làm theo đúng file này là đủ, không cần đọc gì thêm trong repo.

## Việc cần làm
Thu các file {FILES}. Mỗi nhân vật là **một file duy nhất chứa trọn lời của tập**, đọc lần lượt từ trên xuống. Không cắt câu, không thêm nhạc. Bên Cục Lạ sẽ tự cắt và ghép vào phim.

Các giọng khác đã có, **đừng thu lại**. Bíp chỉ có tiếng kêu, không thu.

## Yêu cầu chung
- Model: `{MODEL}`. Giữ đúng tên giọng ghi bên dưới, đổi giọng là lệch nhân vật.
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
{GIONG}
## Tự kiểm trước khi giao
- Nghe câu đầu và câu cuối: có đủ, không bị ngắt giữa chừng.
- Độ dài gần với số giây ghi ở trên (lệch khoảng một phần ba vẫn được).
- Một giọng xuyên suốt, giọng miền Nam.

## Giao lại
**Có quyền vào repo `cuclastudio-svg/cucla-studio`:** đặt các file `<id>.wav` vào thư mục `{MA}/` của nhánh `voice-inbox` (không đẩy vào `main` hay `voice-bank`), rồi chạy:

```
gh workflow run phim-dai.yml --ref main -f film={MA}
```

Hoặc trên web: Actions → "Cục Lạ · Phim dài" → Run workflow → ô tên tập ghi `{MA}`. Workflow tự nhận file, kiểm, cắt, dựng và gửi bản duyệt riêng cho chủ kênh. Nếu vẫn thiếu giọng thì nó thử lấy nốt, không được thì dừng chờ.

**Không có quyền vào repo:** gửi các file WAV cho chủ kênh, chủ kênh thả vào chat với Claude.

Không sửa file nào khác trong repo, không đăng công khai.
