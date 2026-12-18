# Vòng học tập Cục Lạ Studio
Từ 13/12/2026, mỗi lần sản xuất phải kết thúc bằng ghi nhận, không kết thúc ở render. Đây là tri thức tích lũy qua phiên, không phải huấn luyện lại trọng số AI.

## Nguồn và thứ tự
- main: learning/LESSONS.md là các bài học có bằng chứng, quy tắc đã chốt, và giả thuyết cần kiểm chứng. Đọc trước khi đề xuất kịch bản.
- Nhánh learning-bank: records/<slug>/<version>-<run>-<attempt>.json là nhật ký tự động, bất biến theo lượt. Đọc 3–5 bản liên quan gần nhất trước khi lên phân cảnh. Không coi QC kỹ thuật hay REGISTERED là duyệt nghệ thuật.
- Tập đã có: đọc story.json tại commit ghi trong record, xem MP4/thumbnail nếu artifact còn hạn. Nếu hết hạn, dùng kho Telegram; không render lại chỉ để học. Không suy diễn chất lượng nếu không xem được.
- Góp ý chủ kênh trong chat: cập nhật LESSONS.md ngay, ghi rõ tập/phiên bản, vấn đề, bằng chứng, cách sửa, tiêu chí kiểm và phạm vi áp dụng. Không cần chủ kênh điền form. Phản hồi chưa rõ thì lưu là quan sát, không biến thành quy tắc.
- Trạng thái đăng từ Telegram là tín hiệu phân phối, không phải điểm chất lượng. Đã có API thống kê ba nền tảng; YouTube retention chỉ sử dụng khi API trả dữ liệu thật. Không bịa các chỉ số chưa có.

## Trước tập mới
Chọn ít nhất 2 bài học liên quan, áp dụng vào storyboard và checklist QC. Kiểm cả bài học bất lợi, không chỉ sao chép cảnh đẹp. Dùng set cũ nếu phù hợp và thêm set/pose tái sử dụng nếu thiếu. Kiểm chứng khoa học độc lập mỗi tập.
## Sau mỗi lượt
Workflow produce tự ghi hồ sơ kể cả thất bại: commit, run, version, set, số cảnh/tư thế, độ dài, kiểm định, giọng, SHA master, biên nhận nếu có; không chứa token, media URL bí mật hay transcript riêng ngoài repo. Lỗi không phải bài học đã xác nhận. Sau khi xem thật, ghi đánh giá nghệ thuật có mốc cảnh và cập nhật LESSONS.md. Khi có nhận xét sau đăng, lưu nhận xét đúng phiên bản; chỉ thay quy tắc khi có đủ bằng chứng. Mỗi tập sau phải truy được bài học nào đã dùng, qua trường learning_applied trong story (không đổi lời đọc đã duyệt). 

## Retention theo beat
Production ghi retention_timeline từ plan.json + visual.json + QC cùng SHA master và số frame thật. Không gán timeline ước lượng cho tập cũ. Daily audience tạo hồ sơ retention theo đúng episode/version/SHA, chỉ sử dụng đủ 100 bin YouTube; bỏ bin cắt ranh giới, beat quá ngắn không nội suy. Cảnh tăng/giảm từ 0.10 là cờ xem lại, không phải kết luận nguyên nhân; ratio >1 có thể do xem lại. Planner topics cung cấp retention_review cho người lên kịch bản; không thay trọng số, không tự sửa bài học hoặc video đã đăng. Chưa đủ dữ liệu hoặc timeline phải báo trạng thái rõ.

## Chu trình học mặc định — L046 (15/12/2026)
Không chờ chủ kênh nhắc "học". Mỗi phiên tiếp quản phải đọc `learning/LESSONS.md`, 3–5 record liên quan và `learning_review_queue` trong `library/planner.py topics`. Mỗi lần produce ghi cờ follow-up vào record bất biến, kể cả khi thất bại; queue đọc cả record cũ, gồm lỗi kỹ thuật, QC, nhịp, cờ sáng tạo và yêu cầu xem sản phẩm. Khi có retention thật, đọc cờ theo beat từ retention_review; không quy kết nguyên nhân từ lượt xem.
- AI phân tích khi tiếp quản: đối chiếu run, commit, phiên bản, log và media; không nhầm cache cũ với kết quả lượt mới. Phản hồi rõ đã được chủ kênh duyệt thì lưu ngay vào LESSONS.md và tiêu chuẩn liên quan, không yêu cầu nhắc hay duyệt lần hai. Phản hồi chưa rõ chỉ là quan sát.
- Bài học kỹ thuật: thêm regression và kiểm bằng dữ liệu thật khi có; bài học thẩm mỹ: so hình/đoạn chuyển động, ghi tiêu chí kiểm, không tự chấm PASS. Đánh dấu pending nếu chưa kiểm chứng.
- Trước tập mới: chọn tối thiểu 2 lesson liên quan, cộng tất cả quy tắc chuyên môn bắt buộc; ghi ID trong learning_applied và nêu bằng chứng áp dụng ở storyboard/QC. Với sinh vật cổ đại bắt buộc L047 và hồ sơ paleo_realism theo design/PALEO_REALISM.md.
- Sau sửa: lưu bài học và bằng chứng run/test; chỉ đóng vấn đề khi đủ bằng chứng, không ghi đè record lịch sử. Queue là cờ xem lại, không phải hệ thống tự suy luận hoặc tự huấn luyện; workflow không tự ý thay lời, sửa master, đổi tiêu chuẩn hay đăng video.

## L049–L051: cải tiến mặc định
Đọc và áp dụng ba bài học mới về cắt cảnh, thumbnail và auto-production. Đã duyệt nội dung thì dùng nhánh draft/approved-<slug>; Preflight thành công tự promote và dispatch production, không chờ người dùng xác nhận. Sau render ghi bằng chứng cắt cảnh/thumbnail, không tự chấm nghệ thuật.

## L052 — Học từ lỗi kiểm thử khi nâng version
Mỗi lần sửa phiên bản, rà assertion phụ thuộc story đang thay đổi. Dùng fixture bất biến cho số liệu lịch sử; kiểm thử story hiện hành dựa trên hợp đồng và khả năng chạy phiên bản kế tiếp. Ghi run lỗi và run xác minh riêng; lỗi test không đồng nghĩa lỗi video.
