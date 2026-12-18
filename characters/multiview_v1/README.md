# RETIRED FOR CỤC LẠ — visual V2.2
Dàn nhân vật/Bíp được bảo toàn; bản thiết kế Cục Lạ V1 đã rút khỏi main. Xem [registry mới](../../visual_v22/README.md). Các mô tả dưới đây chỉ là lịch sử, không nhập lại/không dùng cho tập mới.

# Thư viện góc nhìn nhân vật V1 — 16/12/2026
Khung đăng ký dùng chung cho Shorts và Tần Số 47, bổ sung độc lập, không thay renderer, rig hay hình đã khóa.
## Trạng thái
Cục Lạ: concept sheet được chủ kênh duyệt về hướng tạo hình trong chat; chưa nhập PNG riêng lẻ. Bíp: concept sheet cần QC đối chiếu nguồn. Sáu người: đã đối chiếu ảnh cast_v3; chưa vẽ hoàn chỉnh các góc mới. Tất cả góc mới HOLD cho tới khi có file thực, anchor, kiểm tra hình và duyệt.
## Nhận diện
Cục Lạ: đầu than chì đa giác, một mắt hổ phách đồng tử tròn, kính vàng tròng xanh, thân ngắn bạc, quần phồng vàng gấu xắn, giày bạc, đuôi ruy băng đỏ; hai tay giữ cạp ở trạng thái nghỉ. Không thêm miệng, sừng, áo, mắt thứ hai hoặc kéo dài chân. 
Bíp: xanh dương, mõm kem, hai mắt vàng lồi, mũ vàng cam đội ngược, dây chuyền vàng, bốn chân, đuôi tia sét vàng, đốm vàng. Không đổi mũ đỏ, không biến thành chó thường hoặc cá thật; không nói, không gán giới.
Người: giữ đúng ảnh cast_v3 và bảng chiều cao hiện tại. Tần Số 47 dùng tuổi đã thống nhất riêng: Tín 44 (1994: 14), Viễn 35, Nhịp nữ 18, sinh viên y; không dùng tuổi cũ ở bible phim. Tuổi khác chưa tự sửa.
## Quy trình
12 hướng/nhóm góc mỗi người, vẽ riêng theo phối cảnh; ưu tiên 8 hướng ngang trước, sau đó góc cao/thấp, top và qua vai. Tư thế nằm/ngồi phải dựng riêng có trọng lực, không xoay sprite đứng. Mỗi file có alpha, anchor, SHA và QC. Chỉ kích hoạt sau khi kiểm tra đúng nhận diện, trái/phải, tỷ lệ, che khuất, tương tác, chân chạm sàn. Không dùng sheet có chữ làm sprite.
## Dựng
Shorts: dùng mẫu cue trong shorts_templates.json; giữ nguyên hệ thống hiện hành, Bíp xuất hiện theo ngữ cảnh. Phim dài: bố cục điện ảnh theo lớp, không xếp hàng; narrator không sub, thoại nhân vật có ô gần người nói, không che manh mối. Không sửa lời hoặc mạch truyện.
## Gate
Manifest là danh mục thiết kế, không phải bằng chứng các sprite đã tồn tại. Không bỏ HOLD trước khi có bản vẽ và renderer đã kiểm thử. Không chạy TTS/render/publish từ commit này.

## V1.1
Khóa giải phẫu Cục Lạ và Bíp, xem ART_DIRECTION.md. Quy chuẩn mỹ thuật chưa kích hoạt renderer.
