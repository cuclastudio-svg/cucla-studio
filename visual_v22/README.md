# Cục Lạ V2.2 — nguồn mỹ thuật duy nhất
Chủ kênh duyệt hướng 2D ngày 16/12/2026. Không fallback V8/V41.

| Thứ cần | Ở đâu |
|---|---|
| Danh sách pose, cảnh, đạo cụ, hash, trạng thái duyệt | `manifest.json` (sinh bằng `art/build.py`, không sửa tay) |
| Nguồn vẽ vector | `art/cucla.py`, `art/bip.py`, `art/scenes.py` (nét chung: `art/kit.py`) |
| Bộ dựng clip ngắn 9:16 | `engine.py`, nối pipeline qua `studio/v8/v22_sets.py` |
| Mẫu story đầy đủ | nhánh `draft/cat_lun`: `episodes/cat_lun/story.json` |

## Luật hình (code tự kiểm ở Preflight)
1. **Mỗi câu nói, mỗi nhân vật cử động tối đa 1 lần rồi giữ nguyên dáng.** Không thở/nhún/chớp mắt lặp, không lip-sync. Đổi pose (`next`) cũng tính là 1 lần.
2. Cục Lạ: một mắt, không miệng, thân bạc, quần vàng, kính vàng-xanh, đuôi đỏ. Hai tay giữ hai mép quần. **Khi chỉ một tay giữ, cạp quần bên kia tuột nhẹ** (dùng `shortsSlip`, áp cho mọi pose một tay mới).
3. Không lật ảnh Cục Lạ để giả góc; dùng pose đúng góc. Bíp được lật ngang.
4. Bíp đúng bốn chân, không nói tiếng người; **clip ngắn có Bíp ở ít nhất nửa số cảnh** và có việc để làm (hoặc ghi `bip_reason`).
5. Cảnh native 1080×1920, xanh xám/đá trầm, nét mực dày, không lấn màu nhân vật. Lún/ngập phải bị vật liệu che thật (`sand`).
6. Bìa: như luật bright_v1; mascot vẽ bằng pose V2.2.

## Khối `v22` của mỗi beat
`{"scene": id, "actors": [{"id","pose","x","y","h","move","at","next","next_at","sand"}], "props": [...], "fx": [...], "zoom": [1,1.07]}`
`x,y` = điểm chạm đất; `h` = chiều cao đứng chuẩn (mọi pose cùng thang). `at` = thời điểm theo tỷ lệ cảnh. `sand` = cao độ mặt cát khi lún. `on_reveal: true` = chỉ hiện khi đọc tới `protected_reveal`.
move: hold, hop, enter_left, enter_right, sink, rise, shake, lean_back, pop. fx: rings, tank, density, grains, level, uparrow, water_in, tide, burst.

## Thêm pose/cảnh/đạo cụ
Thêm hàm vào file `art/` tương ứng → `python visual_v22/art/build.py` → xem ảnh → `python visual_v22/check.py verify`. Ảnh mới luôn là `draft_awaiting_owner_approval`; chỉ chủ kênh đổi thành duyệt.

## Nhiều nhân vật trong khung (`stage.py`, `world.py`)
Sáu người Tần Số 47 có **5 góc**: 3/4 và sau lưng (`art/people.py`), chính diện, ngang 90°, chéo sau (`art/people_views.py`). Thân theo tư thế (stand, listen, talk, point, think, worry, surprise, hold) ghép đầu theo nét mặt (neutral, talk, smile, worry, surprise, closed).
Bối cảnh dựng 3D một lần trong `world.py` (`station`, `shore`), máy quay đặt đâu cũng được. Thêm bối cảnh = thêm một hàm, không vẽ lại từng góc.
Chỉ ghi ý, **không ghi tọa độ**: `{"scene", "cast": [trái→phải], "say": [{"who","text","to","cam"}], "mood": {}, "pose": {}}`. `cam`: wide, two, ots (qua vai), close, low, high, reverse; bỏ trống thì máy tự đổi góc theo từng câu, không lặp hai câu liền.
Máy tự lo: phối cảnh, góc nhìn từng người theo hướng họ nhìn và chỗ đặt máy, người tiền cảnh không che mặt người nói, đồ vật chắn khung tự bỏ, ô thoại tìm chỗ trống, nhãn tên theo màu, lời dài tự tách ≤ 22 chữ/ô. Bíp không có ô thoại.
Góc chéo sau dùng lại đúng bóng dáng góc 3/4; chính diện/ngang/lưng đầu to ngang góc 3/4, chân xoạc, gối và khuỷu hơi bung, tóc có lọn (không vẽ khối trơn). Luật hình người: tóc nữ không bao giờ nối dưới cằm, mặt nữ không có mảng bóng dưới hàm (nhìn thành râu); áo–quần không hở nền; gấu quần chạm giày; mỗi người một màu áo riêng (Lam tím, Viễn xanh); bà Mầm luôn chống gậy.
`stage.read_md(file)` đọc thẳng bản đọc `series/tan_so_47/ban_doc_v2/T0X.md` ra cảnh nháp. Kiểm: `pytest studio/v8/test_v22_stage.py` (mọi người nói × mọi góc máy × 2 khổ).

## Bản đồ mở cảnh (`place.py`)
Bản đồ 3D làng Cửa Vọng, biển ở phía bắc, vị trí khớp kịch bản. Máy hạ từ toàn cảnh xuống nơi đến, ghim rơi, hiện tên + buổi, rồi mở vòng tròn từ ghim vào cảnh. `plan()` tự quyết để không lạm dụng: bản đồ chỉ khi tới nơi lần đầu trong tập (tối đa 3 lần/tập, cảnh đầu luôn có), quay lại chỗ cũ hoặc đổi buổi chỉ hiện dòng chữ nhỏ 2 giây, ở yên một chỗ thì không hiện. Nơi chốn từng mục: `series/tan_so_47/noi_chon.json`.

## Giọng nhân vật phim dài
`series/tan_so_47/voices.json` khóa một giọng + một chỉ dẫn cho mỗi người. Thu: workflow **Elio · Kho giọng**, ô `cast` = `all` hoặc id. Lưu ở nhánh `voice-bank`, thư mục `cast/<id>/<khóa>`; có rồi thì không thu lại. Chung trần 10 lượt/ngày với Elio.

## Còn thiếu
Phim dài 16:9: mới có 2 bối cảnh 3D (trạm, bãi đá). Giọng từng người đã có bản mẫu nhưng chưa nối vào bộ dựng và produce.yml.

## Dựng phim dài (`longform/build.py`, workflow **Cục Lạ · Phim dài**)
Một tập = `series/<bộ>/phim/T0X.txt` (kịch bản phim, mỗi dòng một đoạn máy) + `T0X.json` (`slug`, `version`, `approved`, chữ bìa, bài đăng). Đẩy lên main với `approved: true` là đủ: workflow tự lấy mỗi nhân vật **một lượt giọng cho trọn tập**, cắt theo câu, dựng, kiểm, gửi bản duyệt riêng. Thiếu giọng (429) thì lịch 15:12 và 19:27 giờ VN chạy tiếp. Sửa phim đã gửi thì tăng `version`.
Thử: `gh workflow run phim-dai.yml -f film=T01 -f check=true` (không gọi giọng, không gửi). Hình chèn cận cảnh: `longform/inserts.py`. Bíp cao chừng nửa Cục Lạ khi đứng chung khung. Kiểm: `python -m unittest longform.test_film_build`.
Kho cận cảnh 2: `longform/inserts_b.py` (ảnh chụp, máy ghi âm, sổ, đồng hồ, ký ức xanh `mem_*`, phai ký ức `forget`). `replay=ai:chữ_đầu_câu` phát lại câu đã thu. Ảnh bìa cùng style kênh: `longform/thumb.py`, khai `"thumb"` trong `T0X.json`.
