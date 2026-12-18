# Lưu và khôi phục master riêng tư

Bài thử 17 MiB đã qua ở run 49081604170. Luồng master dưới đây chạy thủ công, độc lập với Shorts và bot duyệt. Chỉ dùng khi repo riêng tư, đúng bot và trong kênh chỉ có chủ kênh cùng bot.

## GitHub Actions

Chọn Private longform master trên main. Chỉ nhập ID run thuộc repo này, từ bản dựng tin cậy do chủ kênh kiểm soát.

- Lưu lần đầu bằng source_run của bản render chứa artifact cucla-longform-master với master.mp4 ở thư mục gốc. Để trống checkpoint_run. Longform foundation đã xuất đúng cấu trúc này cho bản thử.
- Tải tiếp bằng cùng source_run và checkpoint_run của lần lưu trước có private-index. Băm lại toàn bộ nguồn trước khi bỏ qua các phần đã có biên nhận. Luôn tạo run mới. Không bấm Re-run cho lần lưu mới vì thiếu ID tiến độ.
- Khôi phục bằng checkpoint_run của lần lưu hoàn chỉnh và để trống source_run. Tải artifact restored-master trong một ngày. Đối chiếu SHA-256 với log lần lưu.
- Mỗi phần tối đa 16 MiB. Kiểm tra từng phần và toàn bộ file trước khi xác nhận. File kết thúc bằng -index.json trên Telegram chứa danh sách ID để ghép lại. Giữ kín file này. Không xóa các phần .bin hoặc đổi bot. Giữ một bản gốc độc lập.

## Khi artifact hết hạn

Tải file -index.json từ kênh, đặt tên index.json. Trong môi trường riêng đã cấu hình ba biến Telegram giống workflow, chạy từ gốc repo

    python -B -m longform.master index.json restored.mp4

Thêm --source master.mp4 để lưu hoặc tiếp tục bằng checkpoint cục bộ. Phải dùng đường dẫn đầu ra mới. Khi chỉ khôi phục, dùng lệnh trên không có --source.

## Giới hạn

GitHub lưu private-index 14 ngày nếu bước xuất artifact chạy được. Nếu runner mất hẳn trước bước đó, tiến độ mới trên đĩa có thể mất. Nếu Telegram đã nhận file nhưng phản hồi bị ngắt, kiểm tra kênh trước khi thử lại vì có thể trùng phần cuối. Khi dữ liệu hỏng, giữ bản gốc và điều tra trước khi tạo phiên lưu mới. Không tự đăng mạng xã hội.

## Kết quả thử video ngày 13/12/2026

[Run 49082629470](https://github.com/cuclastudio-svg/cucla-studio/actions/runs/49082629470) đã qua ba bước. Longform foundation xuất mẫu 8 giây thành cucla-longform-master/master.mp4. Máy thứ hai tải lên kênh riêng và xác minh. Máy thứ ba chỉ nhận private-receipt, lấy lại chỉ mục và dữ liệu từ Telegram, kiểm SHA-256 và giải mã toàn bộ hình tiếng. Xem longform-restore-proof. Đây là mẫu kỹ thuật, chưa phải tập hoàn chỉnh.

Muốn thử lại từ đầu, chạy Longform foundation trên main với private_test bật. Mỗi lần thử sẽ tạo tài liệu mới trong kho. Mặc định tắt. Không dùng nhãn kích hoạt kiểm tra kho trong commit thông thường. Nếu chỉ cần khôi phục, dùng Private longform master cùng checkpoint_run, không nhập source_run.
