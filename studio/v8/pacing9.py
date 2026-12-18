"""Oxygen editorial map for board.py. Ticks are frames at 30fps, not ASR stamps."""

import json, bisect
import board as b, comedy, avatar, earth, fuel9
from ink import *

WIPES = {2, 4, 6, 8}
# Information beats and object continuity anchors are authored separately from cuts.
MARKS = [
    (0, "hook", "Nến đang cháy"),
    (0.4, "hook", "Giả định năm giây"),
    (1.6, "reaction", "Nhắm mắt ước"),
    (3.7, "context", "Bánh sinh nhật"),
    (6, "context", "Oxy tự do trong khí quyển"),
    (7.3, "mechanism", "Lửa yếu đi"),
    (8.6, "effect", "Khói trên bấc"),
    (10.1, "reaction", "Giật mình"),
    (12, "context", "Buồng đốt"),
    (13.3, "mechanism", "Mất lửa"),
    (15, "contrast", "Kim xăng ở F"),
    (18, "context", "Áp suất ban đầu"),
    (19.1, "mechanism", "Kim giảm"),
    (20.067, "evidence", "Còn 79%, giảm khoảng 21%"),
    (22.4, "effect", "Chênh áp ở tai"),
    (25, "question", "Phổi"),
    (26.1, "mechanism", "Hít vào"),
    (29.3, "contrast", "Đổi chiều dòng khí"),
    (32, "question", "Oxy trong cơ thể"),
    (33, "evidence", "Hồng cầu di chuyển"),
    (35.8, "mechanism", "Theo dấu một hồng cầu"),
    (39, "question", "Bầu trời"),
    (40, "mechanism", "Tia tới"),
    (41.2, "evidence", "Tia xanh tán xạ"),
    (45, "question", "Ly nước"),
    (46.1, "reveal", "Phóng to phân tử"),
    (48.3, "mechanism", "Hai liên kết trong nước"),
    (51, "context", "Hết năm giây"),
    (52.1, "effect", "Oxy trở lại"),
    (54.7, "callback", "Nhớ tới nến"),
    (58, "contrast", "Ngọn nến vẫn tắt"),
    (60.2, "mechanism", "Bấc đã nguội"),
    (63, "action", "Đưa diêm tới"),
    (64.2, "action", "Mồi lửa"),
    (65.1, "effect", "Lửa cháy lại"),
    (67.4, "action", "Thổi nến"),
    (67.933, "payoff", "Thắp hai lần"),
    (68.2, "reaction", "Liếc sang bên"),
]
LEADS = [
    (48, 111, "wish", "ĐANG NHẮM", "MẮT ƯỚC…"),
    (303, 360, "shock", "ỦA?", "AI THỔI?"),
    (1641, 1740, "idea", "KHOAN…", "CÒN NẾN?"),
    (2038, 2100, "side", "THẮP HAI LẦN", "THỔI MỘT LẦN!"),
]


def is_lead(i, t):
    n = round((b.CUTS[i] + t) * 30)
    return next((a for a in LEADS if a[0] <= n < a[1]), None)


def lead(c, fmt, i, t, actor=None):
    w, h = b.FORMATS[fmt]
    short = w < h
    start, _, mode, s1, s2 = is_lead(i, t)
    u = (b.CUTS[i] + t) - start / 30
    cx, cy = (509, 1033) if short else (1375, 587)
    b.world.draw(c, i, t, w, h, cx, cy)
    boxes = b.header(c, w, h, i)
    tx, ty = (503, 369) if short else (110, 425)
    z = 101 if short else 110
    boxes["title"] = label(c, s1, tx, ty, z, W, "black", 783, "m" if short else "l", 4)
    _, bw, bh, _ = mask(s2, z, "black", 742)
    x = round(tx - bw / 2 - 23) if short else tx
    y = ty + 160 if short else ty + 174
    top = round(y - bh / 2) - 16
    rect(c, x + 8, top + 8, bw + 46, bh + 32, N, 0.94)
    rect(c, x, top, bw + 46, bh + 32, Y)
    label(c, s2, x + 23, y, z, N, "black", 742)
    boxes["punch"] = [x, top, x + bw + 54, top + bh + 40]
    size = 814 if short else 860
    xx, yy = cx - size // 2, cy - size // 2
    boxes["mascot"] = [xx, yy, xx + size, yy + size]
    c.save()
    c.translate(xx, yy)
    c.scale(size / 480, size / 480)
    c.save()
    c.translate(229, 436)
    c.scale(1, 0.09)
    dot(c, 0, 0, 136, N, 0.6)
    c.restore()
    if actor is not None:
        if actor(c, mode, u) not in (1, 2):
            raise ValueError("missing grip")
    elif mode == "wish":
        c.save()
        c.translate(51, 27)
        c.set_line_cap(1)
        c.set_line_join(1)
        k = smooth((u - 0.23) / 0.32) - smooth((u - 1.79) / 0.23)
        grip = 4 * math.sin(u * 5)
        l, r = (96, 267 + grip), (256, 269 - grip)
        avatar.ribbon(c, u, k)
        comedy.feet(c, u)
        avatar.torso(c)
        avatar.arm(c, (135, 224), (75, 235), l)
        avatar.arm(c, (211, 223), (274, 232), r)
        avatar.pants(c, l, r, 0, u)
        avatar.grip(c, l, 1)
        avatar.grip(c, r, -1)
        c.translate(48, 13 + 9 * k)
        avatar.head(c, u, 1, 0, 0.04 + 0.13 * k, 12, 3, 1 - 0.986 * k, 0.56)
        c.restore()
        for j in range(3):
            size0 = (0.6 + 0.4 * math.sin(u * 6 + j * 2)) * k
            b.world.star(c, 365 + 23 * j, 75 + 29 * j, 20 * size0, Y)
    else:
        comedy.draw(c, mode, u + {"shock": 0.49, "side": 0.48, "idea": 0}[mode])
    c.restore()
    return boxes


def host(c, x, y, sz, i, t):
    # Two degrees of scale in the cut, one actor. Keep the V8.1 working poses.
    if i == 3 and t >= 4.4:
        c.save()
        c.translate(x, y)
        c.scale(sz / 480, sz / 480)
        comedy.draw(c, "shock", t - 4.4 + 0.53)
        c.restore()
        return
    return avatar.draw(c, x, y, sz, i, t)


def subject(c, i, t):
    c.save()
    c.set_line_cap(1)
    c.set_line_join(1)
    if i == 2 and t >= 3:
        fuel9.draw(c, t - 3)
    elif i == 4:
        b.biology.lungs(c, t, start=1.10)
    elif i == 5:
        b.biology.blood(c, t, highlight=True)
    elif i == 6:
        b.physics.scatter(c, i, t, staged=True)
    elif i == 7:
        b.biology.water(c, t, start=1.10, emphasis=True)
    elif i == 8:
        earth.draw(c, i, t, staged=True)
    else:
        c.set_line_cap(0)
        c.set_line_join(0)
        b.hero(c, i, t)
    c.restore()


def words(i, t):
    n = round(t * 30)
    if i == 0:
        if n < 48:
            return ("MẤT OXY", "5 GIÂY?", "Nến có", "tự tắt?")
        return ("CHƯA KỊP", "THỔI NẾN…", "Đúng lúc đó, oxy", "trong không khí…")
    if i == 1:
        if n < 78:
            return (
                "BIẾN MẤT",
                "TRONG 5 GIÂY",
                "Giả sử chỉ mất oxy",
                "tự do trong khí quyển.",
            )
        return ("PHỤT!", "NẾN TẮT", "Chưa ai", "thổi cả!")
    if i == 2:
        if n < 39:
            return ("ĐỘNG CƠ", "XĂNG", "Xăng cần oxy", "để cháy.")
        if n < 90:
            return ("ĐỘNG CƠ", "MẤT LỰC", "Xăng cần oxy", "để cháy.")
        return ("BÌNH XĂNG", "VẪN ĐẦY!", "Vấn đề nằm ở oxy,", "đâu phải ở xăng!")
    if i == 3:
        return (
            "ÁP SUẤT",
            "KHÔNG KHÍ" if n < 62 else "GIẢM ≈ 21%",
            *(
                ("Khí khô, nhiệt độ", "và thể tích chưa đổi.")
                if n < 132
                else ("Áp suất giảm đột ngột,", "tai có thể bị ù.")
            ),
        )
    if i == 4:
        if n < 129:
            return (
                "PHỔI VẪN",
                "NỞ RA?",
                "Bạn vẫn hít vào được",
                "vì còn những khí khác.",
            )
        return ("NHƯNG…", "KHÔNG CÓ OXY", "Hơi vừa hít vào", "không mang thêm oxy.")
    if i == 5:
        if n < 114:
            return ("OXY CÒN", "Ở ĐÂU?", "Trong máu vẫn còn", "oxy từ trước.")
        return ("NGAY TRONG", "HỒNG CẦU", "Hồng cầu vẫn chở", "lượng oxy đã nhận.")
    if i == 6:
        if n < 66:
            return ("VÌ SAO TRỜI", "VẪN XANH?", "Trong khí quyển", "vẫn còn nitơ.")
        return (
            "NITƠ VẪN",
            "TÁN XẠ ÁNH SÁNG",
            "Ánh sáng xanh bị tán xạ",
            "mạnh hơn ánh sáng đỏ.",
        )
    if i == 7:
        if n < 99:
            return ("CÒN LY", "NƯỚC NÀY?", "Mỗi phân tử nước", "cũng có oxy mà!")
        return ("NƯỚC VẪN", "CÒN NGUYÊN", "Oxy trong nước đã", "liên kết với hiđrô.")
    if i == 8:
        return ("HẾT 5 GIÂY", "OXY TRỞ LẠI", "Lúc này, bạn lại", "hít được oxy.")
    if i == 9:
        if n < 66:
            return ("CÓ OXY,", "NẾN VẪN TẮT", "Sao lửa không", "tự cháy lại?")
        return ("BẤC ĐÃ", "NGUỘI", "Có oxy thôi chưa đủ.", "Phải mồi lửa lại.")
    if i == 10:
        if n < 63:
            return ("CHÂM LẠI", "NGỌN NẾN", "Lần thứ hai", "thắp nến sinh nhật…")
        return ("GIỜ THÌ…", "THỔI NÀO!", "Ước xong rồi.", "Tới lượt mình thổi!")
    raise ValueError(i)
