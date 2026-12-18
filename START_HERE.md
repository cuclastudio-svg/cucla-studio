# ⚠ VISUAL V2.2 — cập nhật 16/12/2026
**Nguồn mỹ thuật duy nhất:** [visual_v22/README.md](visual_v22/README.md) + `visual_v22/manifest.json`. Clip ngắn dựng bằng `visual_v22/engine.py` qua `"visual_setup": "cucla_v22"`, `"set": "v22_sets"`; quy trình sản xuất (Preflight → giọng → căn lời → dựng → QC → Telegram) giữ nguyên. Cấm dùng rig/cảnh cũ làm fallback; chỉ dẫn hình/atlas/V41/kit25 bên dưới chỉ là lịch sử. Sản xuất chỉ chạy khi `shorts_production_enabled: true` (chủ kênh duyệt); Preflight không cần cổng này. Phim dài 16:9 vẫn HOLD. Mốc phục hồi: file sao lưu lịch sử cũ do chủ kênh giữ (`cucla-studio-lich-su-day-du.bundle`, 18/12/2026; kho đã làm mới lịch sử và chuyển công khai). Không đổi tập đã duyệt.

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

Đọc bắt buộc [learning/README.md](learning/README.md), [learning/LESSONS.md](learning/LESSONS.md) và hồ sơ liên quan trên nhánh [learning-bank](https://github.com/cuclastudio-svg/cucla-studio/tree/learning-bank/records) trước khi đề xuất hoặc dựng tập mới. Chọn bài học phù hợp và ghi `learning_applied` vào story.json, không sửa lời đã duyệt.

Đọc [library/README.md](library/README.md), chạy planner topics/pose-coverage, tìm scene theo từ khóa trước khi vẽ mới. 15 series đan xen, ưu tiên series ít được ghi nhận nhưng không bỏ tiêu chí nội dung. Thumbnail bắt buộc bright_v1 cho tập mới: bản mẫu gốc distribution/episodes/vach_da.jpg.

## 2. Gợi ý nội dung

Mỗi ý ghi thêm **Chi phí cảnh**: `dùng lại` (cảnh có sẵn trong scenes.json, rẻ nhất) · `ghép kit25` (lắp từ khối có sẵn, ít token) · `vẽ mới` (tốn token, chỉ khi chủ đề đáng). Đưa 3 ý tưởng thuộc series khác nhau, ưu tiên series chưa đủ độ phủ theo Learning Bank, tránh hai series gần nhất nếu có lựa chọn tốt. Mỗi ý gồm: câu hỏi What If (tiêu đề biên tập, không phải câu mở lời đọc), tình huống hook có xung đột, cú lật có thật, 2–3 nguồn kiểm chứng được, liên hệ Việt Nam nếu có, bối cảnh dùng lại được hay phải vẽ mới. Ưu tiên câu trả lời bất ngờ, cơ chế khoa học rõ, hài từ tình huống của mascot. Nếu chủ kênh đã đưa chủ đề thì đi thẳng vào nghiên cứu/kịch bản, không ép chọn thêm 3 ý.

## 3–4. Kịch bản + cách dựng (gửi chủ kênh duyệt một lần)

**Quy tắc hook tình huống — bắt buộc:** Mọi kịch bản mới: mở lời bằng một tình huống cụ thể đang xảy ra (hành động, biến cố, phát hiện hoặc hậu quả bất ngờ), không mở bằng câu hỏi What If, đọc tiêu đề hay lời giới thiệu chủ đề. Tiêu đề/câu hỏi What If chỉ dùng để đặt tên, thumbnail và định hướng biên tập. Tình huống có thể trông chưa liên quan ở vài giây đầu nhưng phải có cầu nối nhân quả rõ ràng khi hé lộ chủ đề; tạo bất ngờ từ câu chuyện chứ không gài chi tiết vô cớ. Hook ≤5 giây, ưu tiên câu ngắn, tự nhiên, có thể diễn bằng hình. Kiểm từng hành động: nhân vật đang ở đâu, vì sao hành động, hậu quả nào dẫn đến cảnh kế; thống nhất đối tượng và thuật ngữ (ngón chân, bàn chân, cổ chân không dùng thay nhau tùy tiện). Không đánh đổi logic vật lý/sinh lý lấy cú twist. Đọc thành tiếng và so storyboard trước khi gửi duyệt; không sửa các tập cũ đã duyệt.

- Lời đọc đầy đủ (4 hồi: hook ≤ 5 giây, problem, explore ≥ 50% thời lượng, conclusion có câu trả lời, epilogue gag), nguồn có mốc, ghi chú giới hạn khoa học.

### Khung clip ngắn ~90 giây — "cuốn tới hết" (chủ kênh 14/12/2026, bắt buộc tập mới)
Tổng 80–95 giây (mục tiêu 90; trần 95 để file ≤ 23,5 MB). Mỗi beat khai `"hit"` trong story.json, `script_lint` kiểm ở gate:
| Đoạn | Thời điểm | hit | Việc phải làm |
|---|---|---|---|
| Mở giữ chân | 0–5 s | `surprise` | Tình huống bất ngờ đang xảy ra với Cục Lạ, diễn bằng hình, không hỏi, không đọc tiêu đề |
| Gài câu hỏi | 5–15 s | `question` | Hậu quả kéo ra câu hỏi người xem muốn biết |
| WOW | trước 25 s | `wow` | Sự thật/hình ảnh gây "ồ" thật, không phải câu nói suông |
| Giải thích | 25–75 s | `explain` xen `reveal`/`twist` | Cơ chế khoa học bằng hành động + hình; không quá 12 s `explain` liền không có điểm cuốn |
| Đáp án | ~70–80 s | `reveal` | Câu trả lời rõ, gọi tên hiện tượng (protected_reveal) |
| Kết hài | 8–12 s cuối | `gag` | Cú hài từ chính tình huống của Cục Lạ, bất ngờ, ngắn; không tóm tắt bài học |
Mẹo "dopamine": mỗi 8–12 giây phải có một thay đổi người xem cảm nhận được (lật thông tin, hình đổi cảnh, gag nhỏ, con số bất ngờ), hé lộ từng chút, mỗi câu trả lời mở ra một câu hỏi nhỏ mới. Tập cũ đã duyệt chỉ nhận cảnh báo.
- Bảng cảnh: bối cảnh, tư thế Cục Lạ, chuyển động chính gắn từ khóa, mặt tiếp xúc (đứng trên gì).
- Bìa (dòng chữ trên + chữ trong khung vàng), caption FB / tiêu đề + mô tả YT / TikTok.
- Giọng (14/12/2026): khai báo `"voice_tone"` trong story.json: `short_comedy` (clip ngắn, nhấn nhá hài) hoặc `long_serious` (video dài; thiếu khai báo thì video dài mặc định nghiêm túc). Thái độ riêng của kịch bản ghi `"voice_style_note"` (≤ 240 ký tự). Preset ở config/voice_tones.json. Tập cũ không khai báo giữ giọng đã thu.
- Lời đọc chỉ là lời Elio: không có chỉ dẫn diễn xuất ("Cục Lạ nhìn máy quay:", "(cười)", "[SFX]", "Cảnh 3", "Elio:"). Hành động ghi ở bảng cảnh. `script_lint` chặn ở gate với tập có voice_tone.
- Nhịp clip ngắn mới: ≈ 3,0 chữ/giây: câu mở ≤ 15 chữ (hook ≤ 5 giây), mỗi cảnh ≤ 22 chữ, để còn chỗ ngắt và nhấn. (Quy định cũ 3,4 chữ/giây, ≤ 26 chữ chỉ áp tập đã duyệt trước 14/12.)
- Elio đọc khoảng 3,4 chữ/giây (tập cũ): câu mở đầu ≤ 17 chữ (hook ≤ 5 giây), mỗi cảnh ≤ 26 chữ (≤ 8 giây). Câu dài hơn được tách thành 2 cảnh liền nhau **không đổi chữ**. Sau khi duyệt không đổi lời; đổi lời phải duyệt lại.

### Video dài — giám đốc kịch bản bắt buộc

Đọc [longform/STORY_DIRECTOR.md](longform/STORY_DIRECTOR.md) trước khi lập chương. Mọi kế hoạch video dài mới dùng `narrative_contract_version: 2` và phải qua `longform.story_director.validate_story` trước khi viết lời. Incursion hiện tại là bản đã chốt trước hợp đồng V2, chỉ giữ làm tham chiếu kỹ thuật; không lấy cấu trúc chương giải thích của tập này làm mẫu nội dung.

Đọc thêm [characters/CHARACTER_BIBLE.md](characters/CHARACTER_BIBLE.md) và khai báo `cast_plan`. Cục Lạ luôn là nhân vật neo nhưng không bắt cả đội xuất hiện. Một tập dùng tối đa bốn nhân vật cố định tính cả Cục Lạ và Bíp; mỗi người phải có `story_job` và `why_this_character`. Với `investigation_reconstruction` hoặc `narrated_life`, nhân vật khách của riêng tập có thể làm story lead, còn Cục Lạ dẫn khung truyện. Bíp chỉ phản ứng và gieo dấu hiệu bằng rung động vật lý, không dự báo hoặc giải quyết cao trào. `longform.cast_selector.validate_cast` được gọi chung trong cổng giám đốc kịch bản.

Để giảm token, không chép lại tạo hình hoặc mô tả tương tác dài. Dùng ID đã khóa trong `characters/roster.json` và mỗi bạn diễn chỉ một cue ngắn trong `characters/interaction_contract.json`, ví dụ `{"with":"bip","cue":"follow_vibration","stance":"natural_quadruped"}`. Storyboard mới mở rộng cue thành chuyển động.

- Chọn một động cơ kể chuyện gồm countdown, bounded journey, transformation hoặc investigation. Các chuỗi “48 giờ”, “100 ngày” được duy trì khi chiếc đồng hồ thật sự ép nhân vật thay đổi kế hoạch.
- Chốt câu hỏi kịch, mong muốn bên ngoài, nhu cầu bên trong, điều phải trả giá, phát hiện giữa phim, lựa chọn cao trào và hình ảnh kết trước khi viết lời.
- Mỗi chương đi từ hậu quả của chương trước. Nhân vật phải hành động, tình thế phải đổi và kiến thức phải được dùng cho một quyết định.
- Mỗi chương chỉ có một ý khoa học chính, đi qua vật thể minh họa, hậu quả nhìn thấy và tác dụng trong cốt truyện. Không quá ba câu giải thích liên tiếp thiếu hành động hoặc phản ứng.
- Mỗi cú “wow” có setup và payoff. Tiết lộ phải hợp logic khi nhìn lại, đồng thời thay đổi diễn biến hoặc ý nghĩa cảm xúc.
- Giữ HOLD nếu có thể tráo thứ tự hai chương, có chương chỉ giảng kiến thức, cao trào dùng giải pháp chưa gieo hoặc kết phim chỉ tóm tắt bài học.

`story_director_review.status` chỉ được đặt `ready_for_script` sau khi kiểm chuỗi nhân quả, thang tiết lộ, đường cảm xúc và payoff. Đây là kiểm nội bộ, không thêm vòng duyệt của chủ kênh.

### Dàn nhân vật V3 và Mise-goma (13/12/2026)

- **Nhân vật phụ đã có rig cử động** (Bíp, Cụ Mầm, Anh Dấu, Bé Nhịp, Anh Viễn, Chị Lam, Bác Tín): `characters/cast_v3/cast_v3.json` (tính cách, đạo cụ, động tác), vẽ bằng `studio/v8/skin_v3.py`. Beat gọi bằng `"cast": [{"id": "bip", "action": "sniff"}]`; `use_prop` = động tác đạo cụ đặc trưng. Gate chặn ID hoặc động tác chưa có rig.
- **Mise-goma (Dominant Impact Panel)** — đọc `design/MISE_GOMA.md`. Thỉnh thoảng dùng cho twist, đòn quyết định, thảm họa, phát hiện lớn, lần đầu nhân vật quan trọng xuất hiện: hai beat `"panel": "build"` ngắn tạo đà → một beat `"panel": "misegoma"` rộng, dài, ít chữ. Khi lập kịch bản, mỗi tập tự hỏi có khoảnh khắc nào đáng dùng không; nếu có thì ghi đủ khai báo (khung tạo đà 1–2, khung cao trào, điểm nhìn, cảm xúc, lý do) trong bảng cảnh gửi duyệt. Gate `studio/v8/misegoma.py` kiểm nhịp, chữ và tần suất.
- **Tuyến giao:** tập ngắn → produce.yml → Telegram ngắn (≤ 23,5 MB). Tập `"format": "longform"` phải qua giám đốc kịch bản ở gate và **bị HOLD** cho tới khi tuyến dài 16:9 → kho Telegram dài được nối vào produce.yml (xem longform/README.md); chỉ khi chủ kênh duyệt xuất dọc rút gọn mới đặt `"delivery": "short_vertical"`.

## 5. Đưa lên GitHub

1. Tạo `episodes/<slug>/story.json` (+ `Kich_ban.md`). Nếu cần bối cảnh mới: viết `studio/v8/<set>.py` theo mẫu `thoi41.py` và một test.
2. **Bắt buộc một lệnh** (xem AGENTS.md "QUY TRÌNH ĐẨY TẬP"; làm trên nhánh `draft/<slug>`, không chạy tại chỗ được thì đẩy draft để workflow Preflight kiểm): `python studio/v8/tools/preflight.py episodes/<slug>/story.json` (khớp thư viện với produce.yml → motion_lint → test bộ dựng/set/bảng màu → gate + preview, không TTS). Chỉ khi in `PREFLIGHT OK` và đã xem `work/<slug>/preview_contact.jpg` mới đẩy, **một lần**. Không đẩy lên main để "thử" (L038).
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

**Một tay vẽ chung (14/12/2026):** đọc `design/STYLE_25.md` trước khi vẽ. Xem `library/atlas/index.jpg` (đồ vật, sinh vật, khối cảnh, sơ đồ) và `library/atlas/scenes.jpg` (cảnh nền) trước khi đề xuất hay dựng — có rồi thì gọi lại. Vật/sinh vật mới → `studio/v8/props25.py`, khối môi trường → `studio/v8/kit25.py`, đăng ký `library/objects.json` (cảnh nền: scenes.json), rồi `python library/atlas.py`. `test_style` (trong preflight) chặn hàm vẽ chưa đăng ký, màu ngoài bảng, nét quá dày.

**Màu và nét (14/12/2026, bắt buộc cho set mới, ngắn lẫn dài):** màu chỉ lấy từ `studio/v8/palette.py` (bảng màu clip dài Incursion: trời xanh đậm → vàng cam hoàng hôn, biển xanh ngọc đậm, gỗ nâu cam, lá xanh rêu, đêm navy). Cảnh ghép từ `studio/v8/kit25.py` (trời, đồi, rừng mưa, thảo nguyên, mặt nước phối cảnh, bờ đất có mặt cắt, sàn gỗ hội tụ, lán bạt, bảng sơ đồ có độ dày, bể kính, bàn, thùng, bảng cảnh báo, đá, cỏ, rễ, lá tiền cảnh, bóng tiếp xúc). Nét 2D nhưng cảm giác 3D: xa nhạt (haze), khối 3 sắc sáng trên-trái, mặt cắt/độ dày, bóng tiếp xúc. Set mới thêm tên vào `palette.ADOPTED`; `test_palette` chặn màu viết tay. Thiếu khối thì thêm vào kit25 (dùng lại được) thay vì vẽ riêng cho một tập. Quay người mặc định ¾ có khối cho cả clip ngắn; chỉ khai `turn_style: "flip"` nếu cố ý lật phẳng. Cảnh cũ trong kho (bank_sets, pain_sets, ring_sets, thoi41, world20…) được renderer tự chuẩn hóa màu về palette.py khi vẽ nền (ink.grading, không đụng mascot/chữ) và mọi nền có lớp gradient chiều sâu chung (kit25.depth_grade: sương ấm chân trời, tiền cảnh tối dần). Khi một tập dùng lại cảnh cũ nhiều lần, nâng cảnh đó lên kit25 một lần để có chi tiết như clip dài.

Tái sử dụng set, đạo cụ và pose hiện có trong studio/v8 trước khi vẽ mới. Scene Bank tìm bằng tiếng Việt/Anh, bí danh, mặt tiếp xúc, loại tài nguyên, góc máy và world. Dùng toàn bộ kho 15 pose theo thời gian: đúng hành động trước, ưu tiên pose ít dùng khi tương đương, không ép dùng hết trong một video. Mỗi beat ghi scene_ids và pose_intent. Incursion thêm nhà ven biển, phòng khách, điện thoại, tin khẩn, đội siêu anh hùng nguyên bản, Trái Đất và mô phỏng va chạm trong incursion_sets.py. Khi cần cảnh mới, thêm module dùng lại được theo giao diện set và test; không tạo renderer riêng. Dùng rig V8.1/V41, Maison Neue Extended và Inter; mascot xuất hiện đúng một bản chính trong mỗi cảnh, chuyển động sống động, bố cục và hướng nhìn liên tục. Không cố ý giả stop-motion 12 fps; không chồng chữ, không đổi font. Với âm thanh, dùng nhạc và SFX theo nhịp kể, giữ giọng rõ. Nguồn khoa học phải được kiểm chứng thật, không chỉ có URL hoặc review_hash.

## 9. Học sau sản xuất (bắt buộc)

Sau mỗi lượt, workflow produce lưu hồ sơ kỹ thuật và contact sheet vào learning-bank, kể cả lượt thất bại (không ảnh nếu chưa có MP4). Khi xem/nghe được video hoặc chủ kênh góp ý, ghi bài học có phiên bản và bằng chứng vào learning/LESSONS.md. Không hỏi duyệt thêm, không tự sửa nội dung đã đăng. Trước tập kế tiếp, đối chiếu ít nhất hai bài học liên quan và kiểm lại trong storyboard/QC. Đây là bộ nhớ bằng chứng, không phải tự huấn luyện model. Không suy diễn retention, điểm hài hoặc sự hài lòng từ QC/biên nhận.

## 10. Câu lệnh cho chat mới

“Tiếp quản Cục Lạ Studio tại https://github.com/cuclastudio-svg/cucla-studio. Đọc START_HERE.md và các file liên kết trên main, library/README.md, LESSONS.md và hồ sơ learning-bank liên quan, dùng pipeline hiện hành. Đề xuất chủ đề và kịch bản để duyệt; sau duyệt chủ động dựng set, kiểm tra, commit story.json, theo dõi và xử lý lỗi đến khi có thẻ Telegram; xem bằng chứng, ghi bài học cho tập sau. Không tạo workflow riêng, không thu lại giọng đã có, không tự đăng công khai.”

## 11. Nguyên tắc phát triển có sử dụng (bắt buộc)

Không tạo module để trưng bày. Trước khi thêm tính năng đọc `library/feature_contract.json`, kiểm tra code hiện có và nâng cấp consumer trong pipeline thay vì tạo hệ thống trùng. Mỗi nâng cấp phải có đầu vào được kiểm, điểm gọi thật từ sản xuất, bằng chứng đầu ra và kiểm thử hồi quy; phân biệt **đã tích hợp**, **đã kiểm thử**, **đã dùng trong tập thật**. Chưa có video thật thì không ghi đã sử dụng sản xuất. Không ép mọi tài nguyên vào mỗi tập; chọn theo ngữ cảnh, theo dõi độ phủ và tránh bỏ quên qua nhiều tập. Chưa đủ quyền analytics thì giữ backlog, không tạo chỉ số giả.

Tập mới schema 1: mỗi beat khai báo continuity gồm world, location, transition, why. Cảnh đầu open; same không được thay địa điểm; thay địa điểm cần travel/cutaway/return/time_jump có lý do. Custom set phải khai báo camera_intent (locked/push/pull/reaction) và camera_reason. Dùng ít nhất một chuyển động có ý nghĩa hoặc giải thích locked_camera_reason cho cả tập. Bộ dựng đo zoom thật, lưu camera_usage trong proof.json/Learning Bank, HOLD nếu yêu cầu chuyển động nhưng camera không dịch chuyển. Continuity metadata chỉ là kiểm cấu trúc; vẫn phải xem video để kiểm tính liên tục thực tế.

## Creative review bắt buộc
Tập mới schema 1 chạy creative_gate ngay sau QC kỹ thuật, trước export. Báo cáo và bảng ảnh lấy từ MP4 thật ghi nhận vị trí/cỡ mascot, nhịp beat và cảnh lặp để xem lại. Thiếu bằng chứng thì HOLD; cảnh báo bố cục không tự động kết luận xấu. Đọc creative_review trong Learning Bank trước khi lên tập kế tiếp, xem video và lưu góp ý có mốc thời gian. Không chấm điểm nghệ thuật tự động hay yêu cầu chủ kênh thêm một thao tác duyệt.

## Audience review trước tập mới
Chạy `python library/planner.py --bank learning-bank topics` để đọc độ phủ series, tín hiệu day-7 và retention_review. Chỉ đối chiếu cảnh khi exact SHA và timeline final MP4 được xác nhận. Cờ giữ chân là điểm cần xem/nghe lại, không tự quy lỗi cho nhạc, lời thoại hay hình; không đổi quy tắc nếu chưa có bằng chứng lặp. Không sửa video đã đăng hoặc tự đăng.

Cached-only verification: updating production/verification.json with mode cached_pack_only and an existing approved slug triggers the normal produce workflow to pack only, with Gemini and Telegram credentials removed from the production process. No story changes in same commit, no TTS on cache miss, no registration/publishing, and evidence stored only in run artifacts (verification-bank), not production Learning Bank. This is a verification run, not a new approved release.

## 12. Quality-first · kiểm trước khi tốn công dựng
Mọi tập mới schema 1: gate tạo contact sheet đầu/giữa/cuối mỗi beat từ chính renderer, không gọi TTS. Đọc preview_report.json và preview_contact.jpg, so mascot với rig chuẩn, kiểm tương tác, điểm nhìn, chữ, bố cục và sự khác biệt giữa cảnh. GATE OK chỉ là hợp lệ cấu trúc; preview là timing dự kiến. Nếu có lỗi sửa story hoặc set trước khi dùng giọng, không đổi lời duyệt. Không cần thêm vòng duyệt của chủ kênh.
Sau align: dùng đúng timeline giọng Elio; mix_balance.json đo mức giọng so với nền/SFX ở cửa sổ có lời, cờ review khi nền có thể lấn giọng; đây là heuristic trước mastering, không phải đã nghe. Sound.json ghi cue thật. QC MP4 kiểm 30 fps, lead all frames, sync, black/freeze, loudness, true peak. Creative review và thumbnail so ảnh mẫu. Xem/nghe toàn bộ MP4 nếu công cụ cho phép; nếu không, báo rõ phần chưa thể đánh giá và giữ HOLD nghệ thuật. Không coi workflow xanh là video đẹp.
Nếu chỉ có yêu cầu “check GitHub Cục Lạ”: đọc AGENTS.md, START_HERE.md và trạng thái main, learning-bank, các run mới nhất trước; xác định người dùng đang yêu cầu kiểm tra, sửa lỗi hay sản xuất. Kiểm tra active run trước khi tạo run mới; không tự chọn hoặc đổi kịch bản, giọng, quyền, publish. Chỉ dùng pipeline hiện tại và tái sử dụng cache. Báo phần đã làm, phần thực sự được xác minh, giới hạn và bước tiếp theo. Không ghi PASS thay cho quan sát.
Bằng chứng 49069255994: Incursion V44 legacy pack hoàn tất 97.8s/2934 frame/22.53 MB, HIT Elio, timeline cùng SHA, không đăng. Đây không phải kiểm chứng thẩm mỹ hoặc full schema-1 adoption; cần tập mới đã duyệt.

## Học từ phản hồi — kiểm định hành động trong không gian và thời điểm hé lộ (bắt buộc)
Áp dụng mọi tập mới, không chỉ tình huống đã bị góp ý. Hai tiêu chí độc lập với kiểm thử kỹ thuật và tên asset:
1. **Action–environment grounding (logic không gian–hành động):** trước khi chọn/vẽ set, mô tả điểm xuất phát, đích đến, đường đi, độ cao, bề mặt tiếp xúc và trạng thái trước–trong–sau cho hành động. Giám đốc khung cảnh và giám đốc diễn xuất thống nhất cùng hệ tọa độ và địa hình. Nếu lời kể xuống cầu thang thì phải thấy nhân vật bắt đầu trên bậc cao, di chuyển qua bậc hoặc chuỗi shot nối được, kết thúc ở bậc thấp/chiếu nghỉ. Không diễn ngã trên sàn bên cạnh cầu thang rồi gọi là xuống cầu thang. Tương tự bơi phải có tiếp xúc nước, leo phải có điểm bám và thay đổi độ cao, đi qua cửa phải qua ngưỡng cửa. Không coi việc scene ID đúng, mascot luôn hiện diện, pose hợp lệ hoặc camera chuyển động là bằng chứng hành động đúng. Kiểm đầu/giữa/cuối và mốc tiếp xúc quan trọng; xem đoạn chuyển động liên tục để kiểm đường đi, tiếp đất, vật cản và quan hệ không gian. Nếu chưa có rig/asset phù hợp, bổ sung tài nguyên dùng chung hoặc thiết kế chuỗi shot có logic, không đổi lời đã duyệt để né lỗi.
2. **Reveal timing (bảo toàn bất ngờ):** lập bảng cue tiết lộ cho mỗi cú lật, phát hiện, đáp án, câu hài (từ/cụm tiết lộ, mốc âm thanh thật, các lớp chữ/hình bị ảnh hưởng). Tiêu đề trong video (copy), phụ đề đốt vào hình (caption/subtitles), SRT, đạo cụ chứa chữ, biểu cảm, hiệu ứng âm thanh và hình ảnh tiết lộ phải theo thứ tự lời kể; tuyệt đối không cho người xem biết đáp án/câu chốt trước lúc Elio bắt đầu nói cụm tiết lộ. Dùng chữ dẫn trung tính, tách cụm chốt thành cue riêng, không gộp phụ đề kéo cú chốt về sớm; nếu độ dài cue xung đột với mốc nói thì điều chỉnh cue/tách shot chứ không đưa cú chốt lên trước. Căn theo WAV thực tế, không chỉ thời lượng dự kiến hoặc đầu beat. Kiểm ít nhất frame ngay trước và tại/sau mốc hé lộ, đối chiếu cả hai vùng chữ (headline trên, subtitle dưới) và nghe đoạn hoàn chỉnh. Không nhầm cover ngoài video với headline trong video.
3. **Vòng học có bằng chứng:** phản hồi → khái quát thành nguyên tắc → nêu lỗi mẫu và phản ví dụ ở bối cảnh khác → áp dụng storyboard/asset/animation/cue → kiểm đầu ra thực tế → lưu phiên bản, run, phát hiện và trạng thái. L019/L020 là tiêu chuẩn ngang mọi series, không phải lệnh sửa lại tập cũ. Khi tiếp quản phải dùng cả hai nếu có hành động theo địa hình hoặc tình tiết hé lộ; không giới hạn vào hai bài học tối thiểu khác. Đánh dấu HOLD nếu không đủ bằng chứng kiểm; không báo đã huấn luyện trọng số AI hoặc đã đạt thẩm mỹ chỉ vì commit quy tắc.

## 13. Learning Bank tự vận hành và chuẩn Paleo Realism (15/12/2026)
Đọc learning/README.md mục Chu trình học mặc định và design/PALEO_REALISM.md. L046: mỗi run tự ghi cờ cần xem, planner topics hiển thị learning_review_queue; AI tiếp quản tự đọc, phân tích và lưu bài học có bằng chứng, không đợi lệnh học. L047: sinh vật tiền sử/tuyệt chủng và phục dựng phải có hồ sơ paleo_realism, nguồn hình thái, tỷ lệ, chất liệu, chuyển động, môi trường, bất định; giữ mascot Cục Lạ nguyên nét. L048: khi có WAV, kiểm đồng bộ và reveal bằng giọng thật trước production. Cổng metadata không chứng minh chất lượng hình ảnh. Không tự render lại master cũ.

## 14. Tự động render ngay sau Preflight (L049–L051, thay bước 5 cũ)
Chủ kênh đã duyệt kịch bản/revision → AI chuẩn bị đầy đủ trên `draft/approved-<slug>` (short dùng editing_standard smooth_v2) → Preflight PASS → GitHub tự fast-forward main và dispatch produce.yml đúng SHA → QC → kho Telegram. Không thêm vòng duyệt preview của chủ kênh. Nhánh draft thông thường không tự sản xuất; lỗi, main đổi hoặc thiếu evidence thì HOLD. Vẫn giữ duyệt công khai qua bot. Thanh tiến độ liên tục toàn tập, camera easing và dissolve nền ngắn khi hợp lệ; tiêu đề/subtitle không crossfade trước cue. Thumbnail đo bbox chữ thật, cách khung vàng ≥22 px và không che logo/mascot, kiểm crop 1:1. Kiểm chứng MP4 thật trước khi báo đạt thẩm mỹ.
