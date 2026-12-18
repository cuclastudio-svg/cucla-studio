# Quy chuẩn Longform V1 — Chủ kênh duyệt sản phẩm, studio chủ động quy trình

## Form cố định
1920×1080, 30 FPS, 9–14 phút. Layout longform_full_v1 (layout.json) bắt buộc. Native full-frame, không panel tối bên trái, không crop/kéo giãn 9:16. Logo cucla.studio cố định x1580 y44 rộng 286 px (mép phải 54 px); chữ đen #000000 và viền sáng 1,8 px cố định trên mọi nền, giữ màu biểu tượng. Subtitle Inter Medium 42 px, tâm x960 y1000, tối đa 2 dòng, viền mảnh 3 px; không hộp nền đen rộng. Annotation Maison Neue Extended Black 40 px, x64 y64, tối đa 600px, chỉ khi có thông tin cần thiết; biến mất khi không dùng. Không cố định nhân vật vào một bên: bố cục theo hành động, giữ logo/sub vùng an toàn. Không đổi nhận diện, mascot, voice Elio.

## Chuỗi làm phim
1. Giám đốc kịch bản khóa hợp đồng câu chuyện theo [STORY_DIRECTOR.md](STORY_DIRECTOR.md) và dàn nhân vật theo [../characters/CHARACTER_BIBLE.md](../characters/CHARACTER_BIBLE.md). Chốt story lead, tối đa bốn nhân vật cố định, vai trò kịch của từng người, mục tiêu, nhu cầu bên trong, điều phải trả giá, câu hỏi kịch, phát hiện giữa phim, lựa chọn cao trào và ý nghĩa hình ảnh cuối. Kiểm `narrative_contract_version: 2` cùng `cast_plan` trước khi viết lời.
2. Biên kịch nghiên cứu nguồn, phân biệt fact/hypothesis/fiction và đưa kiến thức vào hành động. Timeline đếm ngược chỉ là tái dựng khi không có mốc đo thật; mỗi mốc phải ép kế hoạch hoặc mức nguy hiểm thay đổi. Không kéo dài Shorts cơ học.
3. Chia 5–10 chương theo nhân-quả. Mỗi chương có hành động của nhân vật, thay đổi không thể bỏ qua, một ý khoa học chính và một vòng tò mò nối sang chương kế. Lời đọc 9–14 phút theo WAV thật; dự toán theo tốc độ Elio đã đo. Hook tình huống, không đọc title, không spoil.
4. Art director lập sơ đồ địa hình, hướng sáng, phối cảnh, thang kích thước và đường đi. Vẽ native 1920×1080 từng lớp nền xa, trung, tiền cảnh; tận dụng kho asset 2D nhưng bố trí lại, thêm chi tiết có chủ đích, giữ palette. Không lấy ảnh dọc phóng ngang. Mỗi chương có establishing/detail/reaction/diagrams khi phù hợp. Kiểm thật đầu/giữa/cuối và xem chuyển động liên tục.
5. Animation: đầu dẫn, mắt/torso/footplant, trọng lượng, quán tính, không mirror flip. Hành động có tiếp xúc thật. Camera thay đổi vì thông tin/cảm xúc; parallax tách lớp; không chuyển cảnh vô nghĩa hay nhồi zoom. L019–L022 tiếp tục áp dụng.
6. Edit: thu Elio theo chương, cache riêng theo nội dung và style, đo lời và căn frame; không gọi lại cả tập vì lỗi một cảnh. Độ dài shot theo ý nghĩa lời đọc (mốc tham khảo 3–8 giây, có thể dài hơn nếu cần ngắm). Cut theo hành động, giữ hướng di chuyển; match cut/insert/chuyển thời gian khi hợp lý. Chữ giải thích ngắn, không lặp sub. Từ khóa reveal đúng mốc audio, kiểm trước/sau.
7. Music: motif gốc cùng nhận diện; biến tấu nhịp, hòa âm, cường độ theo chương (tò mò, khám phá, căng thẳng, hồi tưởng, kết). Không loop ngắn liên tục 10 phút. Ưu tiên nhạc/foley tự tổng hợp hoặc có quyền dùng được kiểm chứng; không tải nhạc không rõ bản quyền. Ambience theo môi trường, foley theo tiếp xúc, SFX nhấn đúng mốc, tránh whoosh mỗi cut. Lời rõ hơn nhạc, duck có kiểm tra trên đoạn có giọng; final master mục tiêu -15 LUFS, true peak <= -1 dBTP (kiểm bản AAC thực). Nghe lại cả chương và toàn tập.
8. Render từng shot/chương, ghép không làm mất frame, kiểm audio clock và timeline; thumbnail ngang riêng, chap timestamp theo master. Giữ cache/manifest SHA. Telegram duyệt, chỉ YouTube upload sau chủ duyệt. Facebook là bài viết + ảnh, URL YouTube dưới bình luận sau khi public đã xác minh. Không TikTok video dài.

## Chủ đề dài (tách khỏi lịch Shorts)
- Đếm ngược trước biến cố: 36 giờ trước va chạm Chicxulub (khủng long không phải toàn bộ tuyệt chủng ngay giờ va chạm); 24 giờ cuối của một cá thể voi ma mút được chôn vùi (tái dựng giả định, không khẳng định chính xác giờ chết); một hệ sinh thái trước biến cố.
- Tiến hóa qua thời đại: tre và lịch sử tiến hóa (thang thời gian địa chất, không gán mốc 100 năm cho thay đổi tiến hóa lớn); dòng dõi cá lên cạn; sự xuất hiện của các đặc điểm thích nghi.
- Bí mật hóa thạch: hành trình từ sinh vật sống đến hóa thạch, phân biệt xác bảo tồn trong băng với hóa thạch khoáng hóa.
- Lịch sử giả định: nếu khủng long không tuyệt chủng; nếu Trái Đất cổ có vành đai (giả thuyết).
Chỉ chọn pilot sau khi setup kỹ thuật và mẫu form được duyệt. Các ý tưởng chưa phải kịch bản đã nghiên cứu hoặc timeline được xác nhận.


## Quy ước sau bản duyệt V2
Áp dụng L023–L025. Đổi cảnh qua một động tác, một hình khớp hoặc tín hiệu âm thanh đi trước. Giữ nguyên lớp thương hiệu trên cùng. Không chồng hai bản nhân vật khi hòa cảnh. Tăng chi tiết bằng vật liệu địa phương, lớp xa giảm bão hòa và tương phản. Khóa hạt ngẫu nhiên theo cảnh. Khi đổi góc trong cùng địa điểm, giữ vị trí đạo cụ và hướng sáng. Lời dẫn kể bằng tên Cục Lạ.

## Video dài từ Incursion
Quy tắc này thay thế hướng dẫn công khai và bình luận đầu của bản nháp cũ. Dùng longform/releases/<episode> và longform/review-request.json. Thẻ duyệt riêng tư chỉ tạo sau kiểm tra master và kho. Một lần bấm của chủ kênh cho phép đăng YouTube unlisted kèm bìa, rồi Facebook Page dùng ảnh và link cuối bài khi video sẵn sàng. Link có thể chia sẻ lại. Không tự chuyển public. Không gửi TikTok. Shorts giữ chính sách riêng.

## Bìa phim dài
Dùng longform/cover.py và cover.json của tập. Bối cảnh, ánh sáng và chủ thể kể tình huống. Giữ nét mực, hình khối và các mảng đổ bóng của Cục Lạ trong cả nền lẫn nhân vật. Đặt chữ Maison Neue Extended Black trực tiếp lên hình, tận dụng vùng dành cho chữ và cho phép hai dòng có mức nhấn khác nhau. Dùng màu xanh đêm hoặc xám than với ánh ấm có chủ đích. Giữ đúng rig Cục Lạ và chữ cucla.studio đen tại vị trí trong layout.json. Xem lại ở kích thước điện thoại trước khi gửi duyệt.
