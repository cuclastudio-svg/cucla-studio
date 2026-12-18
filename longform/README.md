# CỤC LẠ LONGFORM — hợp đồng riêng, không đổi Shorts

**Trạng thái:** foundation / offline smoke. Không có tập dài thực, không TTS, không triển khai Worker, không đăng công khai. Chỉ workflow longform-foundation được kích hoạt bởi thư mục này. Giữ nguyên produce.yml, distribution, OAuth và bộ preset Shorts.

## Sản phẩm mục tiêu
- 1920×1080, 16:9, 30fps H.264/AAC. 9–14 phút. Bản master chất lượng cao, không ép 23,5 MB. Dùng chung Elio, rig mascot, font, palette, khoa học, Learning Bank L019–L022. Không kéo giãn dọc. Layout ngang native: wide establishing, đối thoại, chuyển điểm nhìn, diagram, detail, hình toàn cảnh, phụ đề vừa đủ; không giữ một panel chữ khổng lồ suốt 10 phút. Thumbnail ngang riêng.
- Một câu chuyện lớn, mỗi chương 45–150s có câu hỏi và payoff, không phải nối Shorts. Hook tình huống 5–15s; mục tiêu rõ trước 30s; thay đổi nhịp và điểm nhìn có chủ đích. Không spoil trước lời đọc. Nhạc có đoạn phát triển, hạ/đẩy theo mạch, không loop đều.
- Dựng theo chương, từng shot cache theo nội dung/timing/engine. Mỗi chương thu Elio và ghi identity riêng, thống nhất style, ghép lời/nhạc/fx có crossfade phù hợp, giữ audio clock; sửa chương không gọi lại toàn bộ TTS. Chốt thời gian theo WAV thực, chốt chapter timestamps theo bản cuối.
- Chạy preflight khoa học, storyboard native, QA hình/âm, kiểm frame ở reveal và điểm tiếp xúc, decode full master. Không dùng smoke kỹ thuật để chứng minh chất lượng thẩm mỹ. Chỉ sản xuất sau duyệt kịch bản.

## Telegram và lưu trữ — giai đoạn triển khai tiếp
Hiện Worker LocalMedia giới hạn mỗi tệp 23,5 MB, tổng 800 MB; packager và bot hardcode portrait; nút một lần hiện yêu cầu FB/YT/TT. YouTube resumable upload đã có, nhưng đang lấy cả master từ storage nhỏ. Telegram Bot API chuẩn sendVideo tối đa 50 MB. Video 9–14 phút không thể giữ chất lượng nếu nén xuống limit đó.
- Đề xuất lưu master riêng tư R2 (hoặc nguồn riêng tư có signed URL, hỗ trợ range); lưu SHA-256, dung lượng, media metadata, không public bucket; giữ file tạm dự phòng trong private GitHub artifact. Cần xác nhận dung lượng/billing và cấp binding trước khi bật R2. Không tự mua dịch vụ.
- Telegram cùng bot: kho Longform riêng, bìa 16:9, danh sách chương, proxy 480p/540p đủ dung lượng hoặc nhiều preview chương + link master xác thực. Nút Duyệt → Đăng YouTube. Bản preview không được làm master upload. R2 range stream từng chunk YouTube resumable; duy trì session/offset trong durable state, khóa SHA và đích, không nhân bản upload khi lỗi; không đưa OAuth token lên runner.
- Chỉ tạo job yt đối với manifest longform; worker validation và state phải enforce, không chỉ ẩn nút. Xác minh actual public, processed, đúng channel, video ID trước khi mở bước Facebook. FB text + ảnh (nếu muốn), first comment là URL chính xác, không tải master lên FB hoặc TikTok. FB text/comment là job riêng, owner approval riêng, chống trùng, đợi public; nếu thiếu scope comment thì gửi bản nháp và link để chủ đăng tay. Không giả định đặt link comment tăng reach.
- Cần triển khai/kiểm thử end-to-end bằng một fixture riêng tư trước khi cho publish. Không cần tài khoản YouTube mới nếu OAuth đã cấp đúng kênh; không đổi token bot. R2/binding, quyền comment FB và khả năng custom thumbnail phải kiểm chứng thực tế.

## Foundation đã làm
profile.json, plan.py, test_plan.py xác thực thời lượng/chapter, target chỉ YT, draft FB tách link; smoke.py dựng một beat 16:9 từ fixture của engine, không gọi TTS. Workflow longform-foundation.yml chạy độc lập. Đọc report và artifact để xác nhận kết quả. Đây chưa phải pipeline 9–14 phút chạy end-to-end.

## Handoff: các gate còn thiếu
1. Native wide art and adaptive typography, scene bank landscape, thumbnail 16:9, build chapter runner (draft -> narration -> render -> chapter QA -> assemble -> master QA).
2. Private master storage and streaming ingest with exact hashes and tested limits, proxy and Telegram longform cards/queue. 
3. Format-aware manifest and durable job routing, YT only; private end-to-end test and explicit review; verified public YT link -> FB draft/comment permission verification. 
4. Longform analytics cohort separate from Shorts: impressions/CTR, retention at 30s, avg view duration, average percentage, dips by chapter, watch time/subscribers. Review at 24h/72h/7d; don't merge metrics with Shorts.

Official refs: https://core.telegram.org/bots/api ; https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol ; https://developers.cloudflare.com/r2/pricing/ ; https://support.google.com/youtube/answer/71673 .

## Lựa chọn lưu trữ không cần R2 (13/12/2026)
Ưu tiên thử kho Telegram riêng tư bằng tài liệu phân đoạn 16 MiB, thấp hơn giới hạn getFile 20 MB và tương thích block 256 KiB của YouTube resumable. Bản duyệt 16:9 là MP4 proxy <48 MB gửi owner chat; master là các phần byte nguyên vẹn, không re-encode. Lưu manifest, SHA mỗi phần/toàn file, Telegram file_id và message_id trong durable metadata; chỉ đánh dấu READY khi tải lại và kiểm SHA đầy đủ. Không gửi hàng chục phần vào chat duyệt: cần private archive channel riêng và quyền bot tối thiểu. Không đổi webhook, không chuyển bot hiện tại sang Local Bot API. Giữ bản master dự phòng độc lập, không coi Telegram là lưu trữ vô hạn hoặc có SLA. Google Drive cá nhân là phương án dự phòng nếu archive Telegram thiếu độ tin cậy; OAuth Drive riêng, không dùng service account cá nhân không có quota. Không cần đăng ký R2.

Đã thêm archive.py và test_archive.py: split/restore offline, kiểm hash, resume offset. Chưa có kết nối archive channel, chưa upload/download các phần qua Telegram, chưa có tích hợp job YouTube dài. send_smoke.py gửi đúng một clip kiểm thử ngang về owner Telegram hiện có, không upload YouTube. Không dùng clip thử làm bằng chứng video dài 9–14 phút đã sẵn sàng.

## Form native V1 (ưu tiên hơn layout ngang cũ)
Xem layout.json và editorial.md. fullframe.py vẽ native hai cảnh ngang từ đầu; smoke.py render toàn bộ 240 frame, kiểm mascot và overlay, xuất MP4 có nhạc/SFX gốc, không Elio. Chỉ push có marker [longform-preview] gửi mẫu riêng tư; không gửi lặp mọi chỉnh sửa. Mẫu chưa chứng minh chất lượng toàn phim, chưa có pipeline chapter production. Giữ Shorts logic mặc định; actor safe bounds mở rộng chỉ opt-in layout longform_full_v1.

## Cấp quyền tối thiểu để kiểm chứng archive
Tạo private channel `Cục Lạ Longform Archive` chỉ có owner và @cuclastudio_review_bot, thêm bot admin có quyền post messages; không cần cấp quyền sửa/xóa tin của người khác. Lấy private message link `https://t.me/c/<n>/<message>` và đặt secret repo `TELEGRAM_LONGFORM_ARCHIVE_CHAT_ID` = `-100<n>` (không chia sẻ token hay link invite). Chạy manual workflow longform-archive-probe trên main. Test chỉ gửi 2 tài liệu synthetic 17 MiB tổng cộng, tải lại và đối chiếu SHA, không đăng YouTube, không sửa webhook, không xóa tin nhắn. Chỉ artifact report không chứa định danh riêng tư. Nếu kết quả không rõ, kiểm kênh trước khi chạy lại. Sau khi PASS mới triển khai manifest master thực và upload resumable. Không cần Drive/R2 ở giai đoạn này.
