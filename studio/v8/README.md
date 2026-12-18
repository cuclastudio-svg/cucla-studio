# Cục Lạ Studio · V8.1 · Nhân vật toàn thân

Ngày 12/12/2026. Phiên bản này kế thừa V8, giữ nền, họ chữ, sắc độ và hình học khuôn mặt. Thay ô chân dung bằng nhân vật toàn thân cùng dấu kênh mới. Nhánh cha bảo toàn bản thử V8.

## Quy tắc nhân vật

- Giữ nguyên phần đầu than chì, một mắt hổ phách và kính vàng của V8. Tính cách nghiêm túc xen hài thể hiện qua ánh mắt, nhịp giật cạp và cách nhân vật sử dụng đồ vật. Không vẽ khung vuông quanh thân.
- Thân bạc dạng kim loại lỏng, tay bạc, quần vàng rộng có cạp võng và hai gấu xắn, đuôi ruy băng đỏ. Khi nghỉ, hai bàn tay giữ hai mép cạp. Khi làm việc, bàn tay ở bên trái khung hình luôn bám quần. Tay còn lại lật sách, soi kính, cầm bình hoặc chỉ để giải thích. Không để cả hai tay cùng rời cạp.
- avatar.py điều khiển tư thế và các khớp. props.py gắn đạo cụ tại cổ tay. Không tách chuyển động bàn tay khỏi mép vải. Bảng CAST gắn mỗi cảnh với một hành động. Mọi tư thế dùng chung hệ tọa độ 420 × 440 để chuyển cảnh mà không nhảy chân.
- wordmark.py dùng chính mặt Cục Lạ bên trái chuỗi cucla.studio viết thường. Bản chữ trắng dành cho nền tối, bản chữ xanh đen dành cho nền sáng. Giữ nguyên tỉ lệ khi thu phóng. Dấu kênh nằm ở trên phải trong tập Oxy. Clip giới thiệu nhân vật đặt dấu ở trên trái.
- Giữ Maison Neue Extended và Inter từ gói font riêng của chủ kênh. Chữ trên khung vàng dùng mực #070F22. Màu nhấn #FFC700, #4CC9FF. Tập Oxy giữ 11 cảnh, bốn hồi nhạc và các hiệu ứng của V8. Thu nhỏ hình minh họa trên bản dọc để lấy chỗ cho toàn thân.

## Tái tạo từ gốc kho

Cần Python 3.12, libcairo2, FFmpeg có libx264, AAC, libvpx-vp9 và ffprobe. Đặt CUCLA_FONTS để chỉ định nơi cài tệp chữ riêng nếu cần. Bộ font không nằm trong nhánh này.

```bash
python -m pip install -r studio/v8/requirements.txt
python studio/v8/tools/setup_fonts.py /path/to/STAGWARH_Fonts.zip
python studio/v8/mix.py output/v81
python studio/v8/render.py output/v81 --trial
python studio/v8/render.py output/v81 --workers 4
python studio/v8/tools/check.py output/v81
python studio/v8/tools/contact.py output/v81
python studio/v8/tools/assets.py output/v81
python studio/v8/tools/reel.py output/v81
```

Dùng thư mục mới cho mỗi bản dựng. Khi chỉ sửa hình, có thể dùng lại mix.wav và events.json cùng mã băm. Mẫu kiểm tra tiếp xúc ghi độ chồng giữa mặt nạ bàn tay và cạp quần trên từng khung nguồn. Kiểm tra video sau nén nằm trong verify.py. Các clip WebM có kênh alpha cần bộ giải mã hỗ trợ nền trong suốt.

## Trạng thái

Clip giới thiệu 18 giây là tiểu phẩm không thoại. Tập Oxy 70 giây vẫn HOLD vì thiếu Elio và phụ đề dọc theo bản thu thực. Chưa tự đăng, chưa thay avatar trên các nền tảng. Câu chuyện mua nhầm cỡ quần chỉ là tình huống hài trong clip giới thiệu.

## Bản dựng mới

[V10 · Âm nhạc thích ứng và chuyển cảnh](V10.md) dùng B cho video ngắn, A cho video dài. Bản Oxy đang HOLD giọng Elio.

[V11 + V12 · Giọng đọc theo yêu cầu và diễn xuất](V12.md) là bản tiếp theo của tập Oxy. Quy trình dựng chỉ chuẩn bị Elio ngoại tuyến. Chỉ gọi giọng khi được yêu cầu riêng.
