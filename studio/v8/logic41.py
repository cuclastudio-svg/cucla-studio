"""V41 · Bối cảnh đúng logic vật lý (design/MOTION_CASES.md).

- river(): lòng sông thấp hơn mặt đất, có bờ, dòng chảy có hướng, đá kê để băng qua,
  đi ra khỏi khung sau lớp đá tiền cảnh thay vì đâm vào nó.
- mud_shore(): dải bùn ướt ven hồ — khủng long đi ở đây, không đi trên mặt nước.
- trail(): dấu chân chỉ in sau khi con vật đã đi qua.
- uplift(): lớp trầm tích bị ép, uốn cong liên tục, mọc lên từ đất (chân neo, dày không đổi),
  thay cho kiểu xoay tấm phẳng quanh một cạnh.
- time_marker(): ký hiệu thời gian địa chất, không bịa con số.
"""

from math import sin, cos, pi, atan2, hypot
import cairocffi as ca
from ink import line, dot, poly, rect, label, src, W, Y

D = "102639"  # cùng màu viền với road35.D


def smooth(v):
    v = 0.0 if v < 0 else 1.0 if v > 1 else v
    return v * v * (3 - 2 * v)


def lerp(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _fill(c, pts, col, a=1.0, edge=None, width=4):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path()
    src(c, col, a)
    if edge:
        c.fill_preserve()
        src(c, edge)
        c.set_line_width(width)
        c.stroke()
    else:
        c.fill()


# ------------------------------------------------------------------ sông

RIVER = dict(far=((763, 1069), (877, 1069)), near=((861, 1990), (1395, 1990)))
CROSS_Y = 1299  # cao độ bàn chân Cục Lạ khi đi qua


def river_edges(y, river=RIVER):
    (fl, fr), (nl, nr) = river["far"], river["near"]
    k = (y - fl[1]) / (nl[1] - fl[1])
    return lerp(fl, nl, k)[0], lerp(fr, nr, k)[0]


def stones(river=RIVER, n=4, y=CROSS_Y):
    left, right = river_edges(y, river)
    step = (right - left) / n
    return [(left + step * (j + 0.5), y + 6 * sin(j * 2.1)) for j in range(n)], left, right


def river(c, t, river=RIVER, flow=-1):
    """flow=-1: nước chảy về phía hồ (lên trên màn hình) — hồ là chỗ thấp nhất."""
    (fl, fr), (nl, nr) = river["far"], river["near"]
    bank = 22
    # Bờ đất ướt rộng hơn lòng sông, phía trái (khuất sáng) tối hơn: lòng sông lún xuống.
    _fill(c, [(fl[0] - 10, fl[1]), (fr[0] + 10, fr[1]), (nr[0] + bank * 3, nr[1]), (nl[0] - bank * 3, nl[1])], "7A4E35")
    _fill(c, [(fl[0] - 4, fl[1]), (fl[0] + 8, fl[1]), (nl[0] + 30, nl[1]), (nl[0] - bank * 2, nl[1])], "5A3A2A")
    water = [(fl[0] + 6, fl[1] + 4), (fr[0] - 4, fr[1] + 4), (nr[0] - 10, nr[1]), (nl[0] + 24, nl[1])]
    _fill(c, water, "3F93A8")
    # Mép nước sáng ở bờ đối diện, vệt sẫm dưới bờ gần (độ sâu).
    line(c, [water[1], water[2]], "A9E3EC", 5, 0.8)
    line(c, [(water[0][0] + 4, water[0][1] + 6), (water[3][0] + 14, water[3][1])], "2B6F82", 10, 0.9)
    # Vệt dòng chảy trôi đều về phía hồ.
    c.save()
    c.new_path()
    for p in water:
        c.line_to(*p)
    c.close_path()
    c.clip()
    for j in range(22):
        q = ((j * 0.137 + flow * -0.22 * t) % 1.0)
        y = fl[1] + (nl[1] - fl[1]) * (1 - q if flow < 0 else q)
        left, right = river_edges(y, river)
        x = left + (right - left) * (0.2 + 0.6 * ((j * 0.61) % 1))
        ln = 18 + 40 * (y - fl[1]) / (nl[1] - fl[1])
        line(c, [(x, y), (x - 0.18 * ln, y - ln)], "8FD3DD", 4, 0.75)
    c.restore()


def crossing(c, t, river=RIVER):
    """Đá kê ngang dòng tại cao độ chân nhân vật, có gợn nước quanh mỗi viên."""
    pts, _, _ = stones(river)
    for j, (x, y) in enumerate(pts):
        for r in (1.0, 1.35):
            c.save()
            c.translate(x, y + 6)
            c.scale(1, 0.32)
            q = (t * 0.8 + j * 0.3 + r) % 1
            c.arc(0, 0, 44 * r * (0.9 + 0.2 * q), 0, 2 * pi)
            c.restore()
            src(c, "CFEFF4", 0.55 * (1 - q))
            c.set_line_width(3)
            c.stroke()
        _fill(c, [(x - 44, y + 4), (x - 30, y - 12), (x + 26, y - 14), (x + 44, y + 2), (x + 28, y + 14), (x - 30, y + 14)], "7C7068", 1, D, 4)
        _fill(c, [(x - 28, y - 9), (x + 20, y - 11), (x + 30, y - 2), (x - 32, y)], "A79A8F")


def hop(world_x, river=RIVER):
    """Độ nảy (px) khi băng qua sông bằng đá kê; 0 trên bờ. Chạm đất đúng tâm viên đá."""
    pts, left, right = stones(river)
    if not left - 50 < world_x < right + 50:
        return 0.0, None
    xs = [left - 50] + [p[0] for p in pts] + [right + 50]
    for a0, a1 in zip(xs, xs[1:]):
        if a0 <= world_x <= a1:
            q = (world_x - a0) / (a1 - a0)
            return 46 * sin(pi * q), q
    return 0.0, None


BASALT = [(j * 95 - 45, 1650 + 93 * sin(j * 4)) for j in range(13)]


def basalt(c):
    """Lớp cột đá tiền cảnh (giống geo38.terrain) vẽ lại SAU sông: sông chảy khuất sau đá."""
    from road35 import facet

    for x, y in BASALT:
        facet(c, [(x - 100, 1980), (x - 70, y + 64), (x + 12, y), (x + 95, y + 31), (x + 144, 1980)], "574841")
        poly(c, [(x - 69, y + 69), (x + 12, y + 4), (x + 84, y + 35), (x + 12, y + 70)], "92755A")


# ------------------------------------------------------------------ hồ & bùn

SHORE = [(-160, 1070), (240, 1050), (641, 1100), (1160, 1033)]


def shore_y(x):
    for (x0, y0), (x1, y1) in zip(SHORE, SHORE[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return SHORE[-1][1]


def mud_shore(c, t):
    """Dải bùn ướt sẫm, bóng nước, vài vũng nhỏ — nơi khủng long thật sự để lại dấu chân."""
    top = [(x, shore_y(x) - 2) for x in range(-160, 1181, 40)]
    bot = [(x, shore_y(x) + 150 + 12 * sin(x * 0.02)) for x in range(1180, -161, -40)]
    _fill(c, top + bot, "8A5A3F")
    for j in range(9):
        x = 40 + j * 130
        y = shore_y(x) + 40 + 30 * sin(j * 1.7)
        c.save()
        c.translate(x, y)
        c.scale(1, 0.28)
        dot(c, 0, 0, 34 + 10 * (j % 3), "5D8E9A", 0.55)
        c.restore()
        line(c, [(x - 20, y - 3), (x + 6, y - 5)], "D7F1F5", 3, 0.6)
    # Gợn ở mép nước.
    for j in range(12):
        x = (j * 101 + 40 * t) % 1320 - 140
        y = shore_y(x) - 6
        line(c, [(x, y), (x + 50, y - 2)], "CFEFF4", 3, 0.7)


def trail(c, x_from, x_now, y, scale, step=74, angle=-pi / 2, phase=0.0):
    """Dấu chân chỉ có ở đoạn con vật đã đi qua (đi sang trái: x giảm)."""
    from geo38 import imprint

    n = int((x_from - x_now) / step)
    for j in range(max(0, n)):
        x = x_from - (j + 0.5) * step
        if x < x_now + 40:
            break
        side = 1 if (j + int(phase)) % 2 else -1
        imprint(c, x, y + side * 14 * scale, 0.5 * scale, angle)


# ------------------------------------------------------------------ nâng địa tầng

LAYERS = ["D3995E", "92503E", "D79060", "65433D", "BD764B"]
LENGTH, DEPTH, THICK = 585, 350, 30
BASE = (392, 1191)


def _centerline(k, n=56):
    """Góc mặt lớp tăng dần theo chiều dài: phần gần gốc nằm ngang (chôn trong đất),
    phần xa uốn dựng lên. Trả về list (s, X, Z, phi), độ dày lớp không đổi."""
    peak = 1.43 * k
    s0, width = 70.0, 190.0
    s_min = -170 * smooth(k * 1.6)
    rows = []
    if s_min < -1:
        for i in range(8):
            s = s_min * (1 - i / 8)
            rows.append((s, s, 0.0, 0.0))
    X = Z = 0.0
    ds = LENGTH / n
    for i in range(n + 1):
        s = i * ds
        phi = peak * smooth((s - s0) / width)
        rows.append((s, X, Z, phi))
        X += ds * cos(phi)
        Z += ds * sin(phi)
    return rows


_SINK = [0.0, 0.0]


def _pos(row, v, h):
    s, X, Z, phi = row
    x = X + h * sin(phi)
    z = Z - h * cos(phi)
    return BASE[0] - _SINK[0] + x + 0.39 * v, BASE[1] + _SINK[1] - z - 0.34 * v


def uplift(c, k, cover, t, show_label=True):
    """k: 0 nằm ngang → 1 gần dựng đứng. cover: lớp trầm tích mới phủ lên dấu chân."""
    from geo38 import imprint

    rows = _centerline(k)
    heave = smooth(k * 1.4)
    # Khi bị ép, phần gốc lún xuống dưới mặt đất: chỉ phần uốn dựng nhô lên (chân neo trong đất).
    _SINK[0], _SINK[1] = 40 * heave, 200 * heave
    ground = 1196.0
    c.save()
    if heave > 0:
        lim = ground + 260 * (1 - heave)
        c.rectangle(-500, -500, 2500, lim + 500)
        c.clip()
    # Mặt bên các lớp (v=0), độ dày không đổi dọc theo chỗ uốn.
    for j, col in enumerate(LAYERS):
        h0, h1 = j * THICK, (j + 1) * THICK
        pts = [_pos(r, 0, h0) for r in rows] + [_pos(r, 0, h1) for r in reversed(rows)]
        _fill(c, pts, col, 1, "2A1D18", 3)
    # Mặt đầu xa.
    end = rows[-1]
    for j, col in enumerate(LAYERS):
        h0, h1 = j * THICK, (j + 1) * THICK
        _fill(c, [_pos(end, 0, h0), _pos(end, DEPTH, h0), _pos(end, DEPTH, h1), _pos(end, 0, h1)], col, 1, "2A1D18", 3)
    # Lớp phủ trầm tích mới (khi đang bị chôn).
    lift = -cover * 48
    if cover:
        for j in range(3):
            d0, d1 = lift * j / 3, lift * (j + 1) / 3
            pts = [_pos(r, 0, d0) for r in rows] + [_pos(r, 0, d1) for r in reversed(rows)]
            _fill(c, pts, ["CFAD7D", "704139", "CE8751"][j], 1, "2A1D18", 3)
    # Mặt trên mang dấu chân.
    top = [_pos(r, 0, lift) for r in rows] + [_pos(r, DEPTH, lift) for r in reversed(rows)]
    _fill(c, top, "D9A675", 1, "2A1D18", 5)
    for j in range(3):
        for i in range(6):
            s, v = 54 + i * 92, 69 + j * 106 + (-1) ** i * 21
            row = min(rows, key=lambda r: abs(r[0] - s))
            c.save()
            c.translate(*_pos(row, v, lift))
            phi = row[3]
            c.transform(ca.Matrix(0.39, -0.34, -cos(phi), sin(phi), 0, 0))
            imprint(c, 0, 0, 0.57, 0, j == 1 and i == 3)
            c.restore()
    if cover:
        _fill(c, top, "C39B74", 0.72 * cover)
    c.restore()
    # Đất quanh chỗ lớp đá trồi lên: gờ nứt, vụn đá, vết nứt toả ra — không có khe hở dưới chân.
    if heave > 0.02:
        foot = [p for p in (_pos(r, v, h) for r in rows for v in (0, DEPTH) for h in (lift, 5 * THICK)) if abs(p[1] - ground) < 60]
        xs = [p[0] for p in foot] or [BASE[0], BASE[0] + 200]
        x0, x1 = min(xs) - 30, max(xs) + 40
        g = ground + 260 * (1 - heave)  # mép đất tại đường lún (che đường cắt)
        cut = [p for p in (_pos(r, v, h) for r in rows for v in (0, DEPTH) for h in (lift, 5 * THICK)) if p[1] <= g + 4]
        if cut:
            x0 = min(p[0] for p in cut if abs(p[1] - g) < 120) - 30 if any(abs(p[1] - g) < 120 for p in cut) else x0
            x1 = max(p[0] for p in cut if abs(p[1] - g) < 120) + 40 if any(abs(p[1] - g) < 120 for p in cut) else x1
        _fill(c, [(x0 - 40, g + 8), (x0, g - 10 * heave), (x1, g - 16 * heave), (x1 + 50, g + 8),
                  (x1 + 20, g + 16), (x0 - 20, g + 16)], "8F6246", 1)
        line(c, [(x0 - 40, g + 8), (x0, g - 10 * heave), (x1, g - 16 * heave), (x1 + 50, g + 8)], "2A1D18", 4)
        for j in range(6):
            x = x0 - 20 + j * (x1 - x0 + 40) / 5
            line(c, [(x, g + 12), (x + 22 * ((-1) ** j), g + 38), (x + 8 * ((-1) ** j), g + 66)], "6B4430", 4, heave)
        for j in range(10):
            x = x0 - 30 + j * (x1 - x0 + 70) / 9
            y = g + 6 - 8 * sin(j * 1.3) * heave
            _fill(c, [(x - 11, y + 6), (x - 6, y - 7), (x + 9, y - 6), (x + 13, y + 6)], "8C6448" if j % 2 else "6F5040", 1, "2A1D18", 2)
    if show_label:
        row = min(rows, key=lambda r: abs(r[0] - 330))
        x, y = _pos(row, 154, lift)
        dot(c, x, y, 9, Y)
        line(c, [(x, y), (x - 70, y - 99), (x - 182, y - 99)], D, 4)
        rect(c, x - 209, y - 148, 161, 52, D)
        label(c, "DẤU IN", x - 129, y - 122, 29, Y, "black", 145, "m")
    if 0 < k < 1:
        for side, x in [(-1, 934), (1, 246)]:
            xx = x + side * 32 * sin(pi * k)
            line(c, [(xx - 65 * side, 1020), (xx, 1020)], Y, 11)
            line(c, [(xx - 22 * side, 995), (xx, 1020), (xx - 22 * side, 1045)], Y, 10)


def time_marker(c, t, a=1.0):
    """Đồng hồ cát lật liên tục + chữ "HÀNG TRIỆU NĂM" (không bịa con số)."""
    if a <= 0:
        return
    c.save()
    c.push_group()
    x, y = 150, 640
    rect(c, x - 70, y - 62, 420, 124, D, 0.9)
    c.save()
    c.translate(x, y)
    c.rotate(pi * smooth((t * 0.9) % 1))
    _fill(c, [(-30, -44), (30, -44), (4, 0), (30, 44), (-30, 44), (-4, 0)], "FFF5E5", 1, Y, 6)
    q = (t * 0.9) % 1
    _fill(c, [(-22 + 18 * q, -38 + 34 * q), (22 - 18 * q, -38 + 34 * q), (2, -2), (-2, -2)], Y)
    _fill(c, [(-22, 38), (22, 38), (6 + 12 * q, 38 - 26 * q), (-6 - 12 * q, 38 - 26 * q)], Y)
    c.restore()
    label(c, "HÀNG TRIỆU NĂM", x + 60, y - 16, 36, W, "black", 280, "l")
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()
