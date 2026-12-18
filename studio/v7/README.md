# Cục Lạ Studio · Oxygen V7.1

**HOLD · Dựng thử ngoại tuyến · Không tự đăng.** Tập “Nếu Trái Đất mất oxy trong 5 giây?” có 11 cảnh, thời lượng dựng hình 70 giây. Có nhạc và hiệu ứng. Không đưa lời đọc hoặc phụ đề tạm vào MP4.

## Tái tạo từ thư mục gốc của kho

Cần Python 3.12, Cairo, FFmpeg có libx264, AAC và ffprobe. Tách môi trường này khỏi phiên bản Pillow cũ của V1. Không cần token để dựng thử.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r studio/v7/requirements.txt
python -m compileall -q engine studio/v7
python studio/v7/tests/regression.py
python studio/v7/cut.py output/oxygen --workers 2
```

Dùng thêm `--format short` hoặc `--format long` nếu chỉ cần một tỷ lệ. Không chạy hai tiến trình chính vào cùng thư mục. Mỗi lần dựng có manifest nguồn, thư viện, font, kế hoạch, âm thanh tách lớp và MP4. Mỗi thư mục short, long có ảnh lấy từ video, biên từng lớp theo frame, số đo sau mã hóa và đánh giá của Chief. Đối chiếu SHA-256 trước khi dùng báo cáo. Khi đổi mã, font hay kế hoạch, cache cũ hết hiệu lực. Thay đổi đánh giá hoặc nội dung cần ràng buộc lại cả mã băm kế hoạch lẫn video.

## Phần kế thừa

Mã nguồn gốc trong gói CUCLA_MASTER_HANDOVER_2026-12-12.zip là mốc đối chiếu. V7.1 giữ rig SVG, hình nền, mask chữ V, watermark, bảng màu và 11 cảnh. Render mới dùng cut.py và render_layout_v7.py. Chỉ lấy primitive, biến đổi, tiêu đề và style từ các bản trước. Không gọi compositor demo, không ghép nguyên nền phụ. Các entry cũ dùng để đối chiếu lịch sử. Chỉ thị ưu tiên từ 00_DOC_BAN_GIAO.md.

- story_revision.py chứa thoại mới. research.json ghi nguồn, giả định, giới hạn và phép tính. story.py lưu thứ tự và độ dài cảnh bản gốc. Kế hoạch thực tế được hợp nhất tại render_layout_v7.plan().
- layout_director.slots phân vùng riêng cho bản dọc, ngang và dọc có phụ đề. Thay đổi vị trí ở đoạn chuyển cảnh được kiểm bằng biên hiện hữu từng khung. Chỉ kiểm tra vùng khi lớp có hiện diện.
- acting.py và oxygen_pilot.draw_subject nhận thời gian theo giây. Cùng một sprite chạy 30 lần mỗi giây. Bánh nối liền ở giây 6 và 63. Lửa trên diêm chạm bấc lúc 64,2 giây. Hiệu ứng thổi chỉ xuất hiện trong lần tắt cuối.
- score.py tạo nhạc và 9 hiệu ứng gốc. inspect_cut.py giải mã độc lập và so sánh cặp cảnh. Mốc cắt và độ dài của hai module này dành cho bản 70 giây.
- Bảy vai trò duyệt kế hoạch trong director_team.py. Kết quả PLAN_PASS chưa xác nhận bản phát hành. Chief luôn đặt publish=False. Kết quả và giới hạn đo được ghi riêng theo từng bản.

## Giọng Elio

Workflow oxygen-v71 chỉ nhận workflow_dispatch. Cần có workflow trên nhánh mặc định trước khi dùng nút chạy thủ công. Không tự chạy lại khi gặp 429. Chỉ chọn voice sau khi đã xác minh quyền dùng miễn phí, hạn mức của dự án và secret GEMINI_API_KEY. Bước này được cách ly khỏi dựng hình, chỉ gọi tạo giọng tối đa một lần sau khi kiểm tra danh mục. Không đổi model hay giọng để thử vượt hạn mức. Tệp đã kiểm tra được băm theo cấu hình và transcript. Trạng thái thực của API cần được kiểm tra bằng lần chạy hợp lệ.

Để kiểm tra cache đã có và căn giọng trên máy có sẵn faster-whisper cùng model small, chạy từ gốc kho.

```bash
python studio/v7/speech.py --stage check
python studio/v7/speech.py --stage align --asr /path/to/faster-whisper-small
```

Kiểm tra thủ công transcript, nhịp, giọng và các mốc lời. Dùng mốc từ ASR để căn lại từng biến cố, hình, phụ đề dọc, nhạc và SFX. Đo lại âm lượng sau khi hạ nhạc dưới thoại. Chưa nối bước này vào bản dựng 70 giây và chưa nghiệm thu giọng thực tế. Không chèn thẳng WAV mới vào hai bản dựng ngoại tuyến. Mọi thay đổi cần dựng và rà soát lại hai MP4. Bản ngang luôn tắt phụ đề.
