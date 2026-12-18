# Incursion V3 · Còn 48 giờ

[Kịch bản và chỉ dẫn 26 đoạn](Incursion_V3.md) là bản hiện hành. Bản V2 đã duyệt tạo hình và độ chi tiết, giữ nguyên các tệp cũ để đối chiếu. Chủ kênh đã duyệt nguyên văn lời V3 ngày 13/12/2026. Bảy bản Elio đã lưu. Các trường draft của kế hoạch ban đầu không phải giấy phép đăng video. Đã vẽ chín khách mời theo ảnh. Magneto chỉ có trong lời dẫn. Chưa công bố.

Mẫu kỹ thuật preview_v3 dài 28 giây dùng bốn câu đầu bản thu đã lưu để đối chiếu góc máy. Mẫu chuyển từ radio sang hai hành tinh và trở lại, sau đó là ba nhóm nhân vật và ảnh bìa ở khung 796. Chạy python -B -m longform.incursion.sheet để xem tạo hình. Chữ cucla.studio đen cố định sau khi ghép chuyển cảnh. Lớp viền sáng bảo đảm đọc được trên nền tối. Không lấy lời cũ làm bản thu của chương đầu.

## Dựng lại

Chạy từ gốc repo với bộ chữ và thư viện trong workflow incursion-longform-v3. Dùng python -B -m longform.incursion.brief để tạo kế hoạch. Dùng python -B -m longform.incursion.chapters để tách lời, mốc và cảnh. Dùng python -B -m unittest longform.incursion.test_v3 longform.incursion.test_chapters để kiểm tra đồng hồ, logo, lời dẫn và bộ nhớ đệm. Nhạc chạy riêng bằng python -B -m longform.incursion.score. Chốt mốc dựng thực sau khi đo WAV. Đối chiếu L023 đến L026 trong [Learning Bank](../../learning/LESSONS.md).

## Hai thang thời gian

Mỗi đoạn có thời gian dựng riêng. Không lấy tốc độ trôi của đồng hồ làm tỉ lệ tuyến tính với quỹ đạo. Dùng physics.countdown với đối số là số giờ còn lại. Quy ước phút cuối là minh họa hình cầu, chưa có mô hình biến dạng. Chương 7 là bản ghi phát lại từ mốc còn 6 giờ.

| Còn lại | Khoảng cách tâm, km | Tín hiệu khứ hồi lý tưởng, giây |
|---|---:|---:|
| 48h00 | 342081 | 2.197 |
| 36h00 | 304318 | 1.945 |
| 24h00 | 250156 | 1.584 |
| 14h45 | 192199 | 1.197 |
| 12h00 | 170896 | 1.055 |
| 06h00 | 113621 | 0.673 |
| 04h32 | 96063 | 0.556 |
| 01h00 | 40021 | 0.182 |
| 00h10 | 18671 | 0.040 |
| 00h00 | 12742 | 0.000 |

## Bản dựng đầy đủ ngày 13/12

Lời đã duyệt được khóa theo SHA trong record.py. Chỉ phần lời thường được thu. Workflow incursion-reels chạy film theo chỉ số 0 đến 6 từ kho giọng. Đồng bộ phụ đề trên WAV trước khi chèn 12 màn chuyển mốc độc lập. Mốc trong chỉ dẫn kịch bản là mã cảnh, dùng review.json của bản ghép cho thời gian chính xác. Ghép bằng finish48, giữ bản đầy đủ tại kênh riêng và bản xem ngang trong chat chủ kênh. Không gửi lại khi đã có biên nhận. Chưa duyệt đăng công khai.

## Bản chốt

Mở thẳng ở hiên nhà. Dùng open48.py, đầu vào từ master run 49088610562, đầu ra dài 572,9 giây. Giữ nguyên 11 thẻ chuyển mốc còn lại và bản thu. Thẻ chuyển mốc ở các tập sau có giọng đọc thời gian trên nền không nhạc, theo L029.
