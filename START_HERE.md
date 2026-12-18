# Cục Lạ Studio · BẮT ĐẦU TẠI ĐÂY

Một luồng duy nhất cho mọi tập. Không viết script, workflow hay renderer riêng cho từng tập.

```
1. Đọc quy tắc  →  2. Gợi ý nội dung  →  3. Chủ kênh duyệt nội dung
→  4. Kịch bản + cách dựng (chủ kênh duyệt)  →  5. Đẩy episodes/<slug>/story.json lên main
→  GitHub tự làm: kiểm tra → giọng Elio (API) → căn lời → phụ đề → dựng → QC → bìa → gửi Telegram
```

Chủ kênh chỉ duyệt **2 lần trong chat** (nội dung, kịch bản) và **1 lần trên Telegram** (clip). Không có bước duyệt giọng riêng.

## 1. Đọc quy tắc (bắt buộc, theo thứ tự)

| File | Để làm gì |
|---|---|
| [CUCLA_KNOWLEDGE.md](CUCLA_KNOWLEDGE.md) | Định vị kênh, nhân vật, thương hiệu, nguyên tắc khoa học |
| [design/MOTION_CONTACT.md](design/MOTION_CONTACT.md), [design/MOTION_CASES.md](design/MOTION_CASES.md) | Chuyển động hợp lý: nước, bùn, sông, vách, quần, động vật, đạo cụ |
| [studio/v8/V41.md](studio/v8/V41.md) | Bộ tư thế (`pose41`), bối cảnh đúng logic (`logic41`) |
| [episodes/README.md](episodes/README.md) | Cấu trúc story.json, module bối cảnh, mẫu tập `thoi_loi` |
| [VOICE_POLICY.md](VOICE_POLICY.md) | Giọng Elio: hạn mức, cache, không bật thanh toán |

Đọc thêm [studio/v8/README.md](studio/v8/README.md) cho rig/font hiện hành và [distribution/README.md](distribution/README.md) cho bot. Ghi chú lịch sử V38/V41 không thay pipeline này.

## 2. Gợi ý nội dung

Đưa 3 ý tưởng, mỗi ý gồm: câu hỏi What If (hook có xung đột), cú lật có thật, 2–3 nguồn kiểm chứng được, liên hệ Việt Nam nếu có, bối cảnh dùng lại được hay phải vẽ mới. Ưu tiên câu trả lời bất ngờ, cơ chế khoa học rõ, hài từ tình huống của mascot. Nếu chủ kênh đã đưa chủ đề thì đi thẳng vào nghiên cứu/kịch bản, không ép chọn thêm 3 ý.

## 3–4. Kịch bản + cách dựng (gửi chủ kênh duyệt một lần)

- Lời đọc đầy đủ (4 hồi: hook ≤ 5 giây, problem, explore ≥ 50% thời lượng, conclusion có câu trả lời, epilogue gag), nguồn có mốc, ghi chú giới hạn khoa học.
- Bảng cảnh: bối cảnh, tư thế Cục Lạ, chuyển động chính gắn từ khóa, mặt tiếp xúc (đứng trên gì).
- Bìa (dòng chữ trên + chữ trong khung vàng), caption FB / tiêu đề + mô tả YT / TikTok.
- Elio đọc khoảng 3,4 chữ/giây: câu mở đầu ≤ 17 chữ (hook ≤ 5 giây), mỗi cảnh ≤ 26 chữ (≤ 8 giây). Câu dài hơn được tách thành 2 cảnh liền nhau **không đổi chữ**. Sau khi duyệt không đổi lời; đổi lời phải duyệt lại.

## 5. Đưa lên GitHub

1. Tạo `episodes/<slug>/story.json` (+ `Kich_ban.md`). Nếu cần bối cảnh mới: viết `studio/v8/<set>.py` theo mẫu `thoi41.py` và một test.
2. Chạy `python engine/motion_lint.py episodes/<slug>/story.json` và kiểm tại chỗ: `python studio/v8/tools/produce.py episodes/<slug>/story.json gate` (thêm `picture` để xem trước hình nếu có voice).
3. Đẩy lên `main`. Workflow **Cục Lạ · Sản xuất tập** (`produce.yml`) tự chạy và gửi thẻ duyệt lên bot Telegram. Kết quả, log căn lời và bìa nằm trong artifact của run.

## 6. Duyệt và đăng trên Telegram

Mở @cuclastudio_review_bot → /khovideo → Chưa đăng → Xem clip. Chủ kênh bấm **Đăng** một lần sau khi xem/nghe và kiểm tra quyền nội dung. Mặc định cả ba: Facebook công khai, YouTube công khai/không dành riêng cho trẻ em/khai báo AI, TikTok chỉ upload Inbox (không Direct Post). TikTok nhận Inbox thì vào kho Đã đăng nhưng ghi riêng chưa công khai. Nội dung đặc biệt hoặc thiếu quyền thì HOLD. Không tự bấm Đăng thay chủ kênh.

## 7. Xử lý lỗi và tiếp quản

Phân biệt GATE OK, HIT Elio, BUILD picture, PACKED, REGISTERED, thẻ Telegram nhận thực sự và kết quả từng nền tảng. REGISTERED với review_state pending chưa phải Telegram đã nhận. Chỉ sửa bước lỗi; không thu lại giọng, không tạo bản khác để sửa lỗi upload, không gửi lại FB/YT khi TikTok lỗi. Tăng version nếu hình/tiếng thay đổi sau khi đã gửi duyệt. Không ghi PASS nghệ thuật khi chưa xem.

Chạy lại hoặc dừng ở một bước: Actions → Cục Lạ · Sản xuất tập → Run workflow → slug, stop. Cache từng bước có hiệu lực khi thư mục work/cache còn tồn tại; workflow hiện không khai báo actions/cache nên runner mới có thể phải dựng hình lại. Kho voice-bank lưu bền vững; giọng đã có thì không gọi API. Concurrency tuần tự hóa lượt chạy, tránh đẩy nhiều tập dồn dập khi còn pending.

## Không làm

- Không tạo workflow/script/renderer riêng cho một tập (V38 `stages39`, V41 `stages41`, `production/incursion_preview.py` là bản cũ, giữ để tra cứu).
- Không tự đăng công khai khi chưa bấm Đăng; không đổi chế độ live đã cấu hình hoặc khóa bot STAGWARH.
- Không gọi lại TTS để "thử"; không đổi model/giọng; 429 thì dừng.
- Không ghi PASS cho kiểm tra chưa chạy. Báo commit, run, receipt và phần chưa xác minh.

## 8. Kho cảnh và chất lượng

Tái sử dụng set, đạo cụ và pose hiện có trong studio/v8 trước khi vẽ mới. Incursion thêm nhà ven biển, phòng khách, điện thoại, tin khẩn, đội siêu anh hùng nguyên bản, Trái Đất và mô phỏng va chạm trong incursion_sets.py. Khi cần cảnh mới, thêm module dùng lại được theo giao diện set và test; không tạo renderer riêng. Dùng rig V8.1/V41, Maison Neue Extended và Inter; mascot xuất hiện đúng một bản chính trong mỗi cảnh, chuyển động sống động, bố cục và hướng nhìn liên tục. Không cố ý giả stop-motion 12 fps; không chồng chữ, không đổi font. Với âm thanh, dùng nhạc và SFX theo nhịp kể, giữ giọng rõ. Nguồn khoa học phải được kiểm chứng thật, không chỉ có URL hoặc review_hash.

## 9. Câu lệnh cho chat mới

“Tiếp quản Cục Lạ Studio tại https://github.com/cuclastudio-svg/cucla-studio. Đọc START_HERE.md và các file liên kết trên main, dùng pipeline hiện hành. Đề xuất chủ đề và kịch bản để duyệt; sau duyệt chủ động dựng set, kiểm tra, commit story.json, theo dõi và xử lý lỗi đến khi có thẻ Telegram. Không tạo workflow riêng, không thu lại giọng đã có, không tự đăng công khai.”
