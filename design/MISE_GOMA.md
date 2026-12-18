# Mise-goma · Dominant Impact Panel (khóa từ 13/12/2026, L036)

Kỹ thuật dồn trang manga: vài khung nhỏ tạo đà rồi **một khung lớn nhất** trả cao trào.
Trong video Cục Lạ: **hai cảnh ngắn tạo đà → một cảnh rộng hơn, dài hơn, bố cục mạnh**.
Dùng **thỉnh thoảng**, đúng lúc; không phải hiệu ứng trang trí. Bộ kiểm: `studio/v8/misegoma.py` (chạy ở gate).

## 1. Khi nào được dùng (bắt buộc chọn một)
`twist` cú lật · `decisive_action` đòn/quyết định then chốt · `disaster` thảm họa · `big_reveal` phát hiện lớn ·
`key_debut` lần đầu một nhân vật quan trọng xuất hiện. Không dùng cho câu giải thích, cảnh chuyển, gag nhỏ.

**Tần suất:** Short ≤ 1 lần/tập. Video dài ≤ 1 lần/chương và cách nhau ≥ 60 giây. Không hai Mise-goma liền nhau.

## 2. Khai báo trước khi tạo hình (đặt trong beat cao trào, khóa `misegoma`)
```json
"panel": "misegoma",
"misegoma": {
  "reason": "big_reveal",
  "build_1": "Cận mắt Cục Lạ khựng lại, đồng tử co (phản ứng/chi tiết)",
  "build_2": "Bíp rung đuôi, cả hai lao về phía cửa sổ (chuẩn bị/truy đuổi)",
  "climax": "Toàn cảnh hố đen nuốt nửa bầu trời, tàu nhỏ xíu ở góc dưới",
  "focus": "Mép chân trời sự kiện ngay trên đầu tàu",
  "emotion": "choáng ngợp → sợ hãi",
  "why_big": "Lần đầu khán giả thấy kích thước thật của hố đen; mọi lựa chọn sau phụ thuộc vào hình này",
  "lead_lines": "diagonal"
}
```
Hai beat **ngay trước** beat cao trào là `build_1`, `build_2` (đặt `"panel": "build"`).

## 3. Luật nhịp video (gate kiểm bằng số)
| Thành phần | Luật |
|---|---|
| Hai cảnh tạo đà | mỗi cảnh ≤ 2,5 giây và ngắn hơn rõ rệt cảnh cao trào; cảnh 2 nhanh hơn hoặc bằng cảnh 1 (tăng tốc) |
| Cảnh cao trào | ≥ 1,6 × trung bình hai cảnh tạo đà và ≥ 3 giây; giữ ít nhất 0,8 giây sau khi lời chốt kết thúc |
| Chữ | lời đọc cảnh cao trào ≤ 12 chữ; tiêu đề trong hình ≤ 1 dòng; phụ đề không đè điểm nhìn |
| Khung | cảnh cao trào chiếm toàn khung (≈ 2/3 trang ↔ 100 % khung video), máy quay rộng hơn hai cảnh trước |
| Âm thanh | hai cảnh đà: nhạc/SFX dồn lên; cao trào: một cú hit hoặc khoảng lặng 0,3–0,5 s ngay trước cú hit |

## 4. Bố cục cảnh cao trào (bản nâng cấp cho video)
1. **Một chủ thể, một hành động đọc được ở hình nhỏ** (thumbnail test: thu 20 % vẫn hiểu).
2. **Đường dẫn mắt hội tụ vào điểm va chạm/điểm nhìn**: đường chéo khung, phối cảnh mạnh, speed line — tối đa một hệ đường dẫn, không để nền rối.
3. **Chuyển cảnh vào cao trào là phá khung**: hai cảnh đà có thể chia khung chéo (split) ở nửa khung; cảnh cao trào mở toàn khung bằng cắt cứng hoặc lia mở rộng ≤ 0,3 s.
4. **Tỷ lệ chủ thể**: cảnh đà dùng cận/trung cận; cao trào dùng toàn/đại cảnh hoặc cực cận có nền phối cảnh sâu — luôn khác hẳn cỡ cảnh hai khung trước.
5. **Hướng đọc**: chuyển động trong ba cảnh cùng một hướng (trái → phải cho tiến tới, ngược lại cho lùi/đe dọa). Không đảo hướng ngay ở cao trào trừ khi đó chính là cú twist.
6. **Spoil-safe (L020)**: hai cảnh đà không lộ đáp án; chữ/hình của cao trào chỉ xuất hiện khi Elio bắt đầu nói cụm hé lộ.
7. **Logic không gian (L019)**: điểm xuất phát ở cảnh đà phải dẫn được tới vị trí ở cao trào.

## 5. Cấm
Chia đều ba cảnh; dùng Mise-goma cho câu giải thích; hai Mise-goma liên tiếp; nhồi nhiều chủ thể; phụ đề dài trong cảnh cao trào; speed line che mặt nhân vật.
