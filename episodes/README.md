# episodes/<slug>/story.json

Mỗi tập một thư mục, tên thư mục = `slug` (chữ thường, số, `_`). Mẫu đầy đủ: [thoi_loi/story.json](thoi_loi/story.json).

## Quy chuẩn bank cho tập mới

Xem [library/README.md](../library/README.md). Tập mới bắt buộc library_schema=1, series_id thuộc topics.json, learning_applied ít nhất 2 bài học liên quan, cover.template=bright_v1. Mỗi beat ghi scene_ids (các ID đã đăng ký trong scenes.json), pose_intent và contact cho pose41. cover.mascot được tùy chỉnh x/y/pose/u/look/gaze_y, không chỉnh kích cỡ. Module set phải có cover_background(c,t) chỉ vẽ bối cảnh/vật thể. Tập lịch sử không đổi master. Tính review_hash sau khi hoàn tất metadata.

## Khóa cấp tập

| Khóa | Ý nghĩa |
|---|---|
| `slug`, `title`, `mood` (`mystery`…) | Định danh và nhạc nền |
| `set` | Module bối cảnh trong `studio/v8/` (vd `thoi41`). Có `prepare(beats, fmt)`, `back(c, b, u, t)`, `scene(c, b, u, t) → (x, y, h, target)`, `shoes(b, u)`, tùy chọn `cover_art(c, t)` |
| `logic41: true` | Bật bối cảnh đúng logic (nước, bùn, vách) — xem studio/v8/V41.md |
| `version` | Số phiên bản phân phối; tăng khi hình hoặc tiếng thay đổi sau khi đã gửi duyệt |
| `sources[]` | `url` (https), `locator` (bài, mục, ngày), `finding` (điều nguồn nói) |
| `science` | `assumptions[]`, `limits[]`, `review_hash` (= `science25.digest(story)`, tính lại sau mỗi lần sửa) |
| `story` | `mode` (`what_if`), `premise`, `goal`, `question`, `answer` (cụm phải xuất hiện trong lời kết), `gag`, `initial_state` |
| `cover` | `{"top": "CÁ LEO", "box": "CÂY?!"}` chữ bìa; `cover_title` tiêu đề thẻ |
| `distribution` | `fb`, `yt_title` (≤ 100 ký tự), `yt_desc`, `tiktok`; không chứa `#` (hashtag kênh tự thêm) |
| `voice_style` | Tùy chọn; mặc định chỉ dẫn Elio chuẩn của kênh |

## Mỗi cảnh (`beats[]`)

| Khóa | Ý nghĩa |
|---|---|
| `act` | `hook` → `problem` → `explore` → `conclusion` (đúng thứ tự) |
| `step` (explore) | `attempt`, `consequence`, `insight`, `verify` — phải có attempt → consequence → insight |
| `move` | `startle`, `inspect`, `test`, `brace`, `notice`, `wait`, `tug`, `recover` (không 3 cảnh liền cùng move) |
| `pose41` | Tư thế mở rộng: quay người, gag, đạo cụ (studio/v8/V41.md) |
| `spoken` | Lời đọc nguyên văn đã duyệt (≤ 8 giây; cảnh cuối ≤ 11 giây) |
| `copy` | 2 dòng tiêu đề trên màn hình |
| `caption` | Dòng chú thích ngắn khi xem trước không giọng |
| `claim` | `{"kind": "fact", "sources": [i]}` · `hypothesis` · `inference` (`based_on`, `reason`) · `fiction` |
| `cause` / `result` | Chuỗi trạng thái: `cause` của cảnh sau = `result` của cảnh trước |
| `place`, `level`, `sound`, `reaction`, `freeze` | Giữ như mẫu (`jungle`, `0.35`, `air`/`step`, `off`, `off`) |
| `epilogue: true` | Cảnh gag cuối (claim `fiction`) |

`seconds` chỉ là ước lượng; sau khi có giọng, `produce.py` đo lại từ bản thu.

## Tự động sau khi đẩy lên main

`produce.py`: kiểm (science25 + director14 + tư thế) → giọng (voice-bank hoặc API) → căn lời theo khoảng lặng và số âm tiết (báo cáo `align_report.json`, lệch nhiều thì HOLD) → phụ đề theo âm tiết → dựng 30 fps có cache → nhạc + phối → QC 13 mục → bìa → đóng gói (≤ 23,5 MB, tự chọn CRF) → thẻ duyệt Telegram.
