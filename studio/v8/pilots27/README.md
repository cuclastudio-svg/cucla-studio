# Ba tập thử V27

Bản dọc 1080 × 1920, 30 fps, có nhạc và hiệu ứng stereo. Không tổng hợp giọng. Giữ HOLD. Mã SHA-256 của MP4 đã kiểm định nằm trong [audit.json](audit.json).

| Tập | Chủ đề | Mô hình |
|---|---|---|
| [Sân băng](san_bang.json) | Nhảy lên có xóa đà ngang? | Chỉ xét giai đoạn bay khi bỏ qua lực cản không khí |
| [Dòng nước](dong_nuoc.json) | Tốc độ còn một nửa thì lực cản còn bao nhiêu? | Lực cản bậc hai, giữ nguyên hệ số và diện tích cản |
| [Con lắc](../stories25/pendulum.json) | Dây dài gấp bốn, một nhịp lâu gấp mấy? | Hai độ dài, cùng góc nhỏ và gia tốc trọng trường |

Hai tập đầu dùng chuyển động minh họa. Tập con lắc dùng mô phỏng định lượng V25. Từng kịch bản ghi nguồn, giả định, giới hạn và lời đọc dự kiến. Để tái tạo đúng lịch sử chống lặp, chạy từ studio/v8 theo hai đợt như sau.

```bash
python -B tools/studio14.py --workers 6 --out /tmp/pair27 pilots27/san_bang.json pilots27/dong_nuoc.json
python -B tools/studio14.py --workers 6 --out /tmp/films27 stories25/pendulum.json
```
