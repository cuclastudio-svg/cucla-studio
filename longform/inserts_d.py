"""Cận cảnh Tập 4 · Rãnh Vọng."""
from math import cos, pi, sin
import random

import cairocffi as ca
from visual_v22.engine import fill, oval, rgb, stroke
from longform.inserts import GOLD, ORANGE, TIN, TOP, W, H, WHITE, actor, back, big, door, glow, hand, insert, person, rect, text
from longform.inserts_b import BLUE, DAU, INK, LAM, MAM, board, ez, hand_tip, lined, stars
from longform.inserts_c import SKY, sand, sky

GREEN = rgb("#9BE08A")


def screen(c, x=160, y=120, w=1300, h=760):
    """Máy đo của chị Lam: vỏ xám, màn hình tối, loa nhỏ bên phải."""
    rect(c, x - 40, y - 40, w + 380, h + 80, "#3B4350", 12); rect(c, x, y, w, h, "#0E1820", 8)
    [stroke(c, [(x, yy), (x + w, yy)], rgb("#1E3140"), 3) for yy in range(y + 90, y + h, 90)]
    sx, sy = x + w + 170, y + h / 2; oval(c, sx, sy, 130, 130, rgb("#2A2F38"), 8)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j <= 10: oval(c, sx + i * 32, sy + j * 32, 9, 9, rgb("#14171C"), 0)
    return sx, sy


@insert("meter_0940", "meter_1027", "meter_1335", "meter_2038", "meter_0940_h", "meter_1027_h", "meter_1335_h", live=True)
def meter_t4(c, t, k, name):
    if name.endswith("_h"): name, t, k = name[:-2], t + 9, 1.0
    """Màn hình máy đo: đường tín hiệu nhô lên, số dừng ở 47 Hz, đồng hồ góc màn hình; loa rung khi tiếng ù lên."""
    clk = {"meter_0940": ("09:39", "09:40"), "meter_1027": ("10:26", "10:27"), "meter_1335": ("13:34", "13:35"), "meter_2038": ("20:37", "20:38")}[name]
    hi = {"meter_0940": .55, "meter_1027": .9, "meter_1335": .95, "meter_2038": .9}[name]
    back(c, "#55606B", "#3E4852"); sx, sy = screen(c)
    u = ez(k, .25, .45); clock = clk[1] if k > .22 else clk[0]
    P = [(190 + i * 12.5, 760 - (520 * hi * u) * max(0, sin(i * .045)) ** 2 * (i / 100) - 16 * sin(i * .7 + t * 6)) for i in range(101)]; stroke(c, P, GREEN, 8)
    v = int(47 * u); big(c, f"{v} Hz", 1240, 230, 110, "9BE08A" if v < 47 else "FFC400", 1)
    big(c, clock, 330, 210, 70, "FFC400" if k > .22 else "9FB3C2", 1, "l", "inter")
    if u > .3:
        for i in range(3):
            q = (t * 1.4 + i / 3) % 1; c.arc(sx, sy, 140 + 160 * q, -1.0, 1.0); c.set_source_rgba(1, .85, .4, (1 - q) * .7 * u); c.set_line_width(9); c.stroke()


@insert("notebook47", "notebook47b", "notebook47_h", "notebook47b_h", live=True)
def notebook47(c, t, k, name):
    if name.endswith("_h"): name, t, k = name[:-2], t + 9, 1.0
    """Sổ chị Lam: ba mốc giờ tiếng ù, ngoặc 47 phút; bản b thêm dòng nét đứt 10:27?"""
    board(c); rect(c, 420, 90, 1080, 900, "#FBF8F0", 9, -.02); lined(c) if False else None
    big(c, "TIẾNG Ù", 960, 200, 64, "6A4BA0")
    for i, tm in enumerate(("08:06", "08:53", "09:40")):
        a = ez(t, .2 + .45 * i, .4)
        if a: big(c, tm, 760, 340 + i * 150, 110, "26313D", a, "l", "inter")
    for i in range(2):
        a = ez(t, 1.7 + .4 * i, .4)
        if a:
            y = 360 + i * 150; stroke(c, [(1120, y), (1160, y), (1160, y + 150), (1120, y + 150)], rgb("#C9553C"), 7); big(c, "47 phút", 1190, y + 92, 52, "C9553C", a, "l", "inter")
    if name == "notebook47b":
        a = ez(t, .4, .5); c.set_dash([22, 16]); c.rectangle(740, 770, 380, 140); c.set_source_rgba(*rgb("#2F5C8A"), a); c.set_line_width(6); c.stroke(); c.set_dash([]); big(c, "10:27?", 760, 880, 110, "2F5C8A", a, "l", "inter")


@insert("obs_flash", "obs_night", live=True)
def obs_flash(c, t, k, name):
    """Đồi sau làng, đài quan sát trên đỉnh: ô cửa sổ nhấp sáng một lần. Bản đêm thấp thoáng bóng người."""
    night = name == "obs_night"
    if night:
        back(c, "#0B1424", "#0B1424"); stars(c, t, 900)
    else:
        sky(c, SKY, 700)
    fill(c, [(-20, 1100), (-20, 820), (500, 600), (900, 480), (1300, 560), (1940, 760), (1940, 1100)], rgb("#101C2C" if night else "#6E8A5C"), 8)
    rect(c, 800, 300, 240, 200, "#26313D" if night else "#E6DCC8", 8); fill(c, [(780, 300), (920, 200), (1060, 300)], rgb("#3A4658" if night else "#9C5A3C"), 8)
    oval(c, 920, 210, 60, 40, rgb("#B8C4CC"), 6)
    on = 1 if .35 < k < .5 or (night and .35 < k < .62) else 0
    rect(c, 850, 340, 90, 80, "#FFE27A" if on else ("#3A4658" if night else "#8FA4B4"), 5); glow(c, 895, 380, 300, (1, .9, .5), .9 * on)
    if on and night:
        oval(c, 895, 358, 14, 14, rgb("#26313D"), 0); fill(c, [(875, 420), (880, 375), (910, 375), (915, 420)], rgb("#26313D"), 0)
    if night: stroke(c, [(0, 900), (W, 900)], rgb("#1B2A3E"), 4)


@insert("trench_map", live=True)
def trench_map(c, t, k, name):
    """Hải đồ: đường bờ, các đường độ sâu dồn sát lại ở Rãnh Vọng; chị Lam khoanh vòng đỏ."""
    board(c); rect(c, 220, 110, 1480, 860, "#EAF1EE", 9)
    fill(c, [(230, 120), (700, 120), (640, 260), (480, 330), (300, 420), (230, 420)], rgb("#D9C9A3"), 6); big(c, "LÀNG", 330, 230, 44, "6A5A40", 1, "l")
    for i in range(7):
        r = 120 + i * 95; c.save(); c.translate(380, 300); c.arc(0, 0, r, -.1, 1.75); c.restore(); c.set_source_rgba(.3, .5, .65, .6); c.set_line_width(4); c.stroke()
    cx, cy = 1280, 600
    for i in range(9):
        c.save(); c.translate(cx, cy); c.scale(1, .55); c.arc(0, 0, 60 + i * 26, 0, 2 * pi); c.restore(); c.set_source_rgba(.12, .3, .45, .85); c.set_line_width(4); c.stroke()
    big(c, "RÃNH VỌNG", cx, cy - 250, 54, "1E3A52")
    a = ez(k, .55, .3)
    if a:
        c.arc(cx, cy, 330, 0, 2 * pi * a); c.set_source_rgb(*rgb("#C9553C")); c.set_line_width(12); c.stroke()


@insert("silence_bar", "silence_bar_h", live=True)
def silence_bar(c, t, k, name):
    if name.endswith("_h"): t, k = t + 9, 1.0
    """Khoảng lặng sau mỗi lần tiếng ù: 8, 9, 8 giây; lần này cột kéo dài tới 15 giây."""
    back(c, "#55606B", "#3E4852"); screen(c)
    big(c, "KHOẢNG LẶNG", 330, 230, 56, "9FB3C2", 1, "l")
    for i, (s, col) in enumerate(((8, "4F7A8A"), (9, "4F7A8A"), (8, "4F7A8A"), (15, "FFC400"))):
        a = 1 if i < 3 else ez(t, .6, 2.4); w = 62 * s * a; y = 340 + i * 120
        rect(c, 330, y, max(4, w), 70, "#" + col, 0); big(c, f"{int(round(s * a))} giây", 360 + w, y + 52, 46, col if i == 3 else "9FB3C2", 1 if (i < 3 or a > .05) else 0, "l", "inter")


def cam_body(c):
    back(c, "#C4B292", "#A9987F"); rect(c, 230, 110, 1460, 860, "#2B3036", 16); rect(c, 300, 170, 1150, 740, "#111111", 6)
    oval(c, 1570, 420, 60, 60, rgb("#3D4048"), 8); oval(c, 1570, 640, 40, 40, rgb("#3D4048"), 8)


def hill_pic(c, x, y, w, h, night, stamp):
    c.save(); c.rectangle(x, y, w, h); c.clip()
    g = ca.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *rgb("#0B1424" if night else "#7FA6C8")); g.add_color_stop_rgb(1, *rgb("#22334A" if night else "#CFDCE2")); c.set_source(g); c.paint()
    fill(c, [(x, y + h), (x, y + h * .75), (x + w * .45, y + h * .45), (x + w, y + h * .7), (x + w, y + h)], rgb("#101C2C" if night else "#6E8A5C"), 5)
    bx, by = x + w * .45, y + h * .33; rect(c, bx - 50, by, 100, 80, "#26313D" if night else "#E6DCC8", 5); rect(c, bx - 25, by + 18, 34, 30, "#FFE27A", 3); glow(c, bx - 8, by + 33, 90, (1, .9, .5), .8)
    c.restore(); rect(c, x + w - 210, y + h - 66, 190, 50, "#000000", 0); big(c, stamp, x + w - 115, y + h - 28, 36, "FFC400", 1, "m", "inter")


@insert("cam_two", "cam_cap", "cam_two_h", live=True)
def cam_two(c, t, k, name):
    if name.endswith("_h"): name, t, k = name[:-2], t + 9, 1.0
    """Màn hình máy ảnh của anh Dấu: hai tấm ảnh đài quan sát có giờ chụp; bản cap: nắp ống kính chữ V ở bãi đá."""
    cam_body(c)
    if name == "cam_two":
        hill_pic(c, 320, 260, 540, 380, True, "22:42"); a = ez(t, .9, .4)
        if a: hill_pic(c, 890, 260, 540, 380, False, "10:27")
        big(c, "TỐI QUA", 590, 700, 44, "FFFFFF", 1); big(c, "SÁNG NAY", 1160, 700, 44, "FFFFFF", a)
        b = ez(t, 2.0, .4)
        if b:
            for xx in (590, 1160): c.arc(xx - 20, 400, 70, 0, 2 * pi * b); c.set_source_rgb(*GOLD); c.set_line_width(8); c.stroke()
    else:
        c.save(); c.rectangle(310, 180, 1130, 720); c.clip(); sand(c, 160); fill(c, [(500, 900), (640, 700), (900, 660), (1100, 760), (1200, 900)], rgb("#857C77"), 8)
        oval(c, 880, 760, 90, 90, rgb("#26313D"), 8); big(c, "V", 880, 795, 100, "E6E6E6"); c.restore()
        c.arc(880, 760, 140, 0, 2 * pi * ez(t, .5, .5)); c.set_source_rgb(*GOLD); c.set_line_width(10); c.stroke()


@insert("towel_boat", "towel_boat_h", live=True)
def towel_boat(c, t, k, name):
    if name.endswith("_h"): t = t + 9
    """Bác Tín gấp chiếc khăn vuông thành hình con thuyền; tay Cục Lạ gấp chiếc thứ hai bên cạnh."""
    board(c)
    q = ez(t, .3, 2.4)
    for i, (x, sk, sl) in enumerate(((620, TIN, ORANGE), (1300, WHITE, None))):
        p = q if i == 0 else ez(t, 1.6, 2.0); y = 600; c.save(); c.translate(x, y); c.scale(1.5, 1.5); c.translate(-x, -y)
        w = 420 - 120 * p; top = 140 * p
        fill(c, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 80 * p, y + 160), (x - w / 2 + 80 * p, y + 160)], rgb("#F3E9D6"), 8)
        if p > .4: fill(c, [(x - 30, y), (x, y - top), (x + 30, y)], rgb("#E8DCC4"), 8)
        stroke(c, [(x - w / 2 + 20, y + 40), (x + w / 2 - 20, y + 40)], rgb("#C9553C"), 6); c.restore()
        hx = x + (300 if i == 0 else 280); hand(c, [(hx + 500, 1250), (hx + 240, 1000), (hx, 760 - 40 * sin(t * 3 + i))], sk, sl, 1.0)


@insert("hand_fade", "hand_back", "hand_fade_h", live=True)
def hand_fade(c, t, k, name):
    if name.endswith("_h"): name, t = name[:-2], t + 9
    """Bàn tay Cục Lạ đặt trên mặt bàn, nhạt dần, nhìn xuyên thấy vân gỗ. Bản back: rõ lại."""
    board(c); [stroke(c, [(0, y), (W, y + 10 * sin(y))], rgb("#8A6A3E"), 4) for y in range(560, 1080, 70)]
    a = 1 - .75 * ez(t, .4, 2.6) if name == "hand_fade" else .25 + .75 * ez(t, .3, 2.6)
    im = ca.ImageSurface(ca.FORMAT_ARGB32, W, H); g = ca.Context(im); g.set_line_cap(1); g.set_line_join(1)
    hand(g, [(1700, 1400), (1300, 1000), (960, 640)], WHITE, None, 2.6)
    c.set_source_surface(im, 0, 0); c.paint_with_alpha(a)
    if name == "hand_fade" and a < .7:
        r = random.Random(3)
        for _ in range(18):
            x, y = 960 + r.gauss(0, 120), 700 + r.gauss(0, 90) - 60 * ((t * .5 + r.random()) % 1); oval(c, x, y, 6, 6, (1, 1, 1), 0)


@insert("clock_1335", live=True)
def clock_1335(c, t, k, name):
    """Đồng hồ trên tường chỉ 1 giờ 35; bên dưới, máy đo trên kệ kim nhích lên."""
    back(c, "#9FB0B8", "#8A9BA3", 860); cx, cy = 760, 420; oval(c, cx, cy, 260, 260, rgb("#FBF8F0"), 10)
    for i in range(12): oval(c, cx + 220 * cos(i * pi / 6), cy + 220 * sin(i * pi / 6), 10, 10, INK, 0)
    hh = -pi / 2 + (1 + 35 / 60) * pi / 6; mm = -pi / 2 + 35 / 60 * 2 * pi
    stroke(c, [(cx, cy), (cx + 130 * cos(hh), cy + 130 * sin(hh))], INK, 16); stroke(c, [(cx, cy), (cx + 200 * cos(mm), cy + 200 * sin(mm))], INK, 10)
    rect(c, 1220, 600, 520, 300, "#3B4350", 10); rect(c, 1260, 640, 440, 200, "#0E1820", 6); u = .3 + .6 * ez(t, .4, 1.6)
    ang = pi + u * pi; stroke(c, [(1480, 820), (1480 + 150 * cos(ang), 820 + 150 * sin(ang))], rgb("#FFC400"), 8)


@insert("door_dust", live=True)
def door_dust(c, t, k, name):
    """Chân cầu thang hải đăng, cửa sắt đóng; lớp bụi trên khe cửa rung lên, rơi lả tả."""
    z = 1.08; c.save(); c.translate(960, 600); c.scale(z, z); c.translate(-960, -600); door(c); c.restore()
    c.set_source_rgba(0, 0, 0, .35); c.paint()
    sh = 3 * sin(t * 40) * ez(t, 1.0, .3)
    r = random.Random(5)
    for i in range(70):
        x = 700 + r.random() * 520; y0 = 250 + r.random() * 30; d = ((t - 1.0) * .4 + r.random()) % 1 if t > 1.0 else 0
        oval(c, x + sh, y0 + 600 * d, 3 + r.random() * 3, 3 + r.random() * 3, (.85, .82, .75), 0)
    big(c, "21:25", 1700, 140, 60, "FFC400", ez(t, .3, .4), "m", "inter")


@insert("diary4", live=True)
def diary4(c, t, k, name):
    """Sổ nhỏ của Cục Lạ: dòng chữ 'Hôm nay bà Mầm hát cho mình.' và hình thuyền khăn."""
    board(c, True); rect(c, 360, 120, 1200, 840, "#FBF8F0", 9, .01)
    big(c, "Hôm nay bà Mầm", 960, 400, 80, "2F4A6A", ez(t, .2, .6)); big(c, "hát cho mình.", 960, 520, 80, "2F4A6A", ez(t, .8, .6))
    a = ez(t, 1.6, .6)
    if a:
        fill(c, [(780, 700), (1140, 700), (1080, 800), (840, 800)], rgb("#E8DCC4"), 7); fill(c, [(930, 700), (960, 620), (990, 700)], rgb("#E8DCC4"), 7)
        for i in range(3): oval(c, 1240 + i * 60, 680 - i * 50, 14, 11, rgb("#2F4A6A"), 0); stroke(c, [(1254 + i * 60, 680 - i * 50), (1254 + i * 60, 620 - i * 50)], rgb("#2F4A6A"), 5)


TOP.update({"towel_boat"})
