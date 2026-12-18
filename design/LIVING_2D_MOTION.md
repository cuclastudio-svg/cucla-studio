# LỊCH SỬ THIẾT KẾ — KHÔNG ÁP DỤNG MỸ THUẬT CŨ
Từ 16/12/2026, dùng [Cục Lạ V2.2](../visual_v22/README.md). Giữ quy tắc kỹ thuật/âm thanh không xung đột; không tái sinh hình cảnh cũ hoặc chuyển động idle lặp.

# CUCLA Living 2D Motion — V1
Applies to every scene in Shorts and long videos. This is a design specification, not an implemented renderer.
## Mandatory character motion
Use approved mascot assets only. Mascot must remain visible and animated in every scene, including pauses and transitions. Continuous low-amplitude idle motion: breathing, tail sway, body bob, intermittent blinking. Layer emotional reactions and story-driven actions over idle; avoid constant large movements. No redesign, no 3D, no per-scene AI imagery.
## Seven layers (back to front)
1. Background: palette, gradient, depth, subtle parallax.
2. Ambient: context-appropriate dust, stars, clouds, wind or particles.
3. Main scientific objects: diagrams, maps, planets, comparisons.
4. Mascot: persistent idle plus emotion and action.
5. Interaction: impact, shockwaves, object reactions.
6. Hand-drawn foreground FX: wind strokes, arrows, rings, surprise rays, speed lines, vibration marks.
7. Typography and subtitles: approved display font and Nunito, readable safe zones.
## Doodle FX
Reusable SVG paths and deterministic frame-based animation. Use stroke reveal, dash offset, opacity, translation, scale and rotation. Wind, particles and speed lines must match scene context. Keep ambient low contrast and away from text. No random flashing. Use a seeded generator for reproducibility.
## Scene contract (proposed)
Every scene declares mascot asset, emotion, action, idle profile, normalized position/scale, ambient profile, foreground FX, camera and typography. Mascot motion continues through scene boundaries; transitions must not hide it. Render QC must check actual frames, not just metadata.
## Typography
Use user-approved Cục Lạ Display font and Nunito Bold. Actual files and license verification pending; do not silently substitute for final renders.
## Pilot
Build a 30-second sample in both aspect ratios. Compare static vs ambient motion, inspect mascot identity and visibility, text legibility, timing and render speed. No paid dependencies or billing without approval.


## Các tập tiếp theo

Áp dụng [kiểm tra tiếp xúc và địa hình](MOTION_CONTACT.md) trước khi duyệt hình. Sau export, xem [quy trình phân phối](../distribution/README.md). Lỗi chuyển duyệt và đăng chỉ xử lý ở bước bị lỗi.
