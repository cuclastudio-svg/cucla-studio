# Giám đốc chuyển động · Thư viện trường hợp V1

Bổ sung cho [MOTION_CONTACT.md](MOTION_CONTACT.md). Áp dụng cho mọi tập mới (Shorts và video dài), không dựng lại tập đã duyệt.
Nguồn: góp ý của chủ kênh sau tập "Khủng long leo tường?" (V40, 13/12/2026). Nội dung đạt; phần chuyển động còn sai logic vật lý.

Thứ tự: yêu cầu mới nhất của chủ kênh > MOTION_CONTACT.md > file này > thói quen dựng cũ.
Trước khi render chạy `python engine/motion_lint.py <storyboard.json>`. Lỗi → HOLD hình, sửa cảnh liên quan, giữ giọng Elio, âm thanh và phụ đề đã khớp.

## 0. Năm câu hỏi cho mỗi cảnh

1. **Đứng trên gì?** Mỗi nhân vật có mặt tiếp xúc: đất, đá, bùn, cát, nước nông, nước sâu, không khí, trong nhà, xe.
2. **Lực nào làm nó chuyển động?** Chân đẩy, trọng lực, dòng nước, mảng kiến tạo ép. Không có lực thì không dịch chuyển.
3. **Các phần có khớp nhau?** Quần, giày, khăn, kính, bóng đổ, gợn nước, bụi đi theo cơ thể.
4. **Tỉ lệ và thời gian hợp lý?** Quá trình hàng triệu năm cần ký hiệu thời gian, không bật lên như cánh cửa.
5. **Liên tục giữa các cảnh?** Cùng một vách thì cùng hình dáng, màu, hướng sáng. Nước luôn chảy từ cao xuống thấp.

## 1. Nước

| Tình huống | Sai | Đúng |
|---|---|---|
| Lội nước nông (tới gối) | Bàn chân đặt trên mặt nước, bước như đường khô | Chân đặt trên đáy; mask che phần dưới mặt nước; gợn tròn tại điểm chạm mỗi bước; giọt bắn nhỏ; bước chậm ~30%, thân nghiêng tới; ống quần sẫm (ướt) dưới mực nước |
| Nước sâu | Đi bộ | Bơi (tay quạt, đầu nhô), thuyền/phao, nhảy đá kê, hoặc đổi lộ trình lên bờ |
| Khủng long ở hồ | Thân nổi trên mặt hồ, chân bước như trên đất | Đi ở **bờ bùn**; nếu xuống nước thì chân chìm tới khuỷu/đùi, gợn quanh mỗi chân, bùn bắn |
| Dấu chân | Xuất hiện trên mặt nước | Chỉ in trên bùn, cát ướt, đất mềm; nước rỉ nhẹ vào vết lõm |
| Sang bờ bên kia | Bước thẳng qua lớp nước | Cầu, đá kê, bơi, hoặc cắt cảnh sang bờ kia |
| Đứng gần nước | Mép nước cứng, mặt nước đứng im | Viền bọt mảnh, phản chiếu mờ 20–30%, mặt nước động nhẹ |

## 2. Sông, suối, hồ, địa hình

| Tình huống | Sai | Đúng |
|---|---|---|
| Sông trong phối cảnh | Dải xanh phẳng dán trên mặt đất | Lòng sông thấp hơn mặt đất, có hai bờ sẫm, rộng dần khi gần camera, uốn khúc |
| Sông gặp vách / lớp đá tiền cảnh | Nước chạy thẳng vào tường đá rồi biến mất | Vòng quanh chân vách, đổ thác từ trên xuống, chảy vào hồ hoặc ra mép khung. Luôn có lối ra |
| Sông và hồ | Khác màu, khác cao độ, không nối | Cùng tông, sông đổ vào hồ, hồ là điểm thấp nhất |
| Đường mòn cạnh sông | Cùng dạng dải, người xem nhầm sông là đường | Đường màu đất sáng có dấu chân; sông xanh có gợn và bờ |
| Đổi góc máy | Sông nhảy vị trí, vách che sai | Đặt sông, bờ, vách trong cùng hệ tọa độ thế giới rồi mới chiếu camera; vách che đúng đoạn sông phía sau |

## 3. Địa chất, vách núi, kiến tạo

Trình tự bắt buộc cho "bùn → đá → bị ép → vách dựng":

1. **Lắng đọng:** các lớp hiện lần lượt từ dưới lên; dấu chân in vào lớp trên cùng khi còn mềm (lõm, có bóng).
2. **Hóa đá:** màu chuyển từ nâu bùn sang màu đá, thêm vân nứt mảnh, kèm bộ đếm "hàng triệu năm".
3. **Bị ép:** mũi tên lực đẩy vào hai bên; khối **uốn cong liên tục** (nếp lồi) và **nâng lên từ dưới đất**; đất xung quanh nứt, nâng gờ, vụn rơi. Cấm xoay cả tấm phẳng quanh một cạnh như mở nắp.
4. **Dựng đứng:** chân khối **neo trong đất** (có đất/vụn phủ chân), không hở đáy. Độ dày giữ nguyên, không mỏng dần thành tấm bìa.
5. **Liên tục:** vách cuối phải trùng vách đã thấy ở đầu tập (hình, màu, vị trí dấu chân) để người xem nhận ra "chính là bức tường đó". Dấu chân bám tọa độ lớp trầm tích xuyên suốt.
6. **Camera và phản ứng:** lùi máy 10–20% hoặc rung 2–4 px; Cục Lạ lùi lại hoặc ngước nhìn để tăng cảm giác quy mô.

| Hiện tượng khác | Đúng |
|---|---|
| Núi lửa | Rung đất trước, khói trước lửa, dung nham chảy xuống dốc, nguội dần đỏ → đen |
| Động đất | Mặt đất nứt theo đường gãy, hai bên lệch nhau; vật trên mặt rung theo, không chỉ rung camera |
| Xói mòn | Chậm, có tác nhân nước/gió, vụn trôi theo hướng chảy |
| Mực nước dâng/băng tan | Nước dâng phẳng theo phương ngang, ngập từ thấp lên cao |
| Thiên thạch rơi | Vệt sáng từ trên cao, va chạm có sóng xung kích và bụi trước khi thấy hố |

## 4. Cục Lạ: cơ thể và trang phục

| Tình huống | Sai | Đúng |
|---|---|---|
| Đi bộ | Thân trượt ngang; quần là một khối đứng yên trong khi chân chạy bên dưới | Chân và ống quần dùng chung khớp hông–gối–cổ chân; mỗi gấu bám xương cẳng chân tương ứng; vải phủ mép giày; nếp nhăn ở gối khi gập |
| Chu kỳ bước | Chỉ đung đưa chân | Đủ contact → down → passing → up; thân nhấp nhô 4–8 px; bàn chân chịu lực khóa vào nền tới lúc nhấc gót |
| Đổi bên / quay người | Lật ngang tức thì | 1–2 khung 3/4 hoặc che bằng động tác; kiểm tra không tách gấu, trượt giày, xuyên thân |
| Dừng | Khựng | Ease-out 3–5 khung; khăn đỏ, kính đi tiếp chút rồi dừng |
| Cúi nhìn | Chỉ nghiêng đầu | Gập gối + lưng, quần nhăn ở gối |
| Chỉ tay | Vẫy suốt cảnh | Chỉ một lần đúng từ khóa, giữ pose, hạ tay |
| Bóng đổ | Thiếu hoặc lệch | Elip dưới chân, co giãn theo bước, mờ đi khi nhảy |

Phụ kiện là con của bộ phận gần nhất, trễ 1–3 khung. Khi sửa rig cũ, so `shoes` (geo38/road35) với `avatar.pants`.

## 5. Khủng long và động vật

- Dáng đi đúng loài (cổ dài đi 4 chân theo cặp chéo); đuôi đong đưa theo quán tính, cổ lắc ngược pha.
- Dấu chân xuất hiện **đúng vị trí và đúng lúc bàn chân nhấc lên**, đúng hình chân trước/chân sau như infographic.
- Không rải dấu chân trước khi con vật đi tới.
- Đàn lệch pha bước, không đi đồng bộ như robot.
- Khủng long nặng: chân lún, bùn bắn, mặt đất rung nhẹ khi gần camera.

## 6. Vật lý chung, tỉ lệ, ánh sáng

- Vật rơi nhanh dần, chạm đất có nảy/bụi; vật nặng nảy ít.
- Không vật nào lơ lửng nếu không bay, treo hoặc nổi.
- Tỉ lệ: khủng long cổ dài to hơn Cục Lạ nhiều lần; nếu trông ngang nhau thì đặt khủng long xa hẳn (nhỏ, mờ hơn).
- Mặt trời ở đâu thì vùng sáng và bóng theo hướng đó, nhất quán giữa các cảnh.
- Nhãn chú thích bám theo vật khi vật di chuyển/xoay; mũi tên chỉ đúng điểm.

## 7. Chuyển cảnh và camera

- Quay về quá khứ: hiệu ứng thời gian (đồng hồ quay ngược, nhà/cây mờ dần), không cắt cứng.
- Giữ hướng nhìn qua cut (quy tắc 180°).
- Vật mới xuất hiện có lý do: mọc lên, trượt vào, mở ra; không bật ra giữa không trung.

## 8. Khai báo trong storyboard

Mỗi cảnh (`beats[]` hoặc `scenes[]`) nhắc tới nước, bùn, sông, hồ, vách, núi, nâng/ép địa tầng, hoặc có nhân vật di chuyển phải có khối `contact`:

```json
"contact": {
  "actors": [
    {"name": "cucla", "surface": "ground", "action": "point", "rig": "shared_leg_joints"},
    {"name": "sauropod", "surface": "mud_shore", "action": "walk", "footprints": true}
  ],
  "water": [{"type": "lake", "sunken": true, "banks": true, "exit": "lake"}],
  "uplift": {"anchored_base": true, "continuous_bend": true, "keeps_thickness": true,
             "time_marker": true, "matches_beat": 3}
}
```

- `surface`: `ground, rock, mud_shore, sand, shallow_water, deep_water, air, indoor, vehicle`
- `action` trên nước: nông → `wade, swim, boat, jump_stones, stand_shore`; sâu → `swim, boat`
- `water[].type`: `river, stream, lake, sea, waterfall`; `exit`: `frame_edge, lake, sea, waterfall`
- `rig` khi Cục Lạ di chuyển: `shared_leg_joints`
- Cảnh có lý do riêng ghi `"contact": {"exempt": "lý do"}`.

`engine/motion_lint.py` tự dò từ khóa trong `spoken`/`narration`/`caption`/`copy`; cảnh có từ khóa mà thiếu `contact` sẽ bị HOLD.

## 9. QC trên MP4 (không ghi PASS nếu chưa xem)

Xem tốc độ thật, rồi từng khung quanh chạm đất, nhấc chân, giao mép nước, chuyển cảnh, và ở 0,25× cho đoạn Cục Lạ đi:

- [ ] Không ai đi trên mặt nước như đường khô.
- [ ] Sông có bờ, chảy xuống thấp, có lối ra, che/được che đúng lớp.
- [ ] Vách nâng từ đất, chân neo, uốn liên tục, không mỏng dần, trùng vách đầu tập.
- [ ] Ống quần và giày theo chân, không tách gấu, không trượt.
- [ ] Dấu chân đúng lúc, đúng chỗ.
- [ ] Bóng và hướng sáng nhất quán; không vật lơ lửng.

## 10. Nhật ký lỗi (thêm dòng sau mỗi tập)

| Ngày | Tập | Lỗi | Mục |
|---|---|---|---|
| 2026-12-13 | V40 vach_da | Vách dựng như tấm ván xoay quanh cạnh, mỏng dần | 3 |
| 2026-12-13 | V40 vach_da | Khủng long đi trên mặt hồ | 1, 5 |
| 2026-12-13 | V40 vach_da | Cục Lạ đi trên nước như đường | 1 |
| 2026-12-13 | V40 vach_da | Sông dán trên đất, đâm vào lớp đá tiền cảnh | 2 |
| 2026-12-13 | V40 vach_da | Ống quần không theo chân | 4 |

## 11. Bộ vẽ V41 (đã cài vào code)

Nằm trong `studio/v8/` trên main, xem `studio/v8/V41.md`. Luồng làm tập: [START_HERE.md](../START_HERE.md).

- `"logic41": true` trong story: sông lún có bờ + đá kê (Cục Lạ nhảy qua), khủng long trên bùn ven hồ với dấu chân sau lưng, vách uốn và trồi từ đất kèm đồng hồ cát rồi hòa vào vách đầu tập.
- Ống quần luôn theo giày (mọi tập).
- `"pose41": "<tên>"` trên beat hoặc `"cast41": "auto"`: 15 tư thế mới — quay cả thân (`turn_back`, `turn_front`, `look_back`), gag (`pants_drop`, `butt_wiggle`, `slip_fall`, `shiver`, `facepalm`), đạo cụ nhắm theo mục tiêu (`magnify`, `flashlight`, `shovel`, `tape`, `camera`, `pickaxe`, `map`).
- Mỗi tập nên dùng ≥ 6 tư thế khác nhau, không lặp một tư thế quá 2 beat liền; gag dài ≥ 4 giây (`pants_drop` cần beat ≥ 5 giây).
