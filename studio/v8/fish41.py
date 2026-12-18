"""V41 · Cá thòi lòi 2D (Periophthalmodon/Periophthalmus) cùng nét V38.

Hệ tọa độ cá: hướng sang phải, gốc (0, 0) là điểm chạm đất dưới gốc vây ngực,
thân dài ~300 đơn vị. Mọi chuyển động là tham số, không có ảnh tạo sẵn.

State (dict, mọi khóa tùy chọn):
  tilt     xoay cả thân (rad, âm = ngóc đầu)        cheek  0..1 má phồng
  pect     pha vây ngực 0..1 (chống nạng)           blink  0..1 rụt mắt vào hốc
  flare    0..1 dựng vây lưng                        gaze   -1..1 con ngươi
  bubble   0..1 bọt khí ở miệng                      sucker 0..1 hiện giác hút vây bụng
  tail     -1..1 vẫy đuôi                            open   0..1 há miệng
  gill     0..1 nắp mang mở                          wet    0..1 vệt nhớt bóng
"""

from math import sin, cos, pi
from ink import line, dot, poly, src

D = "102639"
BODY, BELLY, DARK, LIT = "7D7A52", "CFC79B", "4A4934", "A8A577"
FIN, FIN_EDGE, SPOT, SPECK = "34445A", "F4F1E2", "4CC9FF", "EDF2E4"


def _path(c, pts, fill, edge=D, width=5, alpha=1.0):
    c.new_path()
    for p in pts:
        if len(p) == 2:
            c.line_to(*p)
        else:
            c.curve_to(*p)
    c.close_path()
    src(c, fill, alpha)
    if edge:
        c.fill_preserve()
        src(c, edge, alpha)
        c.set_line_width(width)
        c.stroke()
    else:
        c.fill()


def _ellipse(c, x, y, rx, ry, fill, edge=None, width=4, alpha=1.0, angle=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(rx, ry)
    c.new_path()
    c.arc(0, 0, 1, 0, 2 * pi)
    c.restore()
    src(c, fill, alpha)
    if edge:
        c.fill_preserve()
        src(c, edge, alpha)
        c.set_line_width(width)
        c.stroke()
    else:
        c.fill()


def _pectoral(c, x, y, phase, scale=1.0):
    """Vây ngực có 'khuỷu': cuống cơ chắc + quạt vây xòe chống xuống đất."""
    swing = sin(2 * pi * phase)
    plant = max(0.0, -cos(2 * pi * phase))
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    c.rotate(0.3 - 0.45 * swing)
    _path(c, [(-10, -6), (16, -10), (30, 4), (26, 14), (-6, 12)], BODY, D, 4)
    c.translate(26, 6)
    c.rotate(0.35 + 0.4 * plant)
    _path(c, [(0, -10), (28, -24, 54, -14, 58, 2), (52, 20, 24, 26, 0, 12)], FIN, D, 4)
    for k in (-8, 0, 8, 16):
        line(c, [(6, k * 0.4), (50, k * 1.1 - 2)], "56677E", 2)
    line(c, [(56, -4), (52, 16)], FIN_EDGE, 3)
    c.restore()


def draw(c, x, y, size, t, state=None, facing=1):
    """Vẽ một con cá thòi lòi. size: chiều dài thân (px)."""
    s = dict(state or {})
    k = size / 300.0
    tilt = s.get("tilt", -0.12)
    pect = s.get("pect", 0.0)
    cheek = s.get("cheek", 0.0) + 0.06 * sin(t * 3.1)  # má luôn phập phồng nhẹ
    blink = s.get("blink", 0.0)
    flare = s.get("flare", 0.0)
    bubble = s.get("bubble", 0.0)
    sucker = s.get("sucker", 0.0)
    tail = s.get("tail", 0.0) + 0.12 * sin(t * 2.3)
    gaze = s.get("gaze", 0.3)
    opening = s.get("open", 0.0)
    gill = s.get("gill", 0.0)
    c.save()
    c.translate(x, y)
    c.scale(facing * k, k)
    if s.get("shadow", True):
        _ellipse(c, -20, 4, 140, 12, "0E1A1F", alpha=0.22)
    c.rotate(tilt)
    c.translate(0, -24)  # thân được hai vây ngực chống lên khỏi bùn
    # Đuôi (quạt tròn), vẫy quanh cuống đuôi.
    c.save()
    c.translate(-150, -24)
    c.rotate(0.25 * tail)
    _path(c, [(4, -12), (-30, -46, -66, -40, -74, -10), (-80, 14, -54, 34, -22, 26), (4, 12)], FIN, D, 5)
    for a in (-0.5, -0.2, 0.1, 0.4):
        line(c, [(-4, 0), (-66 * cos(a), -66 * sin(a))], "56677E", 2.5)
    line(c, [(-72, -12), (-70, 14)], FIN_EDGE, 3)
    c.restore()
    # Vây lưng thứ hai (dài, thấp).
    _path(c, [(-64, -50), (-90, -66 - 6 * flare), (-140, -50 - 6 * flare), (-148, -34), (-60, -44)], FIN, D, 4)
    # Vây ngực phía xa (sau thân).
    _pectoral(c, 18, -16, (pect + 0.5) % 1, 1.05)
    # Thân.
    _path(
        c,
        [
            (110, -30),
            (110, -66, 88, -84, 56, -84),
            (20, -84, -30, -62, -80, -48),
            (-120, -42, -146, -36, -152, -30),
            (-154, -18),
            (-120, -10, -60, -4, -10, -4),
            (40, -2, 92, -2, 106, -16),
        ],
        BODY,
        D,
        6,
    )
    # Bụng sáng, vệt tối dọc sườn, đốm xanh và chấm trắng.
    _path(c, [(96, -16), (60, -6, 0, -6, -60, -8), (-120, -14, -146, -20, -150, -24), (-100, -20, -40, -16, 20, -14), (70, -14)], BELLY, None)
    _path(c, [(30, -46), (-20, -44, -80, -36, -146, -30), (-146, -26), (-80, -30, -20, -36, 30, -38)], DARK, None, alpha=0.55)
    for i, (sx, sy) in enumerate([(-20, -52), (-52, -46), (-84, -40), (-116, -34), (4, -56), (-38, -30), (-70, -26)]):
        dot(c, sx, sy, 3.6 if i % 2 else 2.8, SPOT if i < 4 else SPECK)
    # Vệt nhớt bóng (da ẩm).
    wet = s.get("wet", 0.6)
    line(c, [(70, -74), (20, -72), (-30, -58)], "E9F4E2", 4, 0.5 * wet)
    # Má phồng (khoang mang).
    r = 37 * (1 + 0.42 * cheek)
    _ellipse(c, 60, -34, r, r * 0.8, LIT, D, 4)
    _ellipse(c, 54, -42, r * 0.55, r * 0.33, "C4C291", None, alpha=0.8)
    # Nắp mang (mở ra khi minh họa).
    if gill > 0:
        c.save()
        c.translate(28, -34)
        c.rotate(-0.6 * gill)
        _path(c, [(0, -26), (8, 0), (0, 26), (-8, 0)], DARK, D, 3)
        c.restore()
    line(c, [(30, -64), (22, -34), (30, -6)], DARK, 3, 0.8)
    # Miệng rộng.
    mo = 10 * opening
    _path(c, [(110, -30), (98, -24 - mo * 0.2), (78, -20), (98, -16 + mo), (108, -22)], "2A2620", D, 3)
    if opening < 0.2:
        line(c, [(110, -28), (78, -20)], D, 4)
    # Bọt khí ngậm ở miệng.
    if bubble > 0:
        _ellipse(c, 120, -26, 16 * bubble, 14 * bubble, "DDF3FA", D, 3, alpha=0.85)
        dot(c, 115, -31, 4 * bubble, "FFFFFF")
    # Vây lưng thứ nhất (cánh buồm), dựng khi khoe/giật mình.
    h = 34 + 42 * flare
    _path(c, [(-4, -70), (-12, -70 - h), (-40, -64 - h * 0.9), (-62, -54), (-40, -60)], FIN, D, 4)
    line(c, [(-12, -70 - h), (-40, -64 - h * 0.9)], FIN_EDGE, 4)
    for j in range(4):
        line(c, [(-8 - 12 * j, -66), (-12 - 10 * j, -66 - h * (0.9 - 0.12 * j))], "56677E", 2)
    # Mắt lồi trên đỉnh đầu, sát nhau. Rụt xuống hốc khi chớp.
    for ex, ey, rr, far in ((54, -94, 16, True), (76, -92, 19, False)):
        dy = 15 * blink
        _ellipse(c, ex, ey + 6, rr + 4, 8, BODY, D, 3)  # hốc/"chén da"
        c.save()
        c.rectangle(ex - 30, ey - 40, 60, 40 + 6)  # phần mắt thò trên hốc
        c.clip()
        _ellipse(c, ex, ey + dy, rr, rr * (1 - 0.35 * blink), "F7F4E8", D, 3)
        if blink < 0.85:
            _ellipse(c, ex + 4 * gaze, ey + dy, rr * 0.55, rr * 0.6 * (1 - 0.4 * blink), "1B2230")
            dot(c, ex + 4 * gaze - 3, ey + dy - 4, 2.6, "FFFFFF")
        c.restore()
        _path(c, [(ex - rr - 6, ey + 6), (ex, ey + 12), (ex + rr + 6, ey + 6), (ex + rr + 2, ey + 9), (ex - rr - 2, ey + 9)], BODY, None)
    # Vây ngực phía gần.
    _pectoral(c, 26, -12, pect, 1.3)
    # Giác hút vây bụng (khi bám rễ dựng đứng).
    if sucker > 0:
        _ellipse(c, 6, -2, 22 * sucker, 9 * sucker, "8E8A63", D, 3)
        for j in range(5):
            line(c, [(6, -2), (6 + 20 * sucker * cos(j * 0.6 - 1.2), -2 + 8 * sucker * sin(j * 0.6 - 1.2))], DARK, 1.5)
    c.restore()


def ordinary(c, x, y, size, t, gasp=1.0, facing=1):
    """Một con cá 'bình thường' nằm trên cạn: mang phập phồng, giãy, há miệng."""
    k = size / 240.0
    c.save()
    c.translate(x, y)
    c.scale(facing * k, k)
    flop = 0.14 * sin(t * 9) * gasp
    c.rotate(flop)
    _ellipse(c, 0, 6, 120, 10, "0E1A1F", alpha=0.2)
    _path(c, [(-110, -22), (-150, -56), (-150, 12), (-110, -14)], "9FB6C8", D, 4)
    _path(c, [(100, -26), (60, -64, -60, -64, -112, -20), (-60, 14, 60, 12, 100, -26)], "C7D6E2", D, 5)
    _path(c, [(-20, -58), (-44, -84), (-70, -50)], "9FB6C8", D, 4)
    op = 0.5 + 0.5 * sin(t * 12)
    c.save()
    c.translate(52, -28)
    c.rotate(-0.5 * op * gasp)
    _path(c, [(0, -22), (10, 0), (0, 22), (-6, 0)], "8FA6BA", D, 3)
    c.restore()
    dot(c, 74, -38, 9, "FFFFFF")
    dot(c, 76, -38, 4.5, "1B2230")
    mo = 8 * op * gasp
    _path(c, [(100, -26), (90, -26 - mo), (84, -26), (90, -26 + mo)], "2A2620", D, 3)
    c.restore()


def egg(c, x, y, r=7, hatch=0.0):
    if hatch < 0.5:
        _ellipse(c, x, y, r, r * 1.25, "F6EBC8", D, 2)
        dot(c, x + 1, y + 2, r * 0.35, "C9A36A")
    else:
        q = (hatch - 0.5) * 2
        c.save()
        c.translate(x + 10 * q, y + 30 * q)
        _path(c, [(-8, 0), (0, -4), (10, 0), (0, 4)], "C9D8C2", D, 1.5)
        dot(c, 6, -1, 1.6, "1B2230")
        c.restore()
