"""Kit25 · bộ cảnh lắp ghép 2.5D dùng chung (khung dọc 1080×1920 và ngang 1920×1080).

Mục tiêu: tập mới GHÉP cảnh từ các khối có sẵn thay vì vẽ lại (ít token), chi tiết ngang clip dài.
Mọi màu lấy từ palette.py. Cảm giác 3D bằng 2D:
  • sương xa (palette.haze) theo độ sâu; • mỗi khối 3 sắc, sáng trên-trái;
  • mặt cắt/độ dày (bờ đất, sàn gỗ, bảng, bể kính); • sàn hội tụ về điểm tụ;
  • bóng tiếp xúc mềm dưới mọi vật đặt trên đất.
Hàm nhận kích thước khung qua size(c); mặt đất chân mascot ở gy (mặc định 1248 dọc, 900 ngang).

Khối có sẵn: sky · ridges · rainforest · savanna · river_plane · bank · deck · tarp_camp ·
board · tank · crate · sign_post · stone · tuft · roots · contact_shadow · fronds.
"""
import math
import cairocffi as ca
import palette as P
from ink import rect, dot, poly, line, src, glow

GY = {"short": 1248, "long": 900}


def size(c):
    t = c.get_target()
    try:
        return t.get_width(), t.get_height()
    except Exception:
        return 1080, 1920


def _rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def wash(c, y0, y1, cols, x0=0, x1=None):
    W, _ = size(c)
    x1 = W if x1 is None else x1
    g = ca.LinearGradient(0, y0, 0, y1)
    for i, col in enumerate(cols):
        g.add_color_stop_rgb(i / (len(cols) - 1), *_rgb(col))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()


def shape(c, pts, fill, edge=P.INK, width=4, a=1.0):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path()
    src(c, fill, a)
    if edge:
        c.fill_preserve(); src(c, edge, a); c.set_line_width(width)
        c.set_line_join(ca.LINE_JOIN_ROUND); c.stroke()
    else:
        c.fill()


def oval(c, x, y, rx, ry, col, a=1.0):
    c.save(); c.translate(x, y); c.scale(rx, max(.01, ry)); dot(c, 0, 0, 1, col, a); c.restore()


def h01(i, k=1.0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def contact_shadow(c, x, y, w, a=.28):
    """Bóng tiếp xúc (AO) dưới vật đặt trên mặt đất."""
    for k, s in ((1.0, .5), (.7, .8), (.45, 1.0)):
        oval(c, x, y, w * s, w * s * .16, P.INK, a * k * .45)


# ---------------------------------------------------------------- trời & địa hình xa
def sky(c, horizon, t, sun=(.28, .30), mode="day"):
    W, H = size(c)
    if mode == "night":
        wash(c, 0, horizon + 40, [P.NIGHT_TOP, P.NIGHT_MID, P.NIGHT_LOW])
        glow(c, W * .2, horizon * .7, 500, P.NIGHT_GLOW, .19)
        for i in range(160):
            dot(c, (i * 197) % W, (i * 137) % max(1, horizon - 60), .5 + i % 4 * .4, P.STAR, .2 + .5 * h01(i))
        sx, sy = W * .72, horizon * .45
        glow(c, sx, sy, 160, P.NIGHT_GLOW, .35); dot(c, sx, sy, 44, P.SUN_CORE, .95)
        return
    wash(c, 0, horizon + 40, [P.SKY_TOP, P.SKY_MID, P.SKY_LOW, P.SKY_HORIZON])
    sx, sy = W * sun[0], horizon * sun[1] + horizon * .3
    glow(c, sx, sy, 300, P.SUN_GLOW, .35); dot(c, sx, sy, 55, P.SUN_CORE, .9)
    for j in range(6):   # mây có khối: bụng tối, đỉnh sáng
        x = (W * .12 + j * W * .27 + t * 5) % (W + 400) - 200
        y = horizon * (.32 + .11 * (j % 3))
        s = .8 + .35 * (j % 2)
        for dx, dy, r in ((-80, 8, 40), (-35, -8, 56), (25, -22, 66), (85, 0, 46), (130, 14, 32)):
            oval(c, x + dx * s, y + dy * s + 8, r * s, r * s * .46, P.CLOUD_SHADE, .55)
            oval(c, x + dx * s, y + dy * s, r * s, r * s * .44, P.CLOUD, .62)


def ridges(c, horizon, t, layers=3, seed=1):
    """Dãy đồi xa → gần, nhạt dần theo độ xa (sương)."""
    W, H = size(c)
    cols = (P.RIDGE_FAR, P.RIDGE_MID, P.RIDGE_NEAR)
    for layer in range(layers):
        base = horizon - 70 + layer * 34
        amp = 60 + layer * 18
        pts = [(x, base - amp * (1 + math.sin(x * .006 + layer * 1.8 + seed)) * .5 - 18 * math.sin(x * .019 + layer))
               for x in range(-20, W + 21, 24)]
        poly(c, pts + [(W, H), (0, H)], P.haze(cols[layer], .35 - layer * .15))
        line(c, pts, P.shade(cols[layer], .25), 2, .35)


def _crown(c, x, y, r, depth, broad=True):
    lit, mid, dark = (P.haze(col, depth) for col in (P.LEAF_LIT, P.LEAF_MID, P.LEAF_DARK))
    if broad:
        for dx, dy, rr in ((.35, .22, .75), (-.4, .2, .7), (0, .05, .9)):
            oval(c, x + dx * r, y + dy * r, rr * r, rr * r * .68, dark)
        for dx, dy, rr in ((-.15, -.05, .7), (.3, -.02, .55), (-.45, .02, .45)):
            oval(c, x + dx * r, y + dy * r, rr * r, rr * r * .62, mid)
        for dx, dy, rr in ((-.28, -.25, .38), (.12, -.3, .3)):
            oval(c, x + dx * r, y + dy * r, rr * r, rr * r * .55, lit, .9)
    else:
        for j in range(4):
            yy = y + r * (.2 + j * .32); ww = r * (.55 + j * .18)
            poly(c, [(x, yy - r * .9), (x - ww, yy), (x + ww, yy)], dark if j % 2 else mid)
        poly(c, [(x, y - r * .7), (x - r * .25, y), (x, y - r * .1)], lit, .8)


def rainforest(c, ground, t, seed=3, density=1.0):
    """Rừng mưa nhiều tầng: tán xa nhạt, cây vượt tán có thân/cành, tán gần đậm có khối."""
    W, H = size(c)
    for layer, depth in ((0, .65), (1, .35), (2, .0)):
        y0 = ground - 60 + layer * 30
        n = int((11 + layer * 4) * W / 1080 * density)
        for j in range(n):
            x = (j + .5) * W / n + 50 * (h01(j, seed + layer) - .5)
            r = (80 + 50 * h01(j + 4, seed)) * (.8 + .25 * layer)
            if layer == 1 and j % 3 == 0:   # cây vượt tán
                top = y0 - 300 - 90 * h01(j, seed)
                tw = 10 + 6 * h01(j + 2, seed)
                shape(c, [(x - tw, y0), (x + tw, y0), (x + tw * .4, top), (x - tw * .4, top)], P.haze(P.TRUNK, depth), None)
                line(c, [(x - tw * .2, y0 - 10), (x - tw * .1, top + 20)], P.haze(P.LEAF_LIT, depth), 2, .4)
                line(c, [(x, top + 30), (x - 40, top - 6)], P.haze(P.TRUNK, depth), tw * .6)
                line(c, [(x, top + 30), (x + 44, top)], P.haze(P.TRUNK, depth), tw * .6)
                _crown(c, x, top - 8, 110 + 30 * h01(j, seed), depth)
            _crown(c, x, y0 - r * .3, r, depth)
        rect(c, 0, y0 - 5, W, 60, P.haze(P.LEAF_DARK, depth))
        for j in range(int(30 * W / 1080)):   # lớp lá lấm tấm tạo chất
            x = (j * 137 + layer * 53) % W
            oval(c, x, y0 - 40 - 50 * h01(j, layer), 14, 8, P.haze(P.LEAF_LIT, depth), .5)


def savanna(c, ground, t, seed=5):
    """Thảo nguyên: đồi khô xa, cây keo dù có tán phẳng 3 sắc, cỏ khô."""
    W, H = size(c)
    poly(c, [(x, ground - 50 - 30 * math.sin(x * .004 + seed)) for x in range(-20, W + 21, 30)] + [(W, ground + 40), (0, ground + 40)],
         P.haze(P.MEADOW_FAR, .45))
    wash(c, ground - 20, ground + 60, [P.haze(P.MEADOW, .3), P.MEADOW_FAR])
    for x, s, depth in ((W * .70, 1.0, .1), (W * .9, .7, .35), (W * .12, .55, .45)):
        y = ground
        trunk = P.haze(P.WOOD_EDGE, depth)
        line(c, [(x, y), (x - 6, y - 120 * s), (x + 10, y - 200 * s)], trunk, 14 * s)
        line(c, [(x - 4, y - 120 * s), (x - 70 * s, y - 170 * s)], trunk, 8 * s)
        for dy, rx, col in ((-206, 175, P.LEAF_DARK), (-218, 150, P.LEAF_MID), (-228, 95, P.LEAF_LIT)):
            oval(c, x + 6, y + dy * s, rx * s, rx * s * .2, P.haze(col, depth))


# ---------------------------------------------------------------- nước & bờ
def river_plane(c, top, t, kind="clear", x0=0, x1=None, bottom=None):
    """Mặt nước phối cảnh: xa sáng (phản trời), gần tối; gợn xa ngắn/dày, gần dài/thưa."""
    W, H = size(c)
    x1 = W if x1 is None else x1
    bottom = H if bottom is None else bottom
    a, b = {"clear": (P.RIVER, P.RIVER_DEEP), "murky": (P.MURKY, P.MURKY_DEEP), "silt": (P.SILT, P.SILT_DEEP),
            "night": (P.night(P.MURKY, .7), P.NIGHT_TOP)}[kind]
    wash(c, top, bottom, [P.haze(a, .5), a, b], x0, x1)
    for j in range(46):
        q = (j % 23) / 23
        y = top + (bottom - top) * q ** 1.6 + 6
        ln = 16 + 120 * q
        x = x0 + ((j * 211 + t * (10 + 30 * q)) % (x1 - x0 + 200)) - 100
        line(c, [(x, y), (x + ln, y)], P.RIVER_LIT if kind != "night" else P.SKY_MID, 1.5 + 3 * q, .32 + .2 * h01(j))
    line(c, [(x0, top + 2), (x1, top + 2)], P.FOAM, 3, .55)
    g = ca.LinearGradient(0, top, 0, top + (bottom - top) * .45)   # ánh trời phản chiếu gần chân trời
    g.add_color_stop_rgba(0, *_rgb(P.SKY_LOW), .35); g.add_color_stop_rgba(1, *_rgb(P.SKY_LOW), 0)
    c.rectangle(x0, top, x1 - x0, (bottom - top) * .45); c.set_source(g); c.fill()


def bank(c, top_pts, shore_pts, kind="soil", seed=2):
    """Bờ đất 2.5D: mặt trên phẳng (sáng) + dải mặt cắt dọc mép nước (tối, có vân lớp) + vệt ướt.
    top_pts: viền trên từ trái sang tới mép; shore_pts: mép nước từ đó đi xuống đáy khung."""
    W, H = size(c)
    topc, mid, face = {"soil": (P.SOIL_TOP, P.SOIL, P.SOIL_FACE), "sand": (P.SAND_TOP, P.SAND, P.SAND_FACE)}[kind]
    body = list(top_pts) + list(shore_pts) + [(0, H)]
    wash_clip(c, body, top_pts[0][1] - 10, H, [topc, mid, P.shade(mid, -.12)])
    th = 34   # độ dày mặt cắt nhìn thấy
    outer = [(x + th * (1 - i / len(shore_pts) * .5), y + 10) for i, (x, y) in enumerate(shore_pts)]
    shape(c, list(shore_pts) + list(reversed(outer)), face, P.INK, 3)
    for k in range(1, 3):
        line(c, [(x + th * k / 3, y + 4) for x, y in shore_pts], P.SOIL_DARK, 2, .45)
    line(c, [(x + 3, y + 14) for x, y in outer], P.FOAM, 3, .55)
    line(c, list(top_pts) + [shore_pts[0]], P.shade(topc, .35), 5, .85)
    line(c, shore_pts, P.shade(topc, .45), 3, .9)
    for j in range(90):   # hạt đất/sỏi ổn định, chỉ trong mặt trên
        x = (j * 97 + seed * 13) % 620
        y = top_pts[0][1] + 20 + (j * 131) % max(1, int(H - top_pts[0][1] - 20))
        if x < shore_pts[0][0] - 40 - (y - top_pts[0][1]) * .2:
            dot(c, x, y, 1.6 + j % 3, P.SOIL_DARK if kind == "soil" else P.SAND_FACE, .3)


def wash_clip(c, pts, y0, y1, cols):
    c.save(); c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path(); c.clip()
    wash(c, y0, y1, cols)
    c.restore()


def stone(c, x, y, r, depth=0.0):
    pts = [(x + r * (1 + .15 * math.sin(k * 3.1)) * math.cos(k * math.tau / 8),
            y + r * .6 * (1 + .12 * math.cos(k * 2.3)) * math.sin(k * math.tau / 8)) for k in range(8)]
    contact_shadow(c, x + 4, y + r * .5, r * 1.1, .35)
    shape(c, pts, P.haze(P.STONE, depth), P.INK, 3)
    poly(c, [pts[4], pts[5], pts[6], (x, y - r * .1)], P.haze(P.STONE_LIT, depth), .9)
    poly(c, [pts[0], pts[1], pts[2], (x + r * .1, y + r * .1)], P.haze(P.STONE_DARK, depth), .6)


def tuft(c, x, y, s=1.0, dry=False):
    col, hi = (P.MEADOW_FAR, P.SAND_TOP) if dry else (P.FERN, P.LEAF_LIT)
    for k in range(7):
        a = -1.25 + k * .42
        line(c, [(x, y), (x + math.sin(a) * 40 * s, y - math.cos(a) * (55 + 25 * (k % 2)) * s)], col, 5 * s)
    line(c, [(x - 6, y), (x + 14 * s, y - 50 * s)], hi, 3 * s, .8)


def roots(c, x, y, s=1.0):
    for dx, w in ((-30, 18), (25, 14), (60, 10)):
        line(c, [(x, y - 120 * s), (x + dx * .4 * s, y - 40 * s), (x + dx * s, y)], P.WOOD_EDGE, w * s)
        line(c, [(x - 3, y - 118 * s), (x + dx * .4 * s - 3, y - 42 * s)], P.WOOD_DARK, w * s * .35, .6)


def fronds(c, x, y, s=1.0, side=1):
    """Lá tiền cảnh ở góc khung (tạo chiều sâu gần nhất)."""
    for k in range(6):
        a = (2.25 + k * .26) if side > 0 else (math.pi - 2.25 - k * .26)
        x1, y1 = x + 300 * s * math.cos(a), y + 300 * s * math.sin(a)
        mx, my = (x + x1) / 2, (y + y1) / 2
        shape(c, [(x, y), (mx + 34 * s, my - 40 * s), (x1, y1), (mx - 22 * s, my + 32 * s)], P.LEAF_DARK if k % 2 else P.PINE, P.INK, 3)
        line(c, [(x, y), (x1, y1)], P.LEAF_MID, 2, .9)


# ---------------------------------------------------------------- lán nghiên cứu
def deck(c, top, t, vp=None):
    """Sàn gỗ phối cảnh: ván hội tụ về điểm tụ, ván xen sắc, mép trước có độ dày."""
    W, H = size(c)
    vx = W * .5 if vp is None else vp
    wash(c, top, H, [P.WOOD, P.shade(P.WOOD, -.08), P.WOOD_DARK])
    for j in range(-9, 11):
        x_far = vx + j * 70
        x_near = vx + j * 230
        tone = P.WOOD_LIT if j % 2 else P.WOOD
        poly(c, [(x_far, top), (x_far + 70, top), (x_near + 230, H), (x_near, H)], tone, .25)
        line(c, [(x_far, top), (x_near, H)], P.WOOD_EDGE, 2.5, .6)
    for y in (top + 70, top + 190, top + 360, top + 580):
        line(c, [(0, y), (W, y)], P.WOOD_EDGE, 1.6, .3)
    for j in range(60):   # vân gỗ + mắt gỗ ổn định, dày dần về phía gần
        q = (j % 12) / 12
        y = top + (H - top) * (.08 + .9 * q * q)
        x = (j * 173) % W
        ln = 30 + 120 * q
        line(c, [(x, y), (x + ln * .5, y - 2 - 3 * q), (x + ln, y)], P.WOOD_EDGE, 1 + 2 * q, .28)
        if j % 7 == 0:
            oval(c, x + ln * .6, y + 4, 5 + 8 * q, 3 + 4 * q, P.WOOD_DARK, .5)
    g = ca.RadialGradient(W * .35, top + (H - top) * .35, 10, W * .35, top + (H - top) * .35, W * .7)
    g.add_color_stop_rgba(0, *_rgb(P.SUN_GLOW), .22); g.add_color_stop_rgba(1, *_rgb(P.SUN_GLOW), 0)
    c.rectangle(0, top, W, H - top); c.set_source(g); c.fill()   # nắng loang trên sàn
    rect(c, 0, top - 18, W, 18, P.WOOD_LIT)
    line(c, [(0, top - 18), (W, top - 18)], P.IVORY, 3, .5)
    line(c, [(0, top), (W, top)], P.WOOD_EDGE, 3, .8)


def tarp_camp(c, roof_y, ground, t):
    """Mái bạt có mặt dưới tối hơn (khối), cột gỗ 3 sắc, dây néo."""
    W, H = size(c)
    shape(c, [(-30, roof_y), (W + 30, roof_y - 22), (W - 20, roof_y + 96), (20, roof_y + 112)], P.CANVAS, P.INK, 5)
    poly(c, [(20, roof_y + 112), (W - 20, roof_y + 96), (W - 30, roof_y + 120), (30, roof_y + 136)], P.CANVAS_DARK)
    for j in range(9):
        line(c, [(40 + j * W / 9, roof_y + 2), (58 + j * W / 9, roof_y + 104)], P.CANVAS_LIT, 3, .5)
    for x in (70, W - 70):
        shape(c, [(x - 13, roof_y + 120), (x + 13, roof_y + 118), (x + 15, ground + 4), (x - 15, ground + 4)], P.WOOD, P.INK, 4)
        line(c, [(x - 6, roof_y + 124), (x - 6, ground)], P.WOOD_LIT, 4, .7)
        contact_shadow(c, x, ground + 4, 40)
    line(c, [(70, roof_y + 120), (-40, ground - 200)], P.ROPE, 3, .8)
    line(c, [(W - 70, roof_y + 118), (W + 40, ground - 200)], P.ROPE, 3, .8)


def board(c, x, y, w, h, ground):
    """Bảng sơ đồ có độ dày (cạnh phải + cạnh dưới), khung vát sáng/tối, giá ba chân, bóng đổ lên sàn."""
    d = 16
    poly(c, [(x + 40, ground + 2), (x + w + 30, ground + 2), (x + w + 120, ground + 40), (x + 120, ground + 40)], P.INK, .12)
    for lx, rx in ((x + 60, x + 50), (x + w - 60, x + w - 40)):
        shape(c, [(lx - 9, y + h), (lx + 9, y + h), (rx + 18, ground), (rx + 2, ground)], P.WOOD, P.INK, 3)
        contact_shadow(c, rx + 10, ground, 22)
    shape(c, [(x + w + 16, y - 16), (x + w + 16 + d, y - 6), (x + w + 16 + d, y + h + 26), (x + w + 16, y + h + 16)], P.WOOD_DARK, P.INK, 3)
    shape(c, [(x - 16, y + h + 16), (x + w + 16, y + h + 16), (x + w + 16 + d, y + h + 26), (x - 6, y + h + 26)], P.WOOD_EDGE, P.INK, 3)
    shape(c, [(x - 16, y - 16), (x + w + 16, y - 16), (x + w + 16, y + h + 16), (x - 16, y + h + 16)], P.WOOD, P.INK, 4)
    line(c, [(x - 12, y + h + 12), (x - 12, y - 12), (x + w + 12, y - 12)], P.WOOD_LIT, 4, .9)
    rect(c, x, y, w, h, P.PAPER)
    for k in range(1, 16):
        line(c, [(x + k * w / 16, y), (x + k * w / 16, y + h)], P.PAPER_GRID, 1.5, .8)
        line(c, [(x, y + k * h / 16), (x + w, y + k * h / 16)], P.PAPER_GRID, 1.5, .8)
    wash(c, y, y + 40, [P.shade(P.PAPER, -.08), P.PAPER], x, x + w)
    for cx in (x + 40, x + w - 40):
        rect(c, cx - 16, y - 26, 32, 20, P.STONE_DARK)
        line(c, [(cx - 12, y - 22), (cx + 12, y - 22)], P.STONE_LIT, 2, .8)


def tank(c, x, y, w, h, t, water_kind="clear"):
    """Bể kính hộp: mặt sau, khối nước có đáy cát, ánh sáng gợn đáy, mặt trước phản chiếu, nắp viền."""
    d = 26
    poly(c, [(x + d, y - d), (x + w + d, y - d), (x + w + d, y + h - d), (x + d, y + h - d)], P.GLASS, .35)
    wl = y + h * .2
    wash(c, wl, y + h, [P.RIVER, P.RIVER_DEEP] if water_kind == "clear" else [P.MURKY, P.MURKY_DEEP], x, x + w)
    poly(c, [(x, wl), (x + w, wl), (x + w + d, wl - d), (x + d, wl - d)], P.RIVER_LIT, .55)
    oval(c, x + w * .5, y + h - 10, w * .48, 12, P.SAND, .9)
    for j in range(6):
        line(c, [(x + 20 + j * w / 6 + 8 * math.sin(t * 2 + j), y + h - 30), (x + 44 + j * w / 6, y + h - 26)], P.FOAM, 2, .45)
    return (x, y, w, h, d)


def tank_front(c, box):
    x, y, w, h, d = box
    line(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], P.INK, 5)
    line(c, [(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], P.INK, 3, .8)
    line(c, [(x, y), (x + d, y - d), (x + w + d, y - d)], P.INK, 3, .8)
    line(c, [(x + 18, y + 16), (x + 40, y + h - 20)], P.WHITE, 5, .4)
    line(c, [(x + 52, y + 16), (x + 60, y + h * .4)], P.WHITE, 3, .3)


def table(c, x0, x1, top, ground):
    shape(c, [(x0, top), (x1, top), (x1 + 20, top + 14), (x0 + 20, top + 14)], P.WOOD_LIT, P.INK, 4)
    shape(c, [(x0, top + 14), (x1 + 20, top + 14), (x1 + 20, top + 40), (x0, top + 40)], P.WOOD, P.INK, 4)
    for x in (x0 + 30, x1 - 10):
        shape(c, [(x - 9, top + 40), (x + 9, top + 40), (x + 11, ground), (x - 7, ground)], P.WOOD_DARK, P.INK, 3)
        contact_shadow(c, x, ground, 26)


def crate(c, x, y, w, h):
    """Thùng gỗ đặt trên đất: mặt trước + nóc + cạnh bên."""
    d = 18
    contact_shadow(c, x + w / 2, y + h, w * .7)
    shape(c, [(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], P.WOOD_LIT, P.INK, 3)
    shape(c, [(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], P.WOOD_DARK, P.INK, 3)
    shape(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], P.WOOD, P.INK, 4)
    for k in (1, 2):
        line(c, [(x, y + k * h / 3), (x + w, y + k * h / 3)], P.WOOD_EDGE, 3)


def sign_post(c, x, ground, top, w, h, lines):
    """Bảng cảnh báo vàng chân gỗ trên ván trượt, có độ dày và bóng."""
    from incursion_sets import txt
    contact_shadow(c, x + w / 2, ground, w * .7)
    shape(c, [(x, ground - 10), (x + w - 30, ground - 10), (x + w - 40, ground + 6), (x + 8, ground + 6)], P.WOOD, P.INK, 4)
    for xx in (x + 35, x + w - 65):
        shape(c, [(xx - 6, ground - 10), (xx + 6, ground - 10), (xx + 6, top + h), (xx - 6, top + h)], P.WOOD_DARK, P.INK, 3)
    shape(c, [(x + w - 20, top + 8), (x + w - 8, top + 16), (x + w - 8, top + h + 12), (x + w - 20, top + h)], P.AMBER_DARK, P.INK, 3)
    shape(c, [(x - 40, top), (x + w - 20, top), (x + w - 20, top + h), (x - 40, top + h)], P.YELLOW, P.INK, 5)
    for j in range(int((w + 20) / 32)):
        line(c, [(x - 40 + j * 32, top + h), (x - 20 + j * 32, top + h - 20)], P.INK, 6, .9)
    for k, (s, sz) in enumerate(lines):
        txt(c, s, x + w / 2 - 30, top + 50 + k * 55, sz, P.INK, w + 14)


def depth_grade(c, wide=False):
    """Lớp gradient chiều sâu chung cho mọi nền (ngắn và dài): sương ấm quanh đường chân trời,
    tiền cảnh tối dần về mép dưới, trời đậm nhẹ ở mép trên. Nhẹ tay để không đổi bố cục."""
    W, H = (1920, 1080) if wide else (1080, 1920)
    hz = H * (.52 if not wide else .55)
    g = ca.LinearGradient(0, hz - H * .12, 0, hz + H * .10)
    for k, a in ((0, 0), (.5, .16), (1, 0)):
        g.add_color_stop_rgba(k, *_rgb(P.HAZE), a)
    c.rectangle(0, hz - H * .12, W, H * .22); c.set_source(g); c.fill()
    g = ca.LinearGradient(0, H * .72, 0, H)
    g.add_color_stop_rgba(0, *_rgb(P.INK), 0); g.add_color_stop_rgba(1, *_rgb(P.INK), .16)
    c.rectangle(0, H * .72, W, H * .28); c.set_source(g); c.fill()
    g = ca.LinearGradient(0, 0, 0, H * .18)
    g.add_color_stop_rgba(0, *_rgb(P.SKY_TOP), .18); g.add_color_stop_rgba(1, *_rgb(P.SKY_TOP), 0)
    c.rectangle(0, 0, W, H * .18); c.set_source(g); c.fill()
