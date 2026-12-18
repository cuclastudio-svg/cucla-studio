"""V41 · "Nếu cá biết leo cây?" — cá thòi lòi ở rừng đước Cà Mau.

Ba bối cảnh cùng nét V38: A rừng đước lúc nước ròng, B bảng sơ đồ cận cảnh,
C mặt cắt hang chữ J dưới bùn. Logic theo design/MOTION_CASES.md:
- Cục Lạ chỉ đứng/đi trên bùn hoặc gò cao; nước triều dâng phẳng, không ngập chân cậu.
- Lạch triều lún dưới mặt bùn, có bờ, chảy ra biển.
- Cá bò bằng vây ngực (dấu vây in sau lưng), bám rễ dựng đứng bằng giác hút.
- Bọt khí đi theo đúng đường hang; nước tràn vào buồng khi cá xả khí.
"""

from math import sin, cos, pi, atan2, hypot
import cairocffi as ca
from ink import label, line, rect, poly, dot, src, Y, W
from road35 import facet, D
from morning34 import gradient
import fish41
import logic41

N = "0B1220"
MUD, MUD_DARK, MUD_WET, MUD_LIT = "7E5541", "5A3B2E", "93654C", "A2785C"
ROOT, ROOT_DARK, ROOT_LIT = "6E4B36", "4A3326", "8E6A4E"
LEAF, LEAF_DARK, LEAF_LIT = "3E7460", "2C5649", "5F9A7B"
WATER, WATER_DARK = "4F9DB0", "35423F"
CREEK = dict(far=((930, 952), (968, 952)), near=((1120, 1990), (1420, 1990)))


def smooth(v):
    v = 0.0 if v < 0 else 1.0 if v > 1 else v
    return v * v * (3 - 2 * v)


def lerp(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def _n(b):
    return int(b["beat_id"][1:])


def _curve(c, pts, col, width, alpha=1.0):
    c.new_path()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.curve_to(*p)
    src(c, col, alpha)
    c.set_line_width(width)
    c.set_line_cap(1)
    c.stroke()


def _root(c, pts, w):
    """Rễ chân nơm của cây đước: viền mực, thân nâu, sống lưng sáng."""
    _curve(c, pts, D, w + 8)
    _curve(c, pts, ROOT, w)
    _curve(c, [(pts[0][0] - w * 0.2, pts[0][1] - w * 0.15)] + [tuple(v - w * 0.2 if i % 2 == 0 else v - w * 0.15 for i, v in enumerate(p)) for p in pts[1:]], ROOT_LIT, w * 0.25, 0.8)


def _canopy(c, x, y, s):
    for dx, dy, r, col in ((-120, 30, 110, LEAF_DARK), (110, 40, 120, LEAF_DARK), (0, -20, 150, LEAF),
                           (-150, -40, 90, LEAF), (150, -30, 100, LEAF), (-40, -90, 90, LEAF_LIT), (70, -80, 80, LEAF)):
        c.new_path()
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * pi)
        src(c, D)
        c.set_line_width(8)
        c.stroke_preserve()
        src(c, col)
        c.fill()
    for j in range(9):
        a = j * 0.7
        lx, ly = x + 170 * s * cos(a), y + 90 * s * sin(a) - 20 * s
        poly(c, [(lx, ly), (lx + 26 * s, ly - 10 * s), (lx + 38 * s, ly + 4 * s), (lx + 12 * s, ly + 10 * s)], LEAF_LIT)


def mangrove(c, x, s, gy=1235):
    """Cây đước: tán lá, thân, và chùm rễ chân nơm cắm xuống bùn."""
    trunk = [(x, gy - 560 * s), (x - 6, gy - 450 * s, x + 8, gy - 350 * s, x, gy - 250 * s)]
    _curve(c, trunk, D, 66 * s)
    _curve(c, trunk, ROOT, 54 * s)
    for dx, top, lift in ((-230, 0.35, 110), (-140, 0.15, 150), (-60, 0.0, 170), (70, 0.05, 160), (170, 0.2, 140), (250, 0.4, 100)):
        y0 = gy - (250 + 60 * top) * s
        ex = x + dx * s
        _root(c, [(x, y0), (x + dx * 0.25 * s, y0 - lift * 0.35 * s, ex - dx * 0.2 * s, y0 - 20 * s, ex, gy + 10)], 20 * s)
    _canopy(c, x, gy - 600 * s, s)


def hero_root():
    """Đoạn rễ cong nơi cá ngồi (đỉnh vòm) và đoạn dựng đứng để cá leo."""
    return dict(top=(656, 1147), vertical=((842, 1336), (834, 1110)))


def sky(c, t):
    gradient(c, -100, 1060, "79B6D7", "F7DFB0")
    dot(c, 860, 650, 86, "FFF0C0")
    rect(c, -100, 905, 1400, 60, "5E9DAA")
    for j in range(10):
        x = (j * 131 + 25 * t) % 1240 - 80
        line(c, [(x, 925 + 9 * (j % 3)), (x + 46, 925 + 9 * (j % 3))], "BFE3E8", 3, 0.8)


def far_forest(c):
    for j in range(16):
        x = j * 80 - 40
        r = 62 + 18 * sin(j * 1.7)
        c.new_path()
        c.arc(x, 930 - r * 0.45, r, pi, 2 * pi)
        c.close_path()
        src(c, "2F5A4E" if j % 2 else "376856")
        c.fill()
    rect(c, -100, 928, 1400, 30, "2F5A4E")


def flat(c, t, shift=0.0, prints=None):
    """Bãi bùn nước ròng + lạch triều + hang cá + cây đước (dịch theo shift khi đi bộ)."""
    facet(c, [(-200, 955), (1300, 945), (1300, 2000), (-200, 2000)], MUD, 0)
    c.save()
    c.translate(-shift, 0)
    for j in range(22):
        x = (j * 197) % 1700 - 200
        y = 990 + j * 37
        poly(c, [(x, y), (x + 110, y - 6), (x + 140, y + 2), (x + 20, y + 6)], MUD_WET)
    for j, (x, y, r) in enumerate([(120, 1090, 60), (420, 1035, 44), (930, 1110, 70), (300, 1480, 90), (1000, 1400, 64)]):
        c.save()
        c.translate(x, y)
        c.scale(1, 0.25)
        c.arc(0, 0, r, 0, 2 * pi)
        c.restore()
        src(c, "A9C9CF", 0.75)
        c.fill()
        line(c, [(x - r * 0.4, y - 3), (x + r * 0.2, y - 5)], "FFFFFF", 3, 0.6)
    logic41.river(c, t, CREEK, flow=-1)  # lạch triều lún, chảy ra biển
    for j, (x, y) in enumerate([(480, 1170), (900, 1420), (360, 1420), (300, 1060), (560, 1480)]):
        _burrow_mouth(c, x, y, 0.8 + 0.2 * (j % 2))
    for j in range(14):
        x, y = (j * 233) % 1200, 1050 + (j * 89) % 500
        c.save()
        c.translate(x, y)
        c.scale(1, 0.5)
        dot(c, 0, 0, 7, "3B2820")
        c.restore()
    mangrove(c, 60, 0.5, 1040)
    mangrove(c, 1050, 0.55, 1060)
    mangrove(c, 780, 1.05, 1336)
    # Rễ vòm cho cá ngồi (đỉnh cong ở hero_root()["top"]).
    _root(c, [(560, 1336), (585, 1110, 720, 1060, 770, 1336)], 28)
    if prints:
        for x, y in prints:
            c.save()
            c.translate(x, y)
            c.scale(1, 0.42)
            dot(c, 0, 0, 13, "5E3E2E")
            dot(c, -3, -3, 7, "4B3125")
            c.restore()
    c.restore()


def _burrow_mouth(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    facet(c, [(-46, 8), (-26, -18), (24, -20), (46, 8)], MUD_LIT, 4)
    c.save()
    c.scale(1, 0.4)
    dot(c, 0, -40, 15, "2A1D18")
    c.restore()
    c.restore()


def foreground(c):
    """Khung tiền cảnh: gò bùn sẫm và rễ cong (thay cột đá V38)."""
    for j in range(8):
        x = j * 160 - 60
        y = 1690 + 70 * sin(j * 2.3)
        facet(c, [(x - 120, 2000), (x - 80, y + 40), (x + 10, y), (x + 100, y + 30), (x + 140, 2000)], "5A4132", 5)
        poly(c, [(x - 70, y + 46), (x + 10, y + 6), (x + 90, y + 34), (x + 10, y + 50)], "7A5A44")
    for j in range(4):
        x = 80 + j * 300
        _root(c, [(x - 140, 2000), (x - 120, 1720, x + 120, 1720, x + 140, 2000)], 26)


def wind(c, x, y, t):
    for j in range(3):
        q = (t * 0.9 + j * 0.33) % 1
        xx = x - 160 * q
        line(c, [(xx, y + 26 * j), (xx - 60, y + 26 * j - 6)], W, 5, 1 - q)


def tag(c, x, y, text, tx, ty):
    dot(c, x, y, 9, Y)
    line(c, [(x, y), (tx + 60, ty + 26)], D, 4)
    w = 30 + 19.5 * len(text)
    rect(c, tx - w / 2, ty, w, 54, D)
    label(c, text, tx, ty + 27, 30, Y, "black", w, "m")


def icon_card(c, x, y, kind, k):
    if k <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(1.4 * (0.4 + 0.6 * smooth(k)), 1.4 * (0.4 + 0.6 * smooth(k)))
    rect(c, -78, -78, 156, 156, N, 0.92)
    line(c, [(-78, -78), (78, -78), (78, 78), (-78, 78), (-78, -78)], Y, 4)
    if kind == "tank":
        fish41._path(c, [(-22, -44), (22, -44), (26, 44), (-26, 44)], "B8C4D6", D, 4)
        rect(c, -8, -58, 16, 16, "5C6B82")
        fish41._ellipse(c, 0, 8, 14, 12, "DDF3FA", D, 3)
    elif kind == "skin":
        for j in range(5):
            line(c, [(-56, -30 + 16 * j), (56, -30 + 16 * j)], "7D7A52", 8)
        for j in range(4):
            dot(c, -40 + 26 * j, -54 + 14 * ((j * 7) % 3), 7, "4CC9FF")
    elif kind == "air":
        fish41._path(c, [(-56, 40), (-56, -10), (0, -50), (56, -10), (56, 40)], MUD_DARK, D, 4)
        fish41._ellipse(c, 0, -6, 40, 26, "D8EEF2", D, 3)
    c.restore()


def map_card(c, k, t):
    """Bản đồ giản lược bờ biển Nam Bộ: Cần Giờ và Mũi Cà Mau."""
    if k <= 0:
        return
    c.save()
    c.translate(800, 760)
    c.scale(0.6 + 0.4 * smooth(k), 0.6 + 0.4 * smooth(k))
    rect(c, -190, -190, 380, 380, "F6E7C1", 0.96)
    line(c, [(-190, -190), (190, -190), (190, 190), (-190, 190), (-190, -190)], D, 5)
    rect(c, -190, -190, 380, 380, "9FD3E0", 0.35)
    fish41._path(c, [(-190, -190), (40, -190), (60, -120), (20, -60), (10, 10), (-30, 60), (-80, 120),
                     (-120, 160), (-150, 150), (-140, 100), (-180, 60), (-190, 40)], "D9C59A", D, 4)
    for x, y, name, dy in ((22, -64, "CẦN GIỜ", -40), (-146, 148, "MŨI CÀ MAU", -46)):
        dot(c, x, y, 11, "FF4D4D")
        dot(c, x, y, 4, W)
        label(c, name, x + (40 if x < 0 else 0), y + dy, 26, D, "black", 220, "m")
    q = smooth((k - 0.3) / 0.6)
    if q > 0:
        pts = [lerp((22, -64), (-146, 148), j / 12) for j in range(int(12 * q) + 1)]
        for j, (x, y) in enumerate(pts):
            dot(c, x + 18 * sin(j * 0.9), y, 4, "2E7D5B")
    c.restore()


# ------------------------------------------------------------------ B: bảng sơ đồ


def panel(c, t, k=1.0):
    rect(c, 0, 0, 1080, 1920, N, 0.35 * k)
    c.save()
    c.translate(540, 870)
    c.scale(0.92 + 0.08 * smooth(k), 0.92 + 0.08 * smooth(k))
    rect(c, -430, -330, 860, 640, N, 0.95 * k)
    line(c, [(-430, -330), (430, -330), (430, 310), (-430, 310), (-430, -330)], Y, 5, k)
    c.restore()


def gill_cutaway(c, u, t, water=1.0, bubble=1.0, close=1.0):
    """Đầu cá phóng to, cắt lộ khoang mang: nước + bọt khí, nắp mang khép."""
    fish41.draw(c, 470, 1080, 900, t, dict(cheek=0.5, shadow=False, gill=0.6 * (1 - close), tilt=0))
    c.save()
    c.translate(650, 904)
    fish41._ellipse(c, 0, 0, 120, 82, "1E2B33", D, 6)
    c.new_path()
    c.save()
    c.scale(120, 82)
    c.arc(0, 0, 1, 0, 2 * pi)
    c.restore()
    c.clip()
    rect(c, -130, 82 - 170 * water, 260, 200, "3D9DBD", 0.9)
    for j in range(5):
        line(c, [(-80 + 30 * j, 60), (-70 + 30 * j, -20)], "E86A6A", 7, 0.85)  # cung mang
    if bubble > 0:
        fish41._ellipse(c, 30, -30 + 10 * sin(t * 2), 40 * bubble, 30 * bubble, "DDF3FA", D, 3)
        dot(c, 20, -40, 7 * bubble, W)
    c.restore()
    if close > 0.9 and u < 0.95:
        for j in range(4):
            a = -0.9 + 0.6 * j
            line(c, [(520 + 90 * cos(a), 904 + 90 * sin(a)), (520 + 130 * cos(a), 904 + 130 * sin(a))], Y, 6)


def skin_panel(c, u, t):
    rect(c, 170, 640, 740, 220, "7D7A52")
    for j in range(7):
        dot(c, 230 + 100 * j, 700, 7, "4CC9FF")
    line(c, [(170, 640), (910, 640)], "E9F4E2", 6, 0.7)
    for j in range(4):
        y = 800 + 18 * j
        line(c, [(170, y), (910, y)], "E86A6A", 6, 0.8)
    for j in range(10):
        q = (u * 2.4 + j * 0.1) % 1
        x = 200 + 70 * j
        y = 560 + 260 * q
        dot(c, x, y, 22, W, 1 - 0.6 * q)
        label(c, "O₂", x, y, 24, N, "black", 60, "m")
    k = smooth((u - 0.45) / 0.2)
    if k > 0:
        frog(c, 760, 1080, 0.9 * k, t)


def frog(c, x, y, s, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    fish41._path(c, [(-80, 30), (-70, -30), (-30, -60), (30, -60), (70, -30), (80, 30), (40, 50), (-40, 50)], "6DBB5A", D, 5)
    for dx in (-36, 36):
        fish41._ellipse(c, dx, -60, 22, 20, "6DBB5A", D, 4)
        dot(c, dx, -62, 11, W)
        dot(c, dx + 3, -62, 6, N)
    line(c, [(-30, 0), (0, 10 + 4 * sin(t * 4)), (30, 0)], D, 4)
    c.restore()


def lungs(c, u, t):
    c.save()
    c.translate(540, 860)
    for sx in (-1, 1):
        fish41._path(c, [(sx * 10, -120), (sx * 120, -80), (sx * 140, 60), (sx * 60, 120), (sx * 20, 40)], "F29AA8", D, 6)
    line(c, [(0, -170), (0, -60)], "F29AA8", 22)
    k = smooth((u - 0.4) / 0.12)
    if k > 0:
        line(c, [(-170 * k, -170 * k), (170 * k, 170 * k)], "FF4D4D", 26)
        line(c, [(170 * k, -170 * k), (-170 * k, 170 * k)], "FF4D4D", 26)
    c.restore()
    label(c, "PHỔI?", 540, 640, 60, W, "black", 400, "m")


def eye_closeup(c, u, t):
    """Mắt cá phóng to: rụt xuống hốc da rồi bật lên (2 lần)."""
    blink = max(0.0, sin(pi * ((u * 2.2) % 1))) if 0.25 < u < 0.95 else 0.0
    c.save()
    c.translate(540, 900)
    c.scale(3.2, 3.2)
    fish41._ellipse(c, 0, 40, 110, 46, fish41.BODY, D, 2)
    fish41._ellipse(c, 0, 10, 54, 18, fish41.BODY, D, 2)
    c.save()
    c.rectangle(-80, -120, 160, 128)
    c.clip()
    dy = 48 * blink
    fish41._ellipse(c, 0, -30 + dy, 48, 48 * (1 - 0.3 * blink), "F7F4E8", D, 2)
    fish41._ellipse(c, 6, -30 + dy, 24, 26, "1B2230")
    dot(c, -2, -40 + dy, 7, W)
    c.restore()
    fish41._path(c, [(-62, 8), (0, 24), (62, 8), (58, 16), (-58, 16)], fish41.BODY, None)
    c.restore()
    if blink > 0.6:
        for sx in (-1, 1):
            line(c, [(540 + sx * 200, 760), (540 + sx * 240, 720)], Y, 7)


def evolution(c, u, t):
    k1, k2, k3 = (smooth((u - a) / 0.15) for a in (0.0, 0.3, 0.6))
    if k1:
        fish41.draw(c, 300, 840, 260, t, dict(shadow=False, blink=max(0, sin(t * 3)) ** 8))
    if k2:
        c.save()
        c.translate(560, 840)
        c.scale(k2, k2)
        fish41._path(c, [(-110, -10), (-60, -40), (40, -44), (100, -20), (110, 0), (40, 8), (-60, 6)], "6E8C6A", D, 5)
        for dx in (-50, 40):
            line(c, [(dx, 4), (dx - 14, 40)], D, 14)
            line(c, [(dx, 4), (dx - 14, 40)], "6E8C6A", 8)
        dot(c, 84, -22, 7, W)
        dot(c, 86, -22, 3, N)
        c.restore()
    if k3:
        c.save()
        c.translate(820, 840)
        c.scale(k3, k3)
        fish41._ellipse(c, 0, 0, 70, 40, "F7F4E8", D, 5)
        dot(c, 0, 0, 24, "6B4A35")
        dot(c, 0, 0, 11, N)
        lid = max(0.0, sin(t * 3)) ** 8
        if lid > 0.05:
            fish41._path(c, [(-74, -4), (0, -44 + 84 * lid), (74, -4), (74, -46), (-74, -46)], "E8B48F", D, 4)
        c.restore()
    for x in (430, 690):
        if (x == 430 and k2) or (x == 690 and k3):
            line(c, [(x - 20, 840), (x + 20, 840)], Y, 8)
            poly(c, [(x + 20, 826), (x + 40, 840), (x + 20, 854)], Y)
    rect(c, 360, 1010, 360, 64, "FF4D4D")
    label(c, "GIẢ THUYẾT", 540, 1042, 36, W, "black", 330, "m")


# ------------------------------------------------------------------ C: mặt cắt hang

SURF = 850
SHAFT = [(640, SURF), (650, 1060), (660, 1250), (700, 1330), (780, 1300), (830, 1210)]
CHAMBER = (860, 1150, 120, 70)


def _path_pt(q):
    """Điểm trên đường hang (q 0..1 từ miệng hang tới buồng khí)."""
    pts = SHAFT + [(CHAMBER[0] - 10, CHAMBER[1] + 10)]
    seg = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    d = q * sum(seg)
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        if d <= L:
            k = d / L
            return lerp(a, b, k), atan2(b[1] - a[1], b[0] - a[0])
        d -= L
    return pts[-1], 0.0


def section(c, t, air=0.0, tide=0.0, eggs=0.0, hatch=0.0, fish_q=None, fish_bubble=0.0, release=0.0, o2=0.2):
    gradient(c, -100, SURF + 100, "79B6D7", "F7DFB0")
    dot(c, 860, 520, 70, "FFF0C0")
    for j in range(14):
        x = j * 90 - 30
        r = 70 + 20 * sin(j * 1.3)
        c.new_path()
        c.arc(x, SURF - 140 - r * 0.3, r, pi, 2 * pi)
        c.close_path()
        src(c, "2F5A4E" if j % 2 else "376856")
        c.fill()
    rect(c, -100, SURF - 150, 1400, 150, "2F5A4E")
    # Lớp bùn cắt ngang.
    for j, col in enumerate((MUD, "6B4636", MUD_DARK, "4A3127")):
        y = SURF + j * 230
        facet(c, [(-100, y + 12 * sin(j)), (1300, y - 10 * cos(j)), (1300, 2000), (-100, 2000)], col, 0)
    line(c, [(-100, SURF), (1300, SURF)], D, 6)
    # Gò cao bên trái cho Cục Lạ đứng (luôn cao hơn mực triều).
    facet(c, [(-100, 780), (60, 760), (330, 766), (430, SURF), (-100, SURF + 40)], MUD_LIT, 5)
    _root(c, [(-60, 900), (20, 700, 260, 700, 330, 800)], 22)
    # Hang chữ J: miệng hang có ụ bùn, ống đầy nước thiếu ô-xy, đầu cong lên thành buồng khí.
    _curve(c, [SHAFT[0], (650, 1000, 640, 1200, 670, 1290), (720, 1360, 800, 1300, 840, 1200)], D, 70)
    _curve(c, [SHAFT[0], (650, 1000, 640, 1200, 670, 1290), (720, 1360, 800, 1300, 840, 1200)], WATER_DARK, 56)
    cx, cy, rx, ry = CHAMBER
    fish41._ellipse(c, cx, cy, rx + 6, ry + 6, D)
    fish41._ellipse(c, cx, cy, rx, ry, WATER_DARK)
    if air > 0:
        c.save()
        c.save()
        c.translate(cx, cy)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, 2 * pi)
        c.restore()
        c.clip()
        top = cy - ry
        rect(c, cx - rx, top, 2 * rx, 2 * ry * air, "D8EEF2")
        line(c, [(cx - rx, top + 2 * ry * air), (cx + rx, top + 2 * ry * air)], "FFFFFF", 4, 0.8)
        c.restore()
    if eggs > 0:
        for j in range(int(8 * eggs)):
            a = pi + 0.35 + 0.3 * j
            fish41.egg(c, cx + (rx - 18) * cos(a), cy + (ry - 14) * sin(a) + 6, 8, hatch)
    facet(c, [(596, SURF + 4), (612, SURF - 26), (668, SURF - 28), (690, SURF + 4)], MUD_LIT, 4)
    # Bọt khí xả ra khi trứng sắp nở: đi ngược lên ống hang, thoát ra mặt nước triều.
    if release > 0:
        for j in range(6):
            q = (release * 1.6 + j * 0.17) % 1
            (x, y), _ = _path_pt(1 - q)
            dot(c, x + 6 * sin(j + t * 6), y, 9 - 4 * q, "DDF3FA", 0.9)
    # Nước triều dâng phẳng phía trên mặt bùn (không vượt gò của Cục Lạ).
    if tide > 0:
        top = SURF - 70 * tide
        poly(c, [(400, top), (1300, top), (1300, SURF), (430, SURF)], WATER, 0.82)
        line(c, [(410, top), (1300, top)], "CFEFF4", 5)
        for j in range(8):
            x = 460 + ((j * 103 + 40 * t) % 800)
            line(c, [(x, top + 10), (x + 50, top + 8)], "CFEFF4", 3, 0.7)
    # Thước đo ô-xy trong nước hang.
    rect(c, 990, 940, 44, 300, N, 0.9)
    rect(c, 996, 1234 - 288 * o2, 32, 288 * o2, "FF4D4D" if o2 < 0.4 else "62D18A")
    label(c, "Ô-XY", 1012, 905, 26, N, "black", 120, "m")
    if fish_q is not None:
        (x, y), ang = _path_pt(fish_q) if fish_q > 0 else ((700, SURF), 0.0)
        c.save()
        c.translate(x, y)
        if fish_q > 0:
            c.rotate(ang)
        fish41.draw(c, 0, 0, 150, t, dict(shadow=False, cheek=1.0 if fish_bubble else 0.2, bubble=fish_bubble, tilt=0))
        c.restore()


# ------------------------------------------------------------------ điều phối từng cảnh

FISH_HOME = (650, 1131)


def _fish_root(c, t, **st):
    x, y = FISH_HOME
    fish41.draw(c, x, y, 250, t, dict(dict(tilt=-0.18, shadow=False), **st), facing=-1)


def prepare(beats, fmt):
    if fmt != "short":
        raise ValueError("Thòi lòi V41 is portrait only")
    for i, b in enumerate(beats):
        b["wide34"] = True
        b["transition"] = "cut" if i else "open"
        b["motion"] = "locked"
        if _n(b) == 2:
            b["performance"]["move22"] = "run"


def _kind(n):
    if n in (7, 9, 10, 11, 12, 13, 16, 17, 18):
        return "B"
    if 20 <= n <= 24:
        return "C"
    return "A"


def back(c, b, u, t):
    n = _n(b)
    c.save()
    c.set_line_join(1)
    kind = _kind(n)
    if kind == "C":
        if n == 20:
            section(c, t, o2=0.18)
        elif n == 21:
            q = smooth((u - 0.15) / 0.6)
            section(c, t, air=0.12 * smooth((u - 0.75) / 0.2), fish_q=q if u > 0.15 else 0.0,
                    fish_bubble=1.0 if u < 0.75 else 0.0, o2=0.18)
        elif n == 22:
            trips = (u * 2) % 1
            section(c, t, air=0.12 + 0.36 * smooth(u), fish_q=smooth(trips), fish_bubble=1.0 if trips < 0.8 else 0.0, o2=0.18)
        elif n == 23:
            section(c, t, air=0.48, eggs=smooth(u / 0.7), fish_q=0.0, o2=0.18)
        else:
            rel = smooth((u - 0.25) / 0.45)
            section(c, t, air=0.48 * (1 - rel), tide=smooth(u / 0.3), eggs=1.0, hatch=smooth((u - 0.7) / 0.25),
                    release=rel if rel < 1 else 0.0, fish_q=0.95, o2=0.18)
        c.restore()
        return
    sky(c, t)
    far_forest(c)
    shift = 380 * (1 - smooth(u)) if n == 2 else 0.0
    prints = None
    if n == 2:
        prints = [(215 + shift - 70 * j + 380 - 380 * 0, 1302 + 10 * (j % 2)) for j in range(1, 12)]
        prints = [(x, y) for x, y in prints if x < 215 + shift - 40]
    flat(c, t, shift, prints)
    if kind == "A":
        _scene_a(c, n, u, t, shift)
    else:
        _scene_a(c, 1, 1.0, t, 0.0, quiet=True)
        panel(c, t, smooth(u / 0.12))
        c.save()
        c.rectangle(114, 544, 852, 632)
        c.clip()
        _scene_b(c, n, u, t)
        c.restore()
    foreground(c)
    c.restore()


def _scene_a(c, n, u, t, shift, quiet=False):
    c.save()
    c.translate(-shift, 0)
    if quiet:
        _fish_root(c, t)
    elif n == 1:
        _fish_root(c, t, flare=0.3 + 0.3 * sin(t * 2), gaze=0.6)
        wind(c, 860, 1080, t)
    elif n == 2:
        _fish_root(c, t, blink=1.0)  # còn rụt mắt, chưa ló lên
    elif n == 3:
        pop = smooth((u - 0.35) / 0.2)
        _fish_root(c, t, blink=1 - pop, gaze=0.9 * pop)
    elif n == 4:
        flinch = max(0.0, sin(pi * (u - 0.55) / 0.15)) if 0.55 < u < 0.7 else 0.0
        _fish_root(c, t, blink=flinch, flare=0.8 * flinch, gaze=0.9)
    elif n in (5, 6):
        _fish_root(c, t, gaze=0.8)
        if n == 5:
            tag(c, 620, 1080, "CÁ THÒI LÒI", 700, 860)
        else:
            map_card(c, smooth(u / 0.4), t)
    elif n == 8:
        yawn = max(0.0, sin(pi * (u - 0.4) / 0.35)) if 0.4 < u < 0.75 else 0.0
        _fish_root(c, t, open=yawn, cheek=0.6, gaze=0.4)
    elif n == 14:
        _crawl(c, u, t)
    elif n == 15:
        _climb(c, u, t)
    elif n == 19:
        _fish_root(c, t, gaze=0.8)
    elif n in (25, 26):
        _fish_root(c, t, tilt=-0.18 + 0.12 * sin(t * 6) * (n == 26), gaze=0.7)
        base = 0.0 if n == 25 else 1.0
        for j, kind in enumerate(("tank", "skin", "air")):
            icon_card(c, 270 + 270 * j, 700, kind, smooth((u + base - 0.15 - 0.15 * j) / 0.2) if n == 25 else 1.0)
    elif n == 27:
        blink = 1.0 if 0.82 < u < 0.9 else 0.0
        _fish_root(c, t, blink=blink, gaze=0.9)
    c.restore()


def _crawl(c, u, t):
    """Cá chống vây ngực bò trên bùn tới gốc rễ; dấu vây in lại phía sau."""
    x0, x1 = 1030, 800
    q = smooth(u / 0.9)
    x = x0 + (x1 - x0) * q
    steps = int(q * 9)
    for j in range(steps):
        px = x0 + (x1 - x0) * (j + 0.5) / 9
        for dy in (-8, 10):
            c.save()
            c.translate(px - 20, 1372 + dy)
            c.scale(1, 0.4)
            dot(c, 0, 0, 9, "5E3E2E")
            c.restore()
    phase = (q * 9) % 1
    hop = 10 * max(0.0, sin(pi * phase))
    fish41.draw(c, x, 1372 - hop, 240, t, dict(pect=phase, tilt=-0.15 - 0.1 * sin(pi * phase), tail=sin(2 * pi * phase)), facing=-1)


def _climb(c, u, t):
    """Cá bám đoạn rễ dựng đứng bằng giác hút, nhích lên từng nấc."""
    (xa, ya), (xb, yb) = hero_root()["vertical"]
    _root(c, [(xa, ya + 30), (xa - 4, ya - 60, xb + 4, yb + 60, xb, yb - 30)], 30)
    steps = 4
    q = smooth(u / 0.85)
    inch = (q * steps) % 1
    k = (int(q * steps) + smooth(inch / 0.6)) / steps if q < 1 else 1.0
    y = ya - 30 + (yb + 20 - ya) * k
    fish41.draw(c, xa - 62, y, 220, t, dict(tilt=-1.35, sucker=1.0, pect=inch, shadow=False, tail=0.6 * sin(t * 8)), facing=-1)


def _scene_b(c, n, u, t):
    if n == 7:
        fish41.ordinary(c, 540, 1000, 420, t, gasp=1.0)
        for j in range(3):
            line(c, [(330 + 40 * j, 700), (350 + 40 * j, 760)], Y, 8)
        label(c, "?", 760, 720, 90, Y, "black", 80, "m")
    elif n == 9:
        fish41.draw(c, 470, 1080, 900, t, dict(shadow=False, cheek=0.5 + 0.5 * sin(t * 4), tilt=0))
        c.new_path()
        c.arc(650, 904, 150 + 12 * sin(t * 4), 0, 2 * pi)
        src(c, Y)
        c.set_line_width(7)
        c.stroke()
    elif n == 10:
        gill_cutaway(c, u, t, water=smooth(u / 0.35), bubble=smooth((u - 0.3) / 0.25), close=smooth((u - 0.65) / 0.15))
    elif n == 11:
        gill_cutaway(c, 1.0, t)
        icon_card(c, 300, 700, "tank", smooth(u / 0.3))
        line(c, [(380, 740), (560, 880)], Y, 6)
    elif n == 12:
        skin_panel(c, u, t)
    elif n == 13:
        lungs(c, u, t)
    elif n == 16:
        eye_closeup(c, u, t)
    elif n in (17, 18):
        evolution(c, u if n == 17 else 1.0, t)


def scene(c, b, u, t):
    """Vị trí Cục Lạ và mục tiêu nhìn/đạo cụ của từng cảnh."""
    n = _n(b)
    kind = _kind(n)
    if kind == "C":
        return 215, 770, 250, (660, 1080)
    target = (FISH_HOME[0], FISH_HOME[1] - 30)
    if kind == "B":
        target = (600, 880)
    if n == 6:
        target = (800, 760)
    if n == 14:
        target = (900, 1340)
    if n == 15:
        target = (830, 1200)
    if n == 19:
        target = (300, 1330)  # xẻng xuống bùn trước chân
    if n == 27:
        target = (640, 1100) if u < 0.3 else FISH_HOME
    x = 215 if n != 27 else 470
    return x, 1299, 286, target


def shoes(b, u):
    if _n(b) != 2:
        return None
    steps = []
    distance, cycles = 380, 7
    for offset in (0, 0.5):
        q = (smooth(u) * cycles + offset) % 1
        steps.append((distance * 380 / (286 * cycles) * (smooth(2 * q - 1) - q + 0.25), -24 * sin(pi * max(0, 2 * q - 1)) ** 2))
    return dict(move="run", air=0, shoes=steps)


def cover_background(c, t):
    """Bìa đã duyệt ý: Cục Lạ ngồi bệt dưới bùn ngước nhìn cá thòi lòi trên rễ đước."""
    import cast41

    sky(c, t)
    far_forest(c)
    facet(c, [(-200, 950), (1300, 945), (1300, 2000), (-200, 2000)], MUD, 0)
    c.save()
    c.translate(-140, 170)
    flat(c, t)
    c.restore()
    _root(c, [(560, 1640), (600, 1180, 960, 1120, 1040, 1640)], 46)
    _root(c, [(760, 1700), (820, 1300, 1060, 1260, 1120, 1700)], 38)
    fish41.draw(c, 770, 1262, 470, t, dict(tilt=-0.2, shadow=False, gaze=0.9, flare=0.6, cheek=0.4), facing=-1)


def cover_art(c, t):
    # Preserve legacy cover rendering for historical episodes.
    import cast41
    cover_background(c, t)
    cast41.draw(c, "slip_fall", t, 0.52, 330, 1650, 560, 0, 0.6, acting={"gaze_y": -0.8})
