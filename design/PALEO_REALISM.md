# Paleo Realism — chuẩn phục dựng sinh vật cổ đại (L047)
Ngày duyệt: 15/12/2026. Phạm vi: short/long, mọi series có sinh vật cổ đại, tuyệt chủng, hóa thạch hoặc phục dựng. Chuẩn áp dụng tập mới và bản sửa có yêu cầu rõ. Không tự thay master đã sản xuất.

## Hai lớp phong cách
Cục Lạ và Bíp giữ nguyên rig, tỷ lệ, nét thương hiệu. Đối tượng khoa học bán hiện thực: nhận ra taxon qua silhouette, cấu trúc và tỷ lệ; tăng vật liệu, thể tích và trọng lượng, vẫn dùng palette/kit25/props25 và 30 fps. Không bắt chước ảnh bản quyền; dùng tài liệu làm tham chiếu rồi tạo minh họa nguyên bản.

## Checklist bắt buộc
1. **Anatomy:** tài liệu khoa học/mẫu hóa thạch và phục dựng có nguồn; hình dạng đầu, thân, các đốt, chi, khớp, tỷ lệ theo taxon cụ thể; không lấy loài hiện đại phóng đại. Nếu dữ kiện chỉ biết từ mảnh hóa thạch thì không tự khẳng định cấu trúc chưa biết.
2. **Material:** mặt sáng–giữa–tối, lớp vỏ/da/vảy/lông phù hợp bằng chứng, chi tiết không lấn silhouette, ánh sáng nhất quán, bóng tiếp xúc. Màu chưa có bằng chứng ghi là giả định minh họa.
3. **Motion:** điểm đặt chân/chi, trọng tâm, nhịp và pha chuyển động theo giải phẫu; không trượt, không nổi, không chuyển động như sticker. Với nhiều chân, kiểm tiếp xúc và sóng pha theo cơ thể, không gán chính xác dáng đi nếu bằng chứng thiếu. Sinh vật biển có tương tác môi trường phù hợp.
4. **Scale:** kích thước theo phạm vi ước tính, có mốc so sánh rõ (thước, vật thể có kích thước đã biết, mascot với quy đổi được ghi); không nhầm phối cảnh với kích thước thực.
5. **Habitat:** bối cảnh, thực vật, địa hình, ánh sáng đúng thời kỳ và dữ liệu có thể kiểm chứng; tránh ghép sinh vật khác thời đại vì đẹp.
6. **Uncertainty:** ghi rõ phần bằng chứng trực tiếp, phần suy luận và phần chưa biết; phân biệt hóa thạch với phục dựng sống. Không làm quá thật đến mức khiến người xem nhầm là hình ảnh quay thật. Không đổi lời đã duyệt để né lỗi hình.

## Hợp đồng dữ liệu cho story.json
Tập có series_id prehistoric hoặc chứa sinh vật cổ đại/tuyệt chủng phải khai báo paleo_realism (với series khác đặt ancient_life=true). learning_applied chứa L047. Mỗi đối tượng có tên, nguồn tham khảo (URL khoa học/bảo tàng), mô tả anatomy, material, motion, scale, habitat, uncertainty. mode=reconstruction cho sinh vật sống; mode=fossil_only nếu chỉ minh họa hóa thạch; mode=no_subject chỉ khi tập tiền sử không có đối tượng sinh học, phải giải thích rationale, không dùng để né phục dựng. Các trường là kế hoạch kiểm định, không phải dấu PASS thẩm mỹ.

Ví dụ cấu trúc (placeholder, không phải dữ liệu đã xác minh):
```json
{"ancient_life":true,"learning_applied":["L046","L047"],"paleo_realism":{"mode":"reconstruction","subjects":[{"name":"Tên taxon","references":["URL nguồn đã đọc"],"anatomy":"Dữ kiện hình thái","material":"Mô tả vật liệu và ánh sáng","motion":"Cách di chuyển và tiếp xúc","scale":"Nguồn kích thước và vật đối chiếu","habitat":"Thời kỳ và môi trường","uncertainty":"Dữ kiện so với phần giả định"}]}}
```

## Bằng chứng nghiệm thu
Trước TTS: kiểm hình tham chiếu có nguồn, ảnh silhouette/cận/toàn có so sánh kích thước, contact sheet đầu/giữa/cuối và các điểm tiếp xúc. Sau WAV: kiểm tiết lộ đúng cue. Sau render: xem đoạn chuyển động liền mạch, kiểm cả hình lẫn âm, ghi beat/frame, nhận xét và trạng thái vào Learning Bank. Metadata gate chỉ xác nhận đủ trường, không tự chứng minh giải phẫu, tài liệu hay nghệ thuật đúng. Thiếu nguồn trọng yếu hoặc không đủ bằng chứng kiểm thì HOLD phần nghiệm thu.

## Phản hồi khởi nguồn
Arthropleura V5: chủ kênh nhận xét sinh vật chưa thực tế, quá hoạt hình. Tập sau cần thân phân đốt có khối, cấu trúc chân đáng tin, vật liệu vỏ và nhịp bò, quy mô tương quan; đối chiếu nghiên cứu trước khi vẽ. Không suy diễn số chân, màu hoặc chế độ ăn khi nguồn chưa đủ. Chưa nghiệm thu phiên bản hình mới.
