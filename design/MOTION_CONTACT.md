# Giám đốc chuyển động · tiêu chí duyệt từ tập sau

Giữ nguyên tập đã duyệt. Trước khi dựng mỗi cảnh mới, vẽ mặt cắt địa hình gồm đáy sông, mép nước, bờ, chân vách và mặt tiếp xúc của từng nhân vật. Đặt chúng trong cùng hệ tọa độ thế giới trước khi chiếu camera.

- Vách đá. Khi minh họa sự nâng địa tầng, neo chân khối, cho các lớp kề nhau biến dạng liên tục theo thời gian địa chất. Dấu chân bám tọa độ lớp trầm tích xuyên suốt. Tránh xoay cả tấm phẳng quanh một cạnh như mở nắp. Soát đầu, giữa và cuối đoạn fold/project của geo38 nếu tái sử dụng.
- Sông và chân vách. Dòng nước theo địa hình thấp, có bờ nối vào chân đá. Tách lớp trước và sau để nước che phần ngập, vách che đúng đoạn sông phía sau. Kiểm tra cả lúc đổi góc máy.
- Khủng long và Cục Lạ. Khóa bàn chân chịu lực vào nền đến lúc nhấc gót. Trên bùn có lún và dấu chân. Khi lội, đặt chân trên đáy, che phần dưới mặt nước, thêm gợn theo điểm chạm, tăng lực cản. Nước sâu đổi sang bơi hoặc đổi lộ trình lên bờ. Cấm chạy trên mặt nước như đường khô.
- Trang phục. Dùng chung khớp hông, gối, cổ chân cho chân và ống quần. Mỗi gấu bám theo xương cẳng chân tương ứng, vải phủ mép giày. So sánh shoes và avatar.pants khi sửa rig cũ. Kiểm tra chân trước và sau khi đổi bên, không tách gấu, trượt giày hay xuyên thân.

Xem ở tốc độ thật rồi duyệt từng khung quanh chạm đất, nhấc chân, giao mép nước và chuyển cảnh. Nếu sai, giữ HOLD hình và sửa cảnh liên quan. Giữ giọng Elio, âm thanh và phụ đề đã khớp.

Thư viện đủ trường hợp (nước, sông, vách, kiến tạo, rig quần, khủng long, tỉ lệ, chuyển cảnh) và cách khai báo: [MOTION_CASES.md](MOTION_CASES.md). Trước render chạy `python engine/motion_lint.py <storyboard.json>`; lỗi thì HOLD.
