# Tần Số 47 — mẫu tiêu đề và mô tả YouTube (cố định từ 19/12/2026)

Mỗi tập khai trong `phim/T0X.json` → `distribution.yt_title`, `distribution.yt_desc`, `distribution.chapters`.

## Tiêu đề
`<Câu hỏi gây tò mò, viết hoa chữ đầu mỗi từ>? | Tần Số 47 - Tập N`
- Phần câu hỏi tối đa khoảng 45 ký tự, nói đúng điều bí ẩn chính của tập, không lộ đáp án.
- Không lặp lại chữ trên ảnh bìa: ảnh bìa hỏi một câu, tiêu đề hỏi một câu khác bổ sung.

## Mô tả (đúng thứ tự)
1. Một câu mở: tình huống bí ẩn của tập.
2. Hai, ba câu tóm tắt, dừng trước cú lật cuối.
3. `Chương:` rồi các mốc `m:ss Tên cảnh` (bắt đầu 0:00, mỗi chương ≥10 giây). Tên chương lấy theo tên mục trong `ban_doc_v2/T0X.md`, không được lộ đáp án.
4. `Tập trước: …` / `Tập sau: …` (tập chưa có thì ghi "sắp ra mắt").
5. Dòng cố định: `Tần Số 47 là phim hoạt hình nhiều tập của Cục Lạ Studio. Câu chuyện và nhân vật hư cấu.`
6. Dòng cố định: `#TanSo47 #CucLa #hoathinh`

## Lấy mốc chương chính xác
Sau khi tập đã có đủ giọng trên `voice-bank`: clone nhánh voice-bank vào `./voice-bank`, chạy
`python -m longform.build series/tan_so_47/phim/T0X.txt --until plan --no-asr`, rồi đọc `work/<slug>/plan.json`: shot có `first` là đầu cảnh, thời điểm = `f0 / 30` giây.
