# Cục Lạ Studio — Hướng dẫn sản xuất

*Bản cứng ngày 18/12/2026. Dùng để bàn giao: một chat mới (Claude, GPT, Codex) hoặc một người khác đọc file này là làm tiếp được clip ngắn và phim dài Tần Số 47.*

## 1. Những thứ cần có

- **Kho mã:** `github.com/cuclastudio-svg/cucla-studio`, nhánh `main`. Hình, giọng, dựng đều chạy trên GitHub Actions. Không dựng phim trong chat.
- **Khóa cất kín trên GitHub (Settings → Secrets):** `GEMINI_API_KEY` (giọng Google), `TELEGRAM_BOT_TOKEN`, `TELEGRAM_OWNER_USER_ID`, `TELEGRAM_LONGFORM_ARCHIVE_CHAT_ID` (gửi bản duyệt), `YT_*`, `FB_*`, `TT_*` (đăng bài), `CLOUDFLARE_*` (bot duyệt). Không bao giờ ghi khóa vào file.
- **Nhánh phụ:** `voice-bank` (giọng đã thu, biên nhận đã gửi), `learning-bank` (bài học), `voice-inbox` (giọng thu hộ). Không xóa ba nhánh này.
- **Font:** gói `studio/v8/assets/type38.zip` gồm Unbounded (tiêu đề) và Inter (chữ thường), đều miễn phí giấy phép OFL. Không đưa font thương mại vào kho.
- **Giọng Google:** mô hình `gemini-3.8-flash-tts`, hạn mức mở lại lúc 15:00 giờ Việt Nam. Gặp lỗi 429 thì chờ hôm sau, không đổi khóa, không dùng nhiều tài khoản để lách.

## 2. Quy trình chung (mọi video)

1. **Đề xuất nội dung** → chủ kênh chọn.
2. **Viết kịch bản đọc** → gửi chủ kênh dạng PDF. Chủ kênh duyệt hoặc ghi số cảnh cần sửa.
3. **Chỉ khi chủ kênh nói "ok"** mới viết kịch bản dựng, vẽ cảnh mới, gọi giọng, dựng.
4. Dựng trên GitHub → video tự vào **Telegram riêng** của chủ kênh. Không tự đăng công khai.
5. Sau khi duyệt, không đổi lời. Đổi lời phải xin duyệt lại.

**Mở đầu:** luôn vào bằng một tình huống đang xảy ra (hành động, biến cố, phát hiện). Không mở bằng câu hỏi "Nếu…", không đọc tiêu đề.

**Logic không gian:** trước khi vẽ, ghi rõ nhân vật đứng ở đâu, đi từ đâu tới đâu, chạm vào gì. Xuống cầu thang thì phải thấy bậc thang. Bơi thì phải có nước.

**Hé lộ:** chữ trên hình, phụ đề, ảnh bìa không được lộ đáp án trước lúc nhân vật nói ra.

## 3. Clip ngắn (dọc 9:16, khoảng 90 giây)

**Tệp:** `episodes/<slug>/story.json` (+ `Kich_ban.md`). Hình V2.2: `"visual_setup": "cucla_v22"`, `"set": "v22_sets"`. Giọng `"voice_tone": "short_comedy"`, Cục Lạ đọc bằng giọng Elio.

**Khung 80–95 giây, mỗi beat khai `hit`:**

| Đoạn | Thời điểm | hit | Việc phải làm |
|---|---|---|---|
| Mở giữ chân | 0–5 s | surprise | Tình huống bất ngờ, diễn bằng hình |
| Gài câu hỏi | 5–15 s | question | Hậu quả kéo ra câu hỏi |
| WOW | trước 25 s | wow | Sự thật hoặc hình gây "ồ" |
| Giải thích | 25–75 s | explain + reveal/twist | Không quá 12 s giải thích liền mà không có điểm cuốn |
| Đáp án | khoảng 70–80 s | reveal | Gọi tên hiện tượng |
| Kết hài | 8–12 s cuối | gag | Cú hài từ chính tình huống, không tóm tắt bài học |

- Tối đa 22 chữ mỗi beat, khoảng 3 chữ mỗi giây, câu mở tối đa 15 chữ.
- Tư thế phải hợp với bề mặt nhân vật đứng (`library/poses.json`). Có Bíp với nhiều dáng.
- Thỉnh thoảng dùng **Mise-goma** cho khoảnh khắc lớn nhất (`design/MISE_GOMA.md`): hai cảnh tạo đà tối đa 2,5 s, cao trào tối đa 12 chữ. Không vừa thì bỏ, không ép.

**Đẩy tập:**

1. Làm trên nhánh `draft/<slug>`, không đẩy thẳng `main` để thử.
2. Chạy `python studio/v8/tools/preflight.py episodes/<slug>/story.json --fix`. Không chạy được tại chỗ thì đẩy nhánh draft, workflow **Cục Lạ · Preflight** tự kiểm và tự sửa phần máy móc.
3. Sửa hết lỗi chất lượng trong một lượt, chạy lại tới khi ra `PREFLIGHT OK`, xem `preview_contact.jpg`.
4. Đưa lên `main` một lần. `produce.yml` tự làm giọng → căn lời → dựng → kiểm → gửi Telegram.

## 4. Phim dài Tần Số 47 (ngang 16:9, 10–20 phút)

### Tệp của bộ phim (`series/tan_so_47/`)

| Tệp | Dùng để |
|---|---|
| `CANON_V2.md` | Luật cốt truyện: tuổi, cách xưng hô, bản đồ, luật chạm giấy thì quên. Đọc trước khi viết |
| `ban_doc_v2/T0X.md` | Kịch bản đọc từng tập (bản gửi chủ kênh duyệt) |
| `phim/T0X.txt` | Kịch bản dựng: từng cảnh, góc máy, tiếng động |
| `phim/T0X.json` | Thông tin tập: số phiên bản, đã duyệt, tên tập sau, ảnh bìa, tiêu đề và mô tả YouTube |
| `voices.json` | Giọng từng nhân vật (Google) |

**Giọng:** dẫn chuyện `dan` = Algieba; Cục Lạ = Elio; Viễn = Charon; Tín = Algenib; Lam = Erinome; Dấu = Fenrir; Nhịp = Achernar; Mầm = Gacrux. Bác Khiêm dùng chung giọng Tín, cô Hạnh dùng chung giọng Nhịp. Lời trong ký ức (`khiemxua`, `hanhxua`) có tiếng vang. Bíp không nói, chỉ kêu "bíp" và bắt chước âm thanh. Mỗi nhân vật chỉ gọi giọng **một lần cho cả tập**. Đổi một câu của ai thì phải gọi lại giọng người đó.

**Không có nhạc nền.** Chỉ có tiếng động và tiếng 47 Hz.

### Viết kịch bản dựng (`T0X.txt`)

```
== bối_cảnh buổi | cast=tin,cucla,bip map=pier note=Gần trưa tag=Buổi sáng
N [insert=tên_cận_cảnh sfx=wave]: Lời người dẫn chuyện.
tin>cucla [cam=close mood.tin=worry]: Bác Tín nói với Cục Lạ.
cucla [cam=ots pose.cucla=point]: Cục Lạ nói.
~ 2.4 [cam=close focus=bip sfx=bip1]
```

- Bối cảnh: `station`, `shore`, `shoal` (bãi cạn sau mũi đá), `pier`, `sandbar`, `lookout`, `stairs`, `lamp` (phòng đèn), `room`, `memory` (ký ức), `black`. Buổi: `day`, `dusk`, `night`.
- `N` = người dẫn chuyện. `~ giây` = khoảng lặng có hình. `pose.ai=`, `mood.ai=` giữ tới khi đổi, `-` là bỏ.
- Góc máy: `wide`, `two`, `ots`, `close`.
- Cận cảnh đạo cụ: `insert=` lấy từ kho `longform/inserts.py`, `inserts_b.py`, `inserts_c.py`.
- `replay=ai:Chữ_đầu_câu` phát lại câu đã thu, ví dụ máy ghi âm.
- Mọi câu thoại phải khớp từng chữ với bản đọc đã duyệt. Bài kiểm tự so.

### Luật cảnh chạm giấy (mọi tập giống nhau)

1. Có một ký ức vui ngay trước, kèm vật chứng: ảnh chụp hoặc máy ghi âm.
2. Vừa chạm vừa ngân ba nốt → tiếng tắt, vòng sáng xanh loang ra → thấy lại nơi chốn ngày xưa, bóng người không rõ mặt.
3. Ở hiện tại, Cục Lạ đứng cứng, gọi không thưa. Có người kéo tay ra là dứt.
4. Ký ức vừa mất hiện thành một tấm ảnh trắng dần.
5. Sau đó có lời kể hoặc vật chứng cho thấy cậu đã quên gì.

### Hình nâng cấp (từ Tập 3, `visual_v22/look.py`)

Mặc định bật. Gồm tông trầm làm nổi nhân vật (ngoài trời giảm một nửa), ánh sáng theo người nói, hậu cảnh mờ ở cận cảnh, máy quay đẩy, lia, rung, câu dài thì cắt vào cận mặt, bụi, mây, chim, sao, nước lấp lánh, chớp mắt (cả Cục Lạ), vân nền. Tập cũ khai `"look": false` để giữ hình đã phát.

### Ảnh bìa (`longform/thumb.py`)

Style kênh: hoàng hôn bến cảng, Cục Lạ nét V2.2 to bên trái, hai dòng chữ trắng ngà và cam, một mảng lớn phát sáng bên phải. Khai trong `T0X.json`:

```
"thumb": {"title": ["DÒNG 1", "DÒNG 2"], "hero": "tên_cận_cảnh", "at": [giây, tiến độ], "pose": "surprise"}
```

Hoặc `"stone": "CHỮ KHẮC"`. Thử: `python -m longform.thumb series/tan_so_47/phim/T03.json ra.jpg`.

### Dựng

1. Kiểm tại chỗ: `python -m unittest longform.test_film_build` và `python -m longform.build series/tan_so_47/phim/T0X.txt --no-voice --sheet --until plan` (xem `work/<slug>/sheet.jpg`).
2. Đẩy lên `main`, rồi chạy `gh workflow run phim-dai.yml --ref main -f film=T0X`. Lịch tự chạy lúc 15:12 và 19:27 để lấy nốt giọng nếu hôm trước hết hạn mức.
3. Workflow: lấy giọng thiếu → cắt câu bằng nhận dạng giọng → dựng song song → kiểm MP4 → gửi bản duyệt Telegram → ghi biên nhận vào `voice-bank/film/<slug>.json` (theo phiên bản và mã commit).
4. Chỉ báo xong khi thấy `REGISTERED` và biên nhận đúng phiên bản. Sửa tập đã gửi thì tăng `version` trong `T0X.json`.

### Tình trạng bộ phim (18/12/2026)

| Tập | Tên | Trạng thái |
|---|---|---|
| 1 | Tiếng hát dưới biển | Đã đăng YouTube |
| 2 | Sau tiếng gọi | Đã dựng, đã gửi Telegram |
| 3 | Con thuyền không người | Đã duyệt, kịch bản dựng xong, chờ dựng |
| 4–10 | Rãnh Vọng … | Có bản đọc, chưa viết lại theo kiểu chi tiết |

Mỗi tập mới: viết bản đọc chi tiết như Tập 2 và Tập 3 (mỗi cảnh ghi nơi chốn, giờ, ai có mặt; hành động tả từng bước; người dẫn chuyện nói rõ chỗ dễ khó hiểu) → gửi PDF → chờ duyệt.

## 5. Sự cố thường gặp

| Hiện tượng | Xử lý |
|---|---|
| GitHub báo hết phút hoặc lỗi thanh toán | Kho riêng tư có 2.000 phút mỗi tháng. Chờ sang tháng, tăng hạn mức chi tiêu, hoặc để kho công khai (miễn phí) |
| Google 429 | Hết lượt trong ngày. Chờ lịch 15:12 hôm sau |
| Google 5xx | Thử lại, tối đa 3 lần mỗi ngày cho cùng một đoạn |
| Chữ dính dấu lạ hoặc thiếu dấu | Font không đủ tiếng Việt. Chỉ dùng font trong `type38.zip` |
| Biên nhận cũ làm tưởng đã gửi | Biên nhận theo phiên bản: tăng `version` khi dựng lại |
| Câu thoại lệch bản duyệt | Bài kiểm báo `KHÁC`. Sửa kịch bản dựng cho khớp, không sửa lời đã duyệt |
