# LỊCH SỬ THIẾT KẾ — KHÔNG ÁP DỤNG MỸ THUẬT CŨ
Từ 16/12/2026, dùng [Cục Lạ V2.2](../visual_v22/README.md). Giữ quy tắc kỹ thuật/âm thanh không xung đột; không tái sinh hình cảnh cũ hoặc chuyển động idle lặp.

# Chuẩn nét & màu Cục Lạ (2.5D) — bắt buộc cho mọi người dựng (Claude, GPT, người)

Mục tiêu: ai dựng cũng ra cùng một "tay vẽ", ngắn và dài như nhau. Mẫu chuẩn: `library/atlas/index.jpg` (đồ vật, khối cảnh) và `library/atlas/scenes.jpg` (cảnh nền).

1. **Tìm trước, vẽ sau:** xem atlas + `library/objects.json` + `library/scenes.json`. Có rồi thì gọi lại (đổi tham số), không vẽ lại.
2. **Màu:** chỉ dùng `palette.<TÊN>` hoặc `palette.haze/shade/mix`. Không viết mã hex, không `set_source_rgb` với số tay. Cần màu mới → thêm vào palette.py (đúng nhóm) rồi mới dùng.
3. **Nét:** viền mực `palette.INK`, dày 3–5 px ở khung 1080 (vật nhỏ 3, vật lớn 4–5, tối đa 6). Bo góc nét tròn (`kit25.shape`, `props25.ink_poly`). Không viền màu khác mực trừ vệt sáng.
4. **Khối 3 sắc, sáng trên-trái:** mặt sáng (`shade +`), mặt giữa, mặt tối/cạnh (`shade −`). Vật có độ dày thì vẽ mặt cạnh (xem board, tank, crate).
5. **Chiều sâu:** vật xa dùng `palette.haze(màu, độ xa)`; mọi vật đặt trên đất có `kit25.contact_shadow`; nền nhận `kit25.depth_grade` tự động.
6. **Lớp:** trời → xa → giữa → mặt đất/nước → vật → nhân vật (renderer) → tiền cảnh. Mỗi lớp/vật là một hàm riêng tham số hóa (vị trí, cỡ, hướng, t), không vẽ cả cảnh trong một hàm.
7. **Lưu lại:** vật/sinh vật/hiệu ứng mới → `studio/v8/props25.py`; khối môi trường → `studio/v8/kit25.py`; sơ đồ → module set; đăng ký `library/objects.json` (hoặc scenes.json cho cảnh nền) → `python library/atlas.py`. `test_style` chặn hàm vẽ chưa đăng ký, màu ngoài bảng, nét quá dày.
8. **Cảnh cũ:** renderer tự chuẩn hóa màu nền về bảng; khi tập dùng lại cảnh cũ, nâng nó lên kit25 một lần.

## 9. Paleo Realism — lớp đối tượng khoa học (L047)
Sinh vật cổ đại/tuyệt chủng được phục dựng bán hiện thực, giữ palette, nét viền và pipeline 2.5D chung nhưng tăng chi tiết sinh học, mặt khối, vân vật liệu và bóng tiếp xúc. Cục Lạ/Bíp không đổi rig hoặc tỷ lệ. Không làm đối tượng thành sticker/cute icon. Xem design/PALEO_REALISM.md: anatomy, material, motion, scale, habitat, uncertainty; có nguồn kiểm chứng và kiểm khung hình/chuyển động thực tế. Tái sử dụng tài nguyên cũ chỉ sau khi đối chiếu đúng taxon và chuẩn mới.


## Thumbnail (L053)
Headline chính không dùng rectangle trắng/kem sau chữ; viền nhỏ đi theo hình glyph, box vàng chỉ dòng nhấn. Duy trì safe area L050.

## Cinematic 2D V2 (L054)
Giữ nét mực Cục Lạ, hình khối có độ nặng, đường cong Bézier tự nhiên, 3 lớp độ sâu, gradient có lý do ánh sáng, vệt trắng/bọt/phản xạ nhỏ có chọn lọc. Sóng là đường cong nối tiếp theo phối cảnh, không là tam giác cứng. Tách nền, giữa, tiền cảnh, FX; không dính chữ hoặc nhân vật. Xem hình render và tránh nhiễu chi tiết. Không đánh đồng render thành công với đẹp.