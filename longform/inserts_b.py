"""Cận cảnh đạo cụ, kho 2 (từ Tập 2). Cùng luật với inserts.py: hàm (c, t giây, k tiến độ 0..1), @insert("tên").
Dùng lại được cho mọi tập: ảnh chụp, máy ghi âm, sổ, đồng hồ, chìa, ký ức xanh (mem_*), phai ký ức (forget)."""
from functools import lru_cache
from math import cos, pi, sin
import random

import cairocffi as ca
from visual_v22 import engine as E, stage as S, world
from visual_v22.engine import fill, oval, rgb, stroke
from longform.inserts import (GOLD, H, ORANGE, REG, SPOT, TIN, TOP, W, WHITE, actor, back, big, carve, far_light, glow, hand, insert, keyshape, lighthouse, night_sea, notes, paper, person, rect, text, wall)

INK, LAM, DAU, VIEN, MAM, SKIN2 = world.INK, "#7B4FA6", "#F2B21C", "#2740A6", "#8A9B2C", "#F2B98C"
BLUE = (.45, .80, 1)
ez = lambda t, a, d: E.ease(min(1, max(0, (t - a) / d)))
TOP |= {"kettle", "net", "net2", "pull", "lenscap", "key_tag", "strip", "strip2", "groove", "tide", "chair_wipe", "scope_stop", "boat_rise", "diary", "clock_open", "boatdraw", "porridge"}


def scaled(c, name, t, k, x, y, w):
    """Vẽ một cận cảnh khác thu nhỏ vào ô (x, y, rộng w)."""
    s = w / W; c.save(); c.rectangle(x, y, w, w * H / W); c.clip(); c.translate(x, y); c.scale(s, s); REG[name](c, t, k, name); c.restore()


@lru_cache(8)
def _room(place, kind, when):
    v = dict(scene=place, when=when, cast=["tin", "cucla", "lam"]); pos = S.stand(v); cam = S.camera(v, pos, kind, "cucla", "tin", "long"); key = ("ins", place, kind, when); S.plate.cams[key] = cam; bg, pen, objs = S.plate.__wrapped__(place, key, "long"); c = pen.c
    for z, fn in objs:
        if z > 700:
            fn()
    S.tint(c, W, H, when, True); return bg


def room(c, place="lamp", kind="wide", when="day", z=1.0):
    c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960, -540); c.set_source_surface(_room(place, kind, when)); c.paint(); c.restore()


def blueish(c, a=1.0):
    """Ký ức: rút hết màu, phủ xanh biển đêm."""
    c.save(); c.set_operator(ca.OPERATOR_HSL_COLOR); c.set_source_rgba(.22, .42, .62, a); c.paint(); c.restore(); c.set_source_rgba(.03, .09, .20, .42 * a); c.paint()


def rain(c, t, n=120, a=.35):
    r = random.Random(4); c.set_source_rgba(.80, .92, 1, a); c.set_line_width(4)
    for i in range(n):
        v = 1300 + r.random() * 700; x = r.random() * 2200; y = (r.random() * 1300 + t * v) % 1300 - 120; c.move_to(x - y * .12, y); c.line_to(x - y * .12 - 9, y + 70); c.stroke()


def hand_tip(c, x, y, skin, ang=0.0, s=1.0, sleeve=None, arm=900):
    """Bàn tay chỉ một ngón; (x, y) = đầu ngón, tay kéo về hướng ang (rad)."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    w = 92; stroke(c, [(150, 24), (arm, 24)], INK, w + 20); stroke(c, [(150, 24), (arm, 24)], rgb(skin), w)
    if sleeve:
        stroke(c, [(330, 24), (arm, 24)], INK, w * 1.7 + 20); stroke(c, [(330, 24), (arm, 24)], rgb(sleeve), w * 1.7)
    oval(c, 158, 30, 78, 66, rgb(skin), 10); stroke(c, [(20, 0), (130, 6)], INK, 54); stroke(c, [(20, 0), (136, 6)], rgb(skin), 35)
    for i in range(3):
        stroke(c, [(104 + i * 6, 34 + i * 22), (150, 36 + i * 22)], INK, 8)
    c.restore()


def board(c, night=False):
    back(c, "#A5804F" if not night else "#5E4A38", "#86663C" if not night else "#3E3128"); [stroke(c, [(0, y), (W, y + 8)], rgb("#86663C" if not night else "#33281F"), 5) for y in range(120, 1080, 190)]


def flame(c, x, y, s=1.0):
    fill(c, [(x - 60 * s, y + 70 * s), (x + 60 * s, y + 70 * s), (x + 76 * s, y + 110 * s), (x - 76 * s, y + 110 * s)], rgb("#4A382B"), 7 * s); rect(c, x - 46 * s, y - 60 * s, 92 * s, 130 * s, "#FFE9A8", 7 * s); fill(c, [(x - 66 * s, y - 60 * s), (x + 66 * s, y - 60 * s), (x + 30 * s, y - 100 * s), (x - 30 * s, y - 100 * s)], rgb("#4A382B"), 7 * s); c.arc(x, y - 112 * s, 34 * s, pi, 2 * pi); c.set_source_rgb(*INK); c.set_line_width(9 * s); c.stroke(); fill(c, [(x - 18 * s, y + 40 * s), (x - 14 * s, y), (x, y - 34 * s), (x + 16 * s, y + 4 * s), (x + 16 * s, y + 40 * s)], rgb("#F5A623"), 0)


# ---------- đêm, radio và đèn
@insert("plug", live=True)
def plug(c, t, k, name):
    back(c, "#3A4A5C", "#1F2A38"); fill(c, [(-20, 430), (1940, 430), (1940, 1100), (-20, 1100)], rgb("#4E4238"), 9); [stroke(c, [(x, 430), (x - 260, 1100)], rgb("#3C322A"), 5) for x in range(60, 2400, 230)]; rect(c, 1330, 120, 190, 220, "#B9B3A6", 9); [oval(c, 1392 + i * 62, 230, 12, 12, INK) for i in range(2)]
    P = [(-40, 560), (260, 640), (420, 800), (640, 830), (830, 760)]; stroke(c, P, INK, 40); stroke(c, P, rgb("#2B2F38"), 22); rect(c, 820, 690, 210, 140, "#3D4048", 11, 8); [stroke(c, [(1030, 742 + d), (1120, 754 + d)], rgb("#C9CED6"), 20) for d in (0, 52)]; glow(c, 200, 420, 620, (1, .72, .30), .22 + .14 * abs(sin(t * 8)))


@insert("win_off", "win_dark", "win_on", live=True)
def win(c, t, k, name):
    """Đèn hải đăng vụt tắt rồi sáng lại, nhìn qua cửa sổ trạm."""
    on = t < 1.75 if name == "win_off" else False if name == "win_dark" else t > .55
    lighthouse(c, t if on else 0, k, "window_night")
    if not on:
        for x, y, w, h in ((938, 560, 944, 468), (938, 30, 944, 486), (46, 30, 880, 486), (46, 560, 880, 468)):
            c.rectangle(x + 38 if x > 900 else x, y, w - 46 if x > 900 else w, h); c.set_source_rgba(.015, .03, .07, .90); c.fill()
        fill(c, [(1348, 516), (1362, 216), (1372, 216), (1372, 164), (1400, 118), (1428, 164), (1428, 216), (1438, 216), (1452, 516)], (.03, .05, .09), 0)
    elif name == "win_on":
        c.set_source_rgba(1, .95, .75, max(0, .5 - (t - .55) * 1.6)); c.paint()


@insert("mic", live=True)
def mic(c, t, k, name):
    back(c, "#5A6C7C", "#3A4A5C", 760); rect(c, 1180, 250, 900, 560, "#5B4A3E", 11); oval(c, 820, 900, 190, 46, rgb("#3D4048"), 11); stroke(c, [(820, 890), (820, 620)], INK, 44); stroke(c, [(820, 890), (820, 620)], rgb("#6F7C86"), 26); rect(c, 740, 420, 160, 220, "#8E949C", 11); [stroke(c, [(752, 460 + i * 36), (888, 460 + i * 36)], INK, 6) for i in range(5)]
    q = ez(t, .1, .9); p = ez(t, 1.3, .8); x = 330 + 360 * q - 40 * ez(t, 2.4, .8); hand(c, [(-120, 1180), (x - 190, 830), (x, 640)], WHITE, None, 1.1)
    if p:
        hand(c, [(1000, -160), (x + 260 * (1 - p) + 130, 300), (x + 50 * (1 - p) + 6, 640 - 260 * (1 - p) - 44)], TIN, ORANGE, 1.25)


@insert("sill", "sill2", live=True)
def sill(c, t, k, name):
    """Đèn bàn đặt ở bệ cửa sổ, chụp đèn quay ra biển."""
    q = 1 if name == "sill2" else ez(t, 2.6, 1.2); back(c, "#2A3648", "#1B2433"); c.save(); c.rectangle(420, 70, 1180, 720); c.clip(); c.translate(250, -30); c.scale(.82, .82); night_sea(c, t, .06, 0); far_light(c, t, 1, pi + .35 + .35 * sin(t * .7), 1180); c.restore(); c.rectangle(420, 70, 1180, 720); c.set_source_rgb(*INK); c.set_line_width(44); c.stroke_preserve(); c.set_source_rgb(*rgb("#5B4A3E")); c.set_line_width(26); c.stroke(); stroke(c, [(1010, 70), (1010, 790)], rgb("#5B4A3E"), 20); rect(c, 340, 790, 1340, 76, "#7A5C3E", 11)
    x, y = 720 - 420 * (1 - q), 790 + 260 * (1 - q); glow(c, x + 130, y - 250, 560, (1, .78, .36), .62); oval(c, x, y - 8, 110, 26, rgb("#3D4048"), 9); stroke(c, [(x, y - 14), (x - 20, y - 190), (x + 60, y - 290)], INK, 34); stroke(c, [(x, y - 14), (x - 20, y - 190), (x + 60, y - 290)], rgb("#C9CED6"), 18); fill(c, [(x + 20, y - 330), (x + 90, y - 370), (x + 210, y - 250), (x + 80, y - 190)], rgb("#C9553C"), 11); oval(c, x + 142, y - 222, 48, 34, (1, .95, .7), 6)
    if name == "sill" and t < 5.4:
        u = ez(t, 4.2, 1.1); hand(c, [(x - 330 - 500 * u, y + 420), (x - 190 - 420 * u, y + 90), (x - 40 - 420 * u, y - 70 + 60 * u)], TIN, ORANGE, 1.2)


# ---------- bàn ăn sáng
@insert("table_set", live=True)
def table_set(c, t, k, name):
    from longform.inserts import bowl
    back(c, "#A9C2C8", "#93A4AB", 560); rect(c, 1220, 60, 420, 330, "#BFDCE8", 12); c.set_source_rgba(1, .93, .65, .26); c.move_to(1240, 80); c.line_to(1620, 80); c.line_to(1300, 1080); c.line_to(420, 1080); c.close_path(); c.fill()
    def cup(x, y, col):
        rect(c, x - 60, y - 130, 120, 140, col, 10); c.arc(x + 72, y - 62, 34, -1.4, 1.4); c.set_source_rgb(*INK); c.set_line_width(13); c.stroke()
    it = [(.0, lambda: bowl(c, 700, 720, 180, "#4F7F95", food=False)), (.9, lambda: bowl(c, 1260, 720, 180, "#C2694B", food=False)), (1.9, lambda: cup(440, 860, "#FFC400")), (2.8, lambda: cup(1530, 860, "#F3E8D0"))]
    for a, fn in it:
        q = ez(t, a, .5)
        if q:
            c.save(); c.translate(0, -90 * (1 - q)); fn(); c.restore()
    i = min(3, max(0, int((t + .1) / .95))); x = (700, 1260, 440, 1530)[i]; d = abs(sin((t + .1) / .95 * pi)); hand(c, [(x - 260, 1260), (x - 120, 1060), (x - 30, 900 - 60 * d)], WHITE, None, 1.0)


@insert("kettle", live=True)
def kettle(c, t, k, name):
    """Ấm còn nguội trên bàn; tiếng còi phát ra từ Bíp ngồi dưới gầm."""
    back(c, "#93A4AB", "#73868F"); rect(c, 80, 420, 1200, 56, "#A5804F", 11); [rect(c, x, 470, 50, 620, "#86663C", 10) for x in (130, 1180)]; fill(c, [(-20, 960), (1940, 960), (1940, 1100), (-20, 1100)], rgb("#8B7361"), 9); fill(c, [(480, 420), (450, 260), (530, 170), (690, 170), (770, 260), (740, 420)], rgb("#C9CED6"), 12); stroke(c, [(764, 320), (860, 230)], INK, 48); stroke(c, [(764, 320), (860, 230)], rgb("#C9CED6"), 28); c.arc(610, 180, 96, pi, 2 * pi); c.set_source_rgb(*INK); c.set_line_width(22); c.stroke(); oval(c, 610, 164, 26, 18, rgb("#3D4048"), 7)
    actor(c, "bip", "bip_happy" if int(t * 5) % 3 else "bip_look_up", 640, 1000, 400)
    for i in range(3):
        q = (t * 1.1 + i / 3) % 1; c.arc(430, 720, 60 + 240 * q, pi - .6, pi + .6); c.set_source_rgba(1, .77, 0, 1 - q); c.set_line_width(14); c.stroke()
    q = ez(t, 1.2, .5); person(c, "tin", "surprise", "surprise", 2160 - 600 * q, 1060, 2.5, -1)


def wall_pic(c, full=False):
    """Ảnh chụp bức tường trong phòng đèn (khung 1080×660, gốc ở giữa-trên như photo)."""
    c.rectangle(-540, -400, 1080, 660); c.save(); c.clip(); c.translate(-960, -600); wall(c); carve(c, "HẠNH — 10/1994", 960, 350 if full else 420, 96); notes(c, 960, 440 if full else 560)
    if full:
        carve(c, "CỤC LẠ", 960, 730, 150)
    c.restore(); c.rectangle(-540, -400, 1080, 660); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


@insert("wall_photo", "wall_photo1", live=True)
def wall_photo(c, t, k, name):
    board(c); q = ez(t, 0, .5) if name == "wall_photo" else 1; c.save(); c.translate(0, 700 * (1 - q)); paper(c, 1180, 900, -2); wall_pic(c, name == "wall_photo1"); c.restore()
    if name == "wall_photo":
        if t > 1.2:
            a = ez(t, 1.2, .4); c.save(); c.translate(955, 545); c.rotate(-.035); c.scale(1, .42); c.arc(0, -60, 390, 0, 2 * pi * a); c.restore(); c.set_source_rgb(*GOLD); c.set_line_width(14); c.stroke()
        hand(c, [(160, 1260), (330, 1080), (440, 900 + 700 * (1 - q))], WHITE, None, 1.1)
    else:
        hand_tip(c, 800 + 20 * sin(t * 2.5), 430, WHITE, 2.2, 1.05)


@insert("photo_flip", live=True)
def photo_flip(c, t, k, name):
    board(c); u = ez(t, .5, .7); s = cos(pi * u); c.save(); c.translate(960, 0); c.scale(max(.02, abs(s)), 1); c.translate(-960, 0); paper(c, 1180, 900, -2)
    if s > 0:
        wall_pic(c, True)
    else:
        rect(c, -560, -420, 1120, 840, "#EADFC8", 5)
    c.restore(); x = 1560 - 1060 * u; hand(c, [(x + 520, 1260), (x + 330, 980), (x, 700)], TIN, ORANGE, 1.25)


def way(c, q, granny=True):
    """Sơ đồ bác Tín vẽ: trạm → cầu → bến cá, cuối đường có bà cụ chống gậy."""
    paper(c, 1420, 880, 1.5); blue = rgb("#2F5C8A"); P = [(-520, 230), (-380, 120), (-210, 150), (-60, 20), (120, -10), (290, -120), (420, -90)]; n = len(P) * q; i = int(n); Q = P[:max(1, i)]
    if 0 < i < len(P):
        f = n - i; Q = Q + [(P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f)]
    fill(c, [(-590, 190), (-590, 110), (-530, 60), (-470, 110), (-470, 190)], rgb("#F5C98A"), 7); text(c, "TRẠM", -530, 300, 46, "26313D"); len(Q) > 1 and stroke(c, Q, blue, 13)
    if q > .5:
        [stroke(c, [(-70 + j * 50, 60 - j * 12), (-50 + j * 50, -60 - j * 12)], rgb("#8A6A4C"), 11) for j in range(4)]; text(c, "cầu", 10, 110, 46, "26313D", "inter")
    if q > .92:
        text(c, "BẾN CÁ", 440, 20, 50, "26313D")
        if granny:
            x, y = 560, -180; oval(c, x, y - 96, 34, 32, rgb("#F5C98A"), 7); oval(c, x - 16, y - 124, 18, 16, rgb("#C9CED6"), 5); fill(c, [(x - 34, y + 70), (x - 24, y - 60), (x + 24, y - 60), (x + 40, y + 70)], rgb("#A5B32E"), 7); stroke(c, [(x + 24, y - 20), (x + 72, y - 10), (x + 76, y + 76)], rgb("#8A6A4C"), 11)
    w = 34; [stroke(c, [(-590 + i * 100 + w * 0, 366), (-560 + i * 100, 350), (-530 + i * 100, 366)], rgb("#62A0B8"), 6) for i in range(12)]
    return Q[-1]


@insert("mapdraw", live=True)
def mapdraw(c, t, k, name):
    board(c); q = min(1, k / .72); c.save(); x, y = way(c, q); c.restore(); x, y = 960 + x, 540 + y
    if k > .74:
        x, y = 1560 + 260 * ez(k, .80, .2), 400 + 400 * ez(k, .80, .2)
    stroke(c, [(x + 6, y - 6), (x + 96, y - 130)], INK, 30); stroke(c, [(x + 6, y - 6), (x + 96, y - 130)], rgb("#FFC400"), 17); hand(c, [(x + 560, y + 620), (x + 380, y + 250), (x + 90, y - 50)], TIN, ORANGE, 1.2)


@insert("map_hold", live=True)
def map_hold(c, t, k, name):
    back(c, "#BFB29B", "#A79A83"); c.save(); c.translate(0, 8 * sin(t * 1.4)); c.save(); way(c, 1); c.restore(); hand(c, [(60, 1280), (190, 980), (330, 800)], SKIN2, MAM, 1.1); hand(c, [(1860, 1280), (1730, 980), (1590, 820)], SKIN2, MAM, 1.1); c.restore()


# ---------- radio mở nắp, kệ sổ
@insert("radio_open", live=True)
def radio_open(c, t, k, name):
    back(c, "#A5804F", "#86663C"); rect(c, 340, 150, 1180, 720, "#5B4A3E", 12); rect(c, 390, 200, 1080, 620, "#2B2A28", 9); rect(c, 440, 250, 460, 300, "#3F6B4F", 8); [rect(c, 480 + (i % 4) * 100, 290 + i // 4 * 120, 56, 76, ("#C9CED6", "#E3B04B", "#C9553C")[i % 3], 6) for i in range(8)]; oval(c, 1180, 400, 150, 150, rgb("#6F7C86"), 10); oval(c, 1180, 400, 64, 64, rgb("#3D4048"), 8); P = [(900, 400), (980, 470), (1040, 420)]; stroke(c, P, rgb("#C9553C"), 10)
    rect(c, 440, 610, 980, 160, "#15181D", 9); [stroke(c, [(470, 650 + i * 40), (496, 650 + i * 40)], rgb("#C9CED6"), 10) for i in range(3)]; text(c, "PIN", 560, 690, 54, "5A626C")
    if t > .9:
        a = ez(t, .9, .35); c.rectangle(430, 600, 1000, 180); c.set_source_rgba(*GOLD, a); c.set_line_width(13); c.stroke(); big(c, "TRỐNG KHÔNG", 1010, 690, 62, "FFC400", a)
    x = 1330 + 90 * ez(t, .2, .8); hand(c, [(x + 560, 1240), (x + 400, 1010), (x + 250, 880)], "#F6C9A0", LAM, 1.1)


def books(c, t, hide=0.0):
    back(c, "#8A7A66", "#74664F"); rect(c, -20, 120, 1960, 60, "#6B4F35", 10); c.rectangle(0, 186, W, 644); c.set_source_rgb(*rgb("#3B3027")); c.fill(); rect(c, -20, 830, 1960, 80, "#6B4F35", 10); col = ("#4F7F95", "#8B5A4A", "#5F8063", "#A5804F", "#6F6A8A", "#4F7F95", "#B5533C", "#5F8063", "#8B5A4A")
    for i in range(9):
        y0 = 2008 + i; x = 130 + i * 186; h = (560, 600, 575, 590, 560, 600, 585, 570, 600)[i]
        if y0 == 2014 and hide:
            c.save(); c.translate(x + 80, 830); s = 1 - .22 * hide; c.scale(s, s); c.translate(-x - 80, -830)
        rect(c, x, 830 - h, 160, h, col[i], 10); rect(c, x + 22, 830 - h + 110, 116, 190, "#F3E8D0", 6); c.save(); c.translate(x + 80, 830 - h + 205); c.rotate(-pi / 2); text(c, str(y0), 0, 0, 62, "B5412C" if y0 == 2014 else "26313D"); c.restore()
        if y0 == 2014 and hide:
            c.restore(); c.rectangle(x - 6, 190, 176, 636); c.set_source_rgba(.10, .07, .05, .62 * hide); c.fill()


@insert("shelf", live=True)
def shelf(c, t, k, name):
    books(c, t); q = ez(k, .12, .50); x = 260 + 1060 * q - (14 * sin(t * 9) if .64 < k < .8 else 0); hand_tip(c, x, 590, TIN, 1.25, 1.1, DAU)


@insert("shelf2", live=True)
def shelf2(c, t, k, name):
    q = ez(t, .2, .9); s = ez(t, 1.3, .9); books(c, t, max(.001, q))
    if s:
        x = 1432 - 186 * s; rect(c, x, 260, 160, 570, "#5F8063", 10); rect(c, x + 22, 370, 116, 190, "#F3E8D0", 6); c.save(); c.translate(x + 80, 465); c.rotate(-pi / 2); text(c, "SỔ KHO", 0, 0, 46, "26313D"); c.restore()
    x = 1330 + (170 - 186 * s) * (t > 1.2); hand(c, [(x + 260, 1300), (x + 160, 1000), (x + 20, 640)], TIN, DAU, 1.15)


# ---------- bến cá
def netting(c):
    back(c, "#BFB29B", "#A79A83")
    for i in range(-8, 24):
        stroke(c, [(i * 120, 0), (i * 120 + 560, H)], rgb("#4F7F95"), 7); stroke(c, [(i * 120 + 560, 0), (i * 120, H)], rgb("#4F7F95"), 7)


@insert("net", "net2", live=True)
def net(c, t, k, name):
    """Hai bàn tay già gỡ lưới: net = đang gỡ thì dừng hẳn; net2 = gỡ mãi một mắt không rối."""
    netting(c); m = (1 if t < 1.1 else max(0, 1 - (t - 1.1) / .15)) if name == "net" else .8; d = 34 * sin(t * 9) * m; cx, cy = 960, 520
    if name == "net2":
        c.arc(cx, cy, 120, 0, 2 * pi); c.set_source_rgba(*GOLD, .55 + .3 * sin(t * 4)); c.set_line_width(11); c.stroke()
    hand(c, [(160, 1240), (430, 860), (cx - 130 + d, cy + 70 + d * .4)], SKIN2, MAM, 1.25); hand(c, [(1760, 1240), (1500, 860), (cx + 130 - d, cy + 60 - d * .5)], SKIN2, MAM, 1.25)


@insert("tide", live=True)
def tide(c, t, k, name):
    """Nước rút: dải cát nối bờ với đảo hải đăng lộ dần."""
    lighthouse(c, t, k, "lighthouse_far"); q = ez(t, .5, 2.2); w = q
    if w > .02:
        P = [(1330, 752), (1190, 800), (1010, 880), (900, 980), (860, 1100)]; L = [(x - (18 + i * 46) * w, y) for i, (x, y) in enumerate(P)]; R = [(x + (30 + i * 82) * w, y) for i, (x, y) in enumerate(P)]; G = [(x - 16, y) for x, y in L] + [(x + 18, y) for x, y in R[::-1]]; fill(c, G, rgb("#EAF3EF"), 0); fill(c, L + R[::-1], rgb("#D9C79E"), 8); r = random.Random(2)
        for i in range(26):
            u = r.random(); j = min(3, int(u * 4)); f = u * 4 - j; y = P[j][1] + (P[j + 1][1] - P[j][1]) * f; a = L[j][0] + (L[j + 1][0] - L[j][0]) * f; b = R[j][0] + (R[j + 1][0] - R[j][0]) * f; x = a + (b - a) * (.12 + .76 * r.random()); oval(c, x, y, 5 + 8 * u, 3 + 3 * u, rgb("#B9A67C"))


@insert("pinky", live=True)
def pinky(c, t, k, name):
    back(c, "#A9C2D2", "#EBDCC3"); q = ez(t, .1, .7); s = 8 * sin(t * 7) * (t > .9) * (t < 2.2); c.save(); c.translate(0, s)
    for d, skin, sl in ((-1, WHITE, None), (1, TIN, ORANGE)):
        c.save(); c.translate(960 + d * 520 * (1 - q), 560); c.scale(d, 1); w = 120; A = [(330, 60), (900, 260)]; stroke(c, A, INK, w + 22); stroke(c, A, rgb(skin), w)
        if sl:
            stroke(c, [(560, 141), (900, 260)], INK, w * 1.6 + 22); stroke(c, [(560, 141), (900, 260)], rgb(sl), w * 1.6)
        oval(c, 280, 30, 150, 132, rgb(skin), 12); [stroke(c, [(168 + i * 10, -50 + i * 46), (256, -44 + i * 46)], INK, 10) for i in range(3)]
        F = [(230, 110), (110, 120), (10, 90), (-46, 30), (-14, -26), (34, -10)]; stroke(c, F, INK, 74); stroke(c, F, rgb(skin), 50); c.restore()
    c.restore()


# ---------- phòng đèn
def machine(c, t, on=True, play=False):
    back(c, "#93A4AB", "#73868F", 800); rect(c, 420, 220, 1080, 600, "#3D4048", 13); rect(c, 480, 280, 620, 300, "#14212B", 9)
    for x in (640, 940):
        oval(c, x, 430, 100, 100, rgb("#C9CED6"), 9); oval(c, x, 430, 30, 30, rgb("#3D4048"), 6); [stroke(c, [(x + 36 * cos(t * 2.4 * on + i * 2.09), 430 + 36 * sin(t * 2.4 * on + i * 2.09)), (x + 84 * cos(t * 2.4 * on + i * 2.09), 430 + 84 * sin(t * 2.4 * on + i * 2.09))], INK, 12) for i in range(3)]
    for i in range(5):
        for j in range(5):
            oval(c, 1200 + i * 50, 320 + j * 50, 10, 10, INK)
    rect(c, 520, 650, 150, 100, "#C9553C", 9); fill(c, [(760, 660), (760, 740), (840, 700)], rgb("#FFE7B0"), 7); rect(c, 720, 640, 150, 120, "#6F7C86", 9); fill(c, [(770, 662), (770, 738), (836, 700)], rgb("#FFC400" if play else "#FFE7B0"), 6)
    if not play:
        oval(c, 595, 700, 26, 26, (1, .95, .9), 0); a = .5 + .5 * (sin(t * 6) > -.2); oval(c, 1400, 700, 34, 34, rgb("#FF3B2E" if a > .5 else "#7A2A24"), 7); glow(c, 1400, 700, 170, (1, .25, .18), .6 * a); text(c, "GHI ÂM", 1230, 702, 46, "FFE7B0")


@insert("recorder", live=True)
def recorder(c, t, k, name):
    on = t > .7; machine(c, t if on else 0, on)
    u = ez(t, 0, .6) - ez(t, 1.1, .6); hand_tip(c, 600, 712 + 420 * (1 - u), "#F6C9A0", 1.1, 1.1, LAM)


@insert("playback", "playback2", live=True)
def playback(c, t, k, name):
    if name == "playback":
        machine(c, t if t > .9 else 0, True, True); u = ez(t, 0, .7) - ez(t, 1.4, .6); hand_tip(c, 800, 712 + 420 * (1 - u), "#F6C9A0", 1.1, 1.1, LAM); return
    back(c, "#14212B", "#0C151D"); [stroke(c, [(0, y), (W, y)], rgb("#1E3140"), 3) for y in range(140, 1000, 120)]; a = 1 if k < .88 else max(0, 1 - (k - .88) / .06); R = random.Random(5)
    for i in range(64):
        x = 80 + i * 28; v = (.25 + .75 * R.random()) * (.5 + .5 * sin(t * 7 + i * .9)) * (.35 + .65 * sin(pi * i / 63)) * a; stroke(c, [(x, 430 - 210 * v - 6), (x, 430 + 210 * v + 6)], rgb("#FFC400" if i / 63 < k / .9 else "#8A7430"), 13)
    big(c, "“Hay nhóm mình tên là", 960, 770, 66, "FFFFFF", ez(k, .28, .06), "m", "inter"); big(c, "ĐỘI TÌM NHÀ đi!”", 960, 880, 104, "FFC400", ez(k, .50, .06))


@insert("arrow2", live=True)
def arrow2(c, t, k, name):
    wall(c); carve(c, "CỤC LẠ", 1300, 330, 180); stroke(c, [(1060, 640), (620, 640)], rgb("#4A514D"), 22); stroke(c, [(740, 540), (600, 640), (740, 740)], rgb("#4A514D"), 22); fill(c, [(290, 430), (380, 380), (420, 700), (370, 860), (280, 760)], rgb("#16181B"), 10); q = ez(k, .25, .5); x = 1080 - 620 * q; hand_tip(c, x, 660 + 10 * sin(t * 3), WHITE, .75, 1.05)
    if k > .72:
        glow(c, 350, 620, 330, (1, .85, .45), .5 * ez(k, .72, .12))


@insert("slot", live=True)
def slot(c, t, k, name):
    """Bíp dí mũi vào khe, hắt hơi, bụi tan thì lòi ra góc giấy."""
    wall(c); fill(c, [(980, 130), (1230, 60), (1330, 520), (1260, 960), (1020, 1000), (930, 520)], rgb("#16181B"), 12); p = ez(t, 1.15, .5)
    if t > 1.05:
        c.save(); c.translate(1130 - 30 * p, 560); c.rotate(-.18); rect(c, -170 * p, -100, 260, 210, "#E8D3A0", 10); stroke(c, [(-150 * p, -60), (60, -60)], rgb("#B99A5E"), 6); c.restore()
    x = 560 + 60 * ez(t, 0, .6) - (130 * ez(t, 1.0, .12)); actor(c, "bip", "bip_sniff" if t < 1 else "bip_alert" if t < 1.9 else "bip_happy", x, 1010, 880, flip=True); r = random.Random(9)
    if 1.0 < t < 2.4:
        v = t - 1.0
        for i in range(26):
            a = r.random() * 2 * pi; d = v * (260 + 560 * r.random()); al = max(0, .85 - v * .62); c.arc(1010 + cos(a) * d, 560 + sin(a) * d * .7, 40 + 70 * r.random(), 0, 2 * pi); c.set_source_rgba(.86, .83, .76, al * .55); c.fill()


def seal(c, x, y, s, col="#8E2F22", w=10):
    for d in (-30, 30):
        c.arc(x + d * s, y, 46 * s, 0, 2 * pi); c.set_source_rgb(*rgb(col)); c.set_line_width(w * s); c.stroke()


def parcel(c, x, y, s=1.0, rot=-.06):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); fill(c, [(-330, -210), (330, -230), (345, 215), (-340, 230)], rgb("#E8D3A0"), 11); stroke(c, [(-330, -210), (0, 40), (330, -230)], rgb("#B99A5E"), 8); fill(c, [(-130, -70), (-40, -140), (90, -120), (150, -20), (110, 100), (-20, 140), (-130, 80)], rgb("#C9553C"), 10); seal(c, 5, 0, 1.0, "#FFE7D0", 11); c.restore()


@insert("packet", live=True)
def packet(c, t, k, name):
    wall(c); q = ez(t, 0, .9); x, y = 620 + 340 * q, 560 - 30 * q; fill(c, [(290, 300), (420, 240), (470, 700), (400, 900), (280, 800)], rgb("#16181B"), 10); parcel(c, x, y, 1.25 * (.6 + .4 * q), -.06 + .02 * sin(t * 2)); [stroke(c, [(x + 380, y + d * 20), (x + 820, y + 190 + d * 70)], INK, 26) for d in (-1, 1)]; [stroke(c, [(x + 380, y + d * 20), (x + 820, y + 190 + d * 70)], rgb("#C9CED6"), 13) for d in (-1, 1)]; hand(c, [(x + 1220, 1240), (x + 980, 900), (x + 790, y + 190)], TIN, DAU, 1.2)
    if t > 1.6:
        glow(c, x, y, 300, (1, .85, .5), .45 * ez(t, 1.6, .5))


@insert("groove", "groove2", live=True)
def groove(c, t, k, name):
    """Ngón tay bác Tín nằm khít trong nét khắc."""
    if name == "groove2":                                        # bác nhìn lại ngón tay mình
        back(c, "#3A4A5C", "#25303F"); glow(c, 960, 520, 700, (1, .80, .42), .35); hand_tip(c, 830, 360 + 6 * sin(t * 2), TIN, 1.0, 2.1, ORANGE); a = ez(t, .5, .8); c.push_group(); carve(c, "LẠ", 520, 420, 330); c.pop_group_to_source(); c.paint_with_alpha(.35 * a); return
    wall(c); carve(c, "LẠ", 900, 560, 780); q = ez(t, .5, 1.1); u = ez(t, 2.0, .3); hand_tip(c, 1030 + 340 * (1 - q), 300 + 160 * (1 - q), TIN, .62, 1.35, ORANGE)
    if u:
        glow(c, 1050, 320, 260, (1, .80, .35), .55 * u)


def team_pic(c, smile=True):
    c.rectangle(-540, -400, 1080, 660); c.save(); c.clip(); c.save(); c.translate(-960, -600); room(c, "lamp", "wide"); c.set_source_rgba(1, .95, .85, .18); c.paint(); c.restore()
    for w_, pose, x, u, f in (("lam", "listen", -400, 1.5, 1), ("tin", "front_listen", -190, 1.5, 1), ("dau", "talk", 420, 1.45, -1)):
        person(c, w_, pose, ("front_smile" if pose.startswith("front") else "smile"), x, 262, u, f)
    actor(c, "cucla", "explain", 30, 262, 360); actor(c, "bip", "bip_happy", 245, 268, 170, flip=True); c.restore(); c.rectangle(-540, -400, 1080, 660); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


@lru_cache(2)
def _team(cap):
    im = ca.ImageSurface(ca.FORMAT_ARGB32, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1); paper(c, 1180, 900, -2); team_pic(c); cap and text(c, cap, 0, 352, 52, "26313D", "inter"); return im


def team_card(c, cap="Phòng đèn, chiều nay", x=0, y=0, s=1.0, rot=0.0):
    c.save(); c.translate(960 + x, 540 + y); c.rotate(rot); c.scale(s, s); c.translate(-960, -540); c.set_source_surface(_team(cap)); c.paint(); c.restore()


@insert("team", "team2", "team3", live=True)
def team(c, t, k, name):
    board(c, name == "team3"); z = 1 + .05 * k if name != "team3" else 1; q = ez(t, 0, .5) if name == "team3" else 1; team_card(c, s=z, y=800 * (1 - q), rot=.02 * (name == "team2"))
    if name == "team" and t < .35:
        c.set_source_rgba(1, 1, 1, 1 - t / .35); c.paint()
    if name == "team3":
        hand(c, [(1900, 1260), (1740, 1080), (1560, 900 + 800 * (1 - q))], TIN, DAU, 1.1)


# ---------- chạm giấy
def tray(c):
    board(c); rect(c, 420, 190, 1240, 760, "#6F7C86", 13); rect(c, 470, 240, 1140, 660, "#8E9AA3", 8); c.save(); c.translate(1040, 570); c.rotate(-.04); fill(c, [(-420, -270), (410, -285), (430, 262), (-100, 280), (-430, 250)], rgb("#EBD9AE"), 10); [stroke(c, [(-340, -180 + i * 62), (330 - (i % 3) * 60, -186 + i * 62)], rgb("#D8C390"), 6) for i in range(7)]; seal(c, 300, 190, .8, "#B08A52", 9); c.restore()


@insert("page", live=True)
def page(c, t, k, name):
    """Chị Lam mở giấy ra khay rồi rút tay đi; Cục Lạ thò đầu vào nhìn."""
    tray(c); u = ez(t, .8, .9)
    if u < 1:
        hand(c, [(1980 + 400 * u, 1200), (1800 + 500 * u, 900), (1500 + 700 * u, 690)], "#F6C9A0", LAM, 1.15)
    q = ez(t, 1.5, .9); actor(c, "cucla", "three", 330 - 560 * (1 - q), 1560, 1250, shadow=False)


def ring(c, x, y, t, speed=1500, a=1.0):
    for i in range(4):
        r = (t - i * .12) * speed
        if r > 0:
            c.arc(x, y, r, 0, 2 * pi); c.set_source_rgba(*BLUE, a * max(0, .9 - r / 2200)); c.set_line_width(34 - i * 6); c.stroke()


@insert("touch", "touch2", live=True)
def touch(c, t, k, name):
    """Ngón tay chậm lại rồi chạm mép giấy; ánh xanh loang ra."""
    x0, y0 = 660, 700
    if name == "touch":
        z = 1 + .30 * ez(k, 0, 1); q = ez(k, .05, .95) * .86
    else:
        z = 1.30 + .25 * ez(t, 0, 1.2); q = .86 + .14 * ez(t, 0, .28)
    c.save(); c.translate(x0, y0); c.scale(z, z); c.translate(-x0, -y0); tray(c); hand_tip(c, x0 - 400 * (1 - q), y0 + 240 * (1 - q), WHITE, 2.55, 1.15)
    if name == "touch2" and t > .28:
        u = t - .28; glow(c, x0, y0, 240 + 500 * min(1, u), BLUE, .95)
    c.restore()
    if name == "touch2" and t > .28:
        u = t - .28; blueish(c, min(1, u / .8)); ring(c, x0, y0, u, 1400); glow(c, x0, y0, 300 + 900 * min(1, u), BLUE, .8)


# ---------- ký ức
C1, C2, RIM = "#0E1C33", "#1A2E4C", "#8FC4E8"


def man(c, x, y, s, kneel=True, arm=None, f=1):
    """Bóng người đàn ông mặc áo mưa, mũ trùm, không thấy mặt."""
    c.save(); c.translate(x, y); c.scale(s * f, s)
    P = [(-150, 0), (-170, -190), (-130, -330), (-60, -400), (60, -400), (130, -320), (150, -180), (190, 0)] if kneel else [(-120, 0), (-150, -330), (-120, -520), (-60, -590), (60, -590), (120, -520), (140, -320), (120, 0)]; n = -400 if kneel else -590
    fill(c, P, rgb(C2), 10); stroke(c, [P[-2], P[-3], P[-4]], rgb(RIM), 7); fill(c, [(-84, n + 30), (-104, n - 80), (-60, n - 170), (20, n - 190), (90, n - 130), (104, n - 40), (70, n + 30)], rgb(C2), 10); fill(c, [(0, n + 6), (-6, n - 90), (40, n - 130), (84, n - 86), (84, n - 20), (60, n + 10)], rgb(C1), 6); stroke(c, [(20, n - 186), (88, n - 128), (102, n - 44)], rgb(RIM), 6)
    for q in arm or []:
        stroke(c, [(90, n + 110)] + q, INK, 92); stroke(c, [(90, n + 110)] + q, rgb(C2), 70); oval(c, q[-1][0], q[-1][1], 36, 33, rgb("#5F88A8"), 8)
    c.restore()


def boy(c, x, y, s, t=0, lamp=True, f=-1):
    """Cậu bé ôm đèn bão, chỉ thấy bóng."""
    if lamp:
        glow(c, x + f * 110 * s, y - 190 * s, 420 * s, (1, .76, .36), .58 + .06 * sin(t * 9))
    c.save(); c.translate(x, y); c.scale(s * f, s); [stroke(c, [(d, -130), (d, -8)], INK, 62) or stroke(c, [(d, -130), (d, -14)], rgb(C1), 42) for d in (-34, 34)]; fill(c, [(-82, -110), (-92, -270), (-40, -330), (40, -330), (88, -270), (82, -110)], rgb(C2), 10); oval(c, 0, -400, 82, 84, rgb("#3E6484"), 10); fill(c, [(-92, -400), (-88, -480), (-20, -514), (60, -496), (92, -420), (40, -440), (-30, -444)], rgb(C1), 8); stroke(c, [(60, -270), (112, -230)], INK, 56); stroke(c, [(60, -270), (112, -230)], rgb(C2), 36)
    if lamp:
        c.save(); c.translate(116, -170); c.scale(f, 1); flame(c, 0, 0, .62); c.restore()
    c.restore()


@lru_cache(3)
def _old(kind, z=1.0):
    im = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1); room(c, "lamp", kind, "day", z); blueish(c); return im


def old(c, t, kind="wide", z=1.0, wet=True):
    c.set_source_surface(_old(kind, z)); c.paint()
    if wet:
        rain(c, t, 90, .22)
    if int(t * 10) % 47 in (3, 5):
        c.set_source_rgba(.8, .92, 1, .18); c.paint()


def vig(c, a=.75):
    g = ca.RadialGradient(960, 540, 380, 960, 540, 1150); g.add_color_stop_rgba(0, .02, .06, .14, 0); g.add_color_stop_rgba(1, .02, .06, .14, a); c.set_source(g); c.paint()


def slit(c, x, y, s=1.0):
    fill(c, [(x - 60 * s, y - 120 * s), (x + 10 * s, y - 160 * s), (x + 50 * s, y + 60 * s), (x + 10 * s, y + 150 * s), (x - 50 * s, y + 90 * s)], rgb("#060B14"), 8)


@insert("mem_wave", live=True)
def mem_wave(c, t, k, name):
    """Vòng sáng đi tới đâu, phòng đèn cũ hiện ra tới đó; người hiện tại nhòa đi."""
    room(c); a = max(0, 1 - ez(t, .5, 1.3)); r = 2300 * ez(t, .1, 2.2)
    if a:
        c.push_group(); person(c, "lam", "worry", "surprise", 560, 980, 2.0, 1); person(c, "tin", "surprise", "surprise", 1500, 990, 2.0, -1); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.save(); c.arc(960, 700, max(1, r), 0, 2 * pi); c.clip(); old(c, t); c.restore(); c.arc(960, 700, max(1, r), 0, 2 * pi); c.set_source_rgba(*BLUE, .85); c.set_line_width(30); c.stroke(); glow(c, 960, 700, 500, BLUE, .6 * (1 - ez(t, .3, 1.2))); actor(c, "cucla", "rear180", 960, 1010, 470)


@insert("mem_room", live=True)
def mem_room(c, t, k, name):
    old(c, t, "wide", 1 + .06 * k); vig(c, .6); actor(c, "cucla", "rear180" if k < .45 else "surprise", 960, 1030, 480); glow(c, 960, 800, 420, BLUE, .22)


@insert("mem_wrap", "mem_talk", "mem_hide", live=True)
def mem_two(c, t, k, name):
    z = {"mem_wrap": 1.0, "mem_talk": 1.14 + .06 * k, "mem_hide": 1.0}[name]; old(c, t, "wide", 1.1); vig(c); c.save(); c.translate(960, 700); c.scale(z, z); c.translate(-960, -700); m = 8 * sin(t * 5)
    slit(c, 420, 560, 1.1)
    if name == "mem_hide":
        q = ez(t, .1, .9); u = ez(t, 1.1, .5); x, y = 760 - 320 * q, 720 - 150 * q; man(c, 860, 1000, 1.22, True, [[(40, -190), (150 + 230 * q - 60 * u, -230 - 60 * q)]] if t < 1.1 else [[(-120, -330 - 8 * sin(t * 12)), (-300, -410 + 10 * sin(t * 12))]], -1); t < 1.15 and parcel(c, x, y, .30); boy(c, 1290, 1000, 1.0, t)
    else:
        man(c, 760, 1000, 1.22, True, [[(150, -170), (230 + m * .4, -150 + m)], [(90, -150), (190 - m * .4, -120 - m)]]); parcel(c, 1040, 840, .42, -.05 + .01 * m); boy(c, 1340, 1000, 1.0, t)
        if name == "mem_wrap":
            c.restore(); c.save(); actor(c, "cucla", "rear180", 330, 1190, 620, shadow=False)
    c.restore()


SPOT["mem_talk"] = (760, 215)


def clock(c, x, y, r, col="#3E86C4", h=10.2, m=47, open_=0.0, lw=13):
    oval(c, x, y, r, r, rgb(col), lw); oval(c, x, y, r * .78, r * .78, rgb("#F6F3EE" if not open_ else "#1D2733"), lw * .6)
    if not open_:
        [stroke(c, [(x + r * .66 * cos(i * pi / 6), y + r * .66 * sin(i * pi / 6)), (x + r * .74 * cos(i * pi / 6), y + r * .74 * sin(i * pi / 6))], INK, lw * .5) for i in range(12)]; a, b = h / 12 * 2 * pi - pi / 2, m / 60 * 2 * pi - pi / 2; stroke(c, [(x, y), (x + r * .40 * cos(a), y + r * .40 * sin(a))], INK, lw); stroke(c, [(x, y), (x + r * .60 * cos(b), y + r * .60 * sin(b))], INK, lw * .7); oval(c, x, y, r * .06, r * .06, rgb("#C9553C"), lw * .4)


@insert("mem_key", live=True)
def mem_key(c, t, k, name):
    """Hình bác Khiêm nhắc tới: đồng hồ xanh, chìa khóa nằm sau mặt kính."""
    old(c, t, "close", 1.1); vig(c, .9); man(c, 560, 1420, 1.5, False); a = ez(t, .5, .8); c.push_group(); glow(c, 1330, 480, 520, BLUE, .5); clock(c, 1330, 480, 270); u = ez(t, 1.4, .6); c.push_group(); oval(c, 1330, 480, 205, 205, rgb("#1D2733")); keyshape(c, 1270, 480, .95, .5); c.pop_group_to_source(); c.paint_with_alpha(.88 * u); c.pop_group_to_source(); c.paint_with_alpha(a)


SPOT["mem_key"] = (560, 250)


@insert("mem_reach", live=True)
def mem_reach(c, t, k, name):
    old(c, t, "wide", 1.1); vig(c); a = 1 - .75 * ez(t, .5, 1.2); c.push_group(); man(c, 900, 900, 1.0, False); boy(c, 1230, 900, .85, t); c.pop_group_to_source(); c.paint_with_alpha(a); q = ez(t, 0, .9); hand(c, [(60, 1300), (330 + 60 * q, 1010), (600 + 90 * q, 800 - 60 * q)], WHITE, None, 1.35)


@insert("mem_touch", live=True)
def mem_touch(c, t, k, name):
    """Một khung nói đủ chuyện: ngón tay chạm vào trang giấy, ký ức cũ hiện ra quanh điểm chạm. Dùng cho ảnh bìa."""
    old(c, t, "wide", 1.1); glow(c, 1080, 560, 1200, (.55, .85, 1), .50); man(c, 1010, 960, 1.15, True, [[(150, -170), (230, -150)]]); boy(c, 1520, 950, 1.1, t); c.save(); c.translate(700, 700); c.rotate(-.10); c.scale(.75, .75); fill(c, [(-260, -200), (300, -215), (315, 200), (-60, 215), (-270, 190)], rgb("#FBE6B4"), 13); [stroke(c, [(-180, -110 + i * 66), (210 - (i % 2) * 60, -116 + i * 66)], rgb("#CDAE70"), 9) for i in range(5)]; c.restore(); glow(c, 560, 690, 520, (.65, .92, 1), 1)
    for r, a in ((90, 1), (170, .7), (260, .45)):
        c.arc(560, 690, r, 0, 2 * pi); c.set_source_rgba(.85, .97, 1, a); c.set_line_width(15); c.stroke()
    hand_tip(c, 560, 690, WHITE, 2.55, 1.35)


# ---------- hiện tại: đứng cứng, kéo ra, phai mất
def lampish(c, z=1.25):
    room(c, "lamp", "wide", "day", z)


def stand_(c, x=960, y=850, w=420):
    rect(c, x - w / 2, y, w, 40, "#8E9AA3", 10); rect(c, x - 40, y + 40, 80, 400, "#6F7C86", 10); c.save(); c.translate(x, y - 8); fill(c, [(-130, 4), (-90, -34), (130, -38), (150, 2)], rgb("#EBD9AE"), 8); c.restore()


@insert("frozen", live=True)
def frozen(c, t, k, name):
    lampish(c); j = 9 * sin(t * 11); person(c, "tin", "surprise", "talk" if int(t * 5) % 2 else "surprise", 500 + j, 1180, 2.5, 1); stand_(c, 1345, 660, 300); actor(c, "cucla", "point", 900, 1070, 800); g = .75 + .25 * sin(t * 6); glow(c, 1245, 640, 330, BLUE, .9 * g); glow(c, 930, 480, 620, BLUE, .30 * g); person(c, "lam", "worry", "worry", 1660 + j, 1230, 2.6, -1)


@insert("pull", live=True)
def pull(c, t, k, name):
    lampish(c); q = ez(t, 1.3, .22); j = 10 * sin(t * 26) * (t < 1.3); x = 1050 - 120 * q; stand_(c, 1495, 660, 300); actor(c, "cucla", "point" if q < .5 else "strain", x, 1060, 800); xb = 420 + j - 90 * q; a, b = (x - 170, 850), (xb + 150, 850); stroke(c, [a, ((a[0] + b[0]) / 2, 862 + j), b], INK, 46); stroke(c, [a, ((a[0] + b[0]) / 2, 862 + j), b], rgb("#E23E3E"), 28); actor(c, "bip", "bip_pull", xb, 1060, 420, flip=True)
    if t < 1.34:
        glow(c, x + 345, 640, 300, BLUE, .85)
    else:
        ring(c, 1395, 640, max(0, .75 - (t - 1.34)) , 700, .9)


@insert("forget", "forget2", live=True)
def forget(c, t, k, name):
    """Một ký ức mất đi: tấm ảnh trắng dần từ mép vào giữa."""
    g = ca.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .04, .08, .16); g.add_color_stop_rgb(1, .02, .04, .09); c.set_source(g); c.paint(); glow(c, 960, 520, 900, BLUE, .22); q = ez(t, .9, 3.1) if name == "forget" else 1; y = 10 * sin(t * 1.2) if name == "forget" else 10 * sin(t) + 60 * k; s = .98 - .05 * k if name == "forget" else .93 - .30 * k; rot = .015 * sin(t * .8) + (.10 * k if name == "forget2" else 0); team_card(c, "", y=y, s=s, rot=rot)
    c.save(); c.translate(960, 540 + y); c.rotate(rot - 2 * pi / 180); c.scale(s, s); c.rectangle(-590, -450, 1180, 900); c.clip()
    if q < 1:
        r = 760 * (1 - q); G = ca.RadialGradient(0, -60, max(0, r - 160), 0, -60, r + 60); G.add_color_stop_rgba(0, .985, .965, .92, min(1, q * 1.15) ** 3); G.add_color_stop_rgba(1, .985, .965, .92, min(1, q * 6)); c.set_source(G)
    else:
        c.set_source_rgb(.985, .965, .92)
    c.paint(); c.restore(); r = random.Random(3)
    for i in range(46):
        u = (t * (.18 + .2 * r.random()) + r.random()) % 1; x = 960 + (r.random() - .5) * 1250; c.arc(x + 30 * sin(t + i), 900 - 900 * u, 3 + 6 * r.random(), 0, 2 * pi); c.set_source_rgba(*BLUE, .7 * sin(pi * u) * (q > .15)); c.fill()


@insert("lantern", live=True)
def lantern(c, t, k, name):
    """Đèn bão cũ treo góc phòng; bóng cậu bé năm xưa hiện mờ bên dưới."""
    wall(c); stroke(c, [(700, -10), (700, 190)], INK, 12); c.save(); c.translate(700, 190); c.rotate(.04 * sin(t * 1.4)); flame(c, 0, 250, 2.1); c.restore(); [stroke(c, [(560, 260 + i * 60), (430 - i * 30, 180 + i * 90)], (.9, .92, .92), 3) for i in range(4)]; a = ez(t, 1.4, 1.2); c.push_group(); boy(c, 1330, 1010, 1.75, t); c.pop_group_to_source(); c.paint_with_alpha(.85 * a)


@insert("walkie", live=True)
def walkie(c, t, k, name):
    lampish(c, 1.5); c.set_source_rgba(.1, .16, .22, .35); c.paint(); j = 5 * sin(t * 34); c.save(); c.translate(960 + j, 560); c.rotate(.10); stroke(c, [(-90, -300), (-90, -560)], INK, 46); stroke(c, [(-90, -300), (-90, -560)], rgb("#3D4048"), 26); rect(c, -170, -310, 340, 640, "#F2B21C", 13); rect(c, -120, -260, 240, 130, "#14212B", 8); text(c, "47", 0, -194, 80, "9BE08A"); [stroke(c, [(-110, -70 + i * 46), (110, -70 + i * 46)], INK, 12) for i in range(5)]; oval(c, 0, 230, 46, 46, rgb("#C9553C"), 9); c.restore(); hand(c, [(1500, 1300), (1360, 1080), (1170, 800)], TIN, DAU, 1.35)
    for i in range(3):
        q = (t * 1.2 + i / 3) % 1; c.arc(960, 560, 250 + 520 * q, pi - .55, pi + .55); c.set_source_rgba(1, .85, .4, 1 - q); c.set_line_width(13); c.stroke()


SPOT["walkie"] = (520, 560)


# ---------- đồng hồ xanh, chìa khóa
@insert("clocks", live=True)
def clocks(c, t, k, name):
    back(c, "#A99678", "#8E7B5E"); [stroke(c, [(x, 0), (x, H)], rgb("#94815F"), 5) for x in range(80, 1960, 190)]; tick = int(t * 1.0 + .5)
    for i, (x, y, r, col) in enumerate(((250, 260, 150, "#C9553C"), (640, 210, 120, "#A5804F"), (300, 720, 170, "#5F8063"), (1640, 230, 150, "#E3B04B"), (1290, 180, 110, "#8B5A4A"), (1670, 740, 165, "#6F6A8A"), (660, 850, 120, "#C9CED6"))):
        clock(c, x, y, r, col, 5.6, 34 + tick * 1.0 + i, lw=11)
    q = ez(k, .40, .12); q and glow(c, 1040, 560, 420, (1, .88, .5), .7 * q); clock(c, 1040, 560, 215 * (1 + .10 * q), "#3E86C4"); c.set_source_rgba(.1, .08, .06, .42 * q); c.set_fill_rule(ca.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); c.arc(1040, 560, 270, 0, 2 * pi); c.fill(); c.set_fill_rule(ca.FILL_RULE_WINDING)


@insert("clock_open", live=True)
def clock_open(c, t, k, name):
    back(c, "#A99678", "#8E7B5E", 900); q = ez(t, .3, .7); clock(c, 960, 400, 310, open_=1 if q else 0); [oval(c, 860 + i * 95, 400 + (i % 2) * 60, 58, 58, rgb("#C9A15A"), 9) for i in range(3)]; s = max(.04, 1 - q * 1.0); c.save(); c.translate(960 - 310, 400); c.scale(s, 1); c.translate(310, 0); q < 1 and clock(c, 0, 0, 240); c.restore(); q == 1 and stroke(c, [(652, 170), (640, 630)], INK, 24)
    if t > .95:
        u = min(1, (t - .95) / .42); y = 470 + 480 * u * u - 60 * abs(sin(min(1, max(0, (t - 1.37) / .35)) * pi)); keyshape(c, 900, y, .95, .5 + 2.6 * u)
    hand(c, [(40, 1240), (260, 900), (600, 560 + 60 * q)], TIN, DAU, 1.15)


@insert("key_tag", live=True)
def key_tag(c, t, k, name):
    board(c); keyshape(c, 620, 330, 1.9, .10); stroke(c, [(500, 440), (600, 700), (900, 800)], rgb("#8A6A4C"), 12); c.save(); c.translate(1230, 800); c.rotate(-.05 + .02 * sin(t * 2)); fill(c, [(-360, 0), (-290, -150), (340, -150), (340, 150), (-290, 150)], rgb("#C99A5E"), 13); oval(c, -280, 0, 26, 26, rgb("#5B4A3E"), 8); text(c, "HẦM", 40, 4, 200, "4A2E1A"); c.restore(); a = ez(t, .5, .5); glow(c, 1270, 800, 420, (1, .88, .5), .35 * a)


@insert("pocket", live=True)
def pocket(c, t, k, name):
    back(c, "#F5751F", "#D95F12"); stroke(c, [(960, 0), (930, 1100)], rgb("#A8470C"), 16); q = ez(t, .1, .8); u = ez(t, 1.0, .5); y = 160 + 400 * q; u < 1 and (keyshape(c, 1370, y - 60, .8, pi / 2), hand(c, [(1750, -200), (1560, 60), (1400, y - 120)], TIN, ORANGE, 1.1)); fill(c, [(1120, 520), (1650, 500), (1640, 980), (1390, 1040), (1130, 990)], rgb("#E0660F"), 14); fill(c, [(1110, 510), (1660, 488), (1650, 630), (1390, 690), (1120, 640)], rgb("#FF8A36"), 13); oval(c, 1390, 630, 30, 30, rgb("#5B2A08"), 7); u and oval(c, 1390, 630, 30, 30, rgb("#FFE7B0"), 7)


# ---------- hồ sơ, dải ký ức, sổ
@insert("envelope", live=True)
def envelope(c, t, k, name):
    board(c, True); c.save(); c.translate(960 + 500 * (1 - ez(t, 0, .6)), 530); c.rotate(-.03); fill(c, [(-640, -340), (640, -340), (640, 340), (-640, 340)], rgb("#D9B77C"), 12); stroke(c, [(-640, -340), (0, -40), (640, -340)], rgb("#B08D52"), 9); rect(c, -500, -90, 1000, 300, "#FBF6EA", 8); text(c, "ĐỘI TÌM NHÀ", 0, 0, 96, "26313D"); text(c, "HỒ SƠ SỐ 1", 0, 130, 74, "C9553C"); c.restore(); hand(c, [(1980, 1240), (1800, 1040), (1610, 840)], TIN, DAU, 1.15)


CELLS = (("pinky", 1.4), ("slot", .9), ("packet", 2.2), (None, 0), ("mem_talk", .6))


@insert("strip", "strip2", live=True)
def strip(c, t, k, name):
    """Dải phim trí nhớ của Cục Lạ, thiếu đúng một ô."""
    back(c, "#26313D", "#161D26"); w, g = 560, 34; at = (.02, .22, .38, .60, .70); pan = ez(k, .30, .45) * 2.1 if name == "strip" else 2.0; X = lambda i: 120 + i * (w + g) - pan * (w + g); y0 = 330; h = w * H / W; rect(c, X(0) - 60, y0 - 90, 5 * (w + g) + 90, h + 180, "#0B0E16", 9)
    for i in range(64):
        x = X(0) - 30 + i * 50
        for y in (y0 - 62, y0 + h + 28):
            rect(c, x, y, 26, 34, "#E9E2D2", 0)
    for i, (n, tt) in enumerate(CELLS):
        x = X(i)
        if name == "strip2" or k > at[i]:
            if n:
                if -w < x < W:
                    scaled(c, n, tt, .5, x, y0, w)
            else:
                rect(c, x, y0, w, h, "#FBF8F0", 0); name == "strip2" and (text(c, "?", x + w / 2, y0 + h / 2, 210, "C9553C"), [None])
                if name == "strip2":
                    a = .6 + .4 * sin(t * 5); c.rectangle(x - 8, y0 - 8, w + 16, h + 16); c.set_source_rgba(*GOLD, a); c.set_line_width(16); c.stroke()
            c.rectangle(x, y0, w, h); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()


def lined(c, w, h, rot, line="#C7D5DA"):
    paper(c, w, h, rot); [stroke(c, [(-w / 2 + 40, -h / 2 + 150 + i * 92), (w / 2 - 40, -h / 2 + 150 + i * 92)], rgb(line), 3) for i in range(int((h - 180) / 92))]


def write(c, s, x, y, size, col, q, font="inter"):
    """Chữ hiện dần từ trái sang như đang viết."""
    import ink
    w = ink.mask(s, size, font)[1]; c.save(); c.rectangle(x - 10, y - size, (w + 30) * q, size * 2); c.clip(); text(c, s, x, y, size, col, font, "l"); c.restore(); return x + w * q


@insert("labnote", live=True)
def labnote(c, t, k, name):
    board(c, True); c.save(); lined(c, 1300, 820, -1.5); text(c, "CỤC LẠ", 0, -320, 62, "7B4FA6"); L = (("Chạm giấy cũ.", -160, .0), ("Nghe được chuyện xưa.", 0, .6), ("Quên chuyện vừa xảy ra.", 160, 1.2))
    for s, y, a in L:
        write(c, s, -520, y, 72, "26313D", min(1, max(0, (t - a) / .5)))
    q = ez(t, 1.85, .45)
    if q:
        c.save(); c.translate(-425, 160); c.scale(1, .46); c.arc(0, 0, 150, -1, -1 + 2 * pi * q); c.restore(); c.set_source_rgb(*rgb("#C9553C")); c.set_line_width(12); c.stroke()
    c.restore()


@insert("diary", live=True)
def diary(c, t, k, name):
    board(c, True); rect(c, 170, 90, 1580, 900, "#4F7F95", 13); rect(c, 200, 120, 750, 840, "#FBF6EA", 8); rect(c, 970, 120, 750, 840, "#FBF6EA", 8); [stroke(c, [(1010, 250 + i * 100), (1680, 250 + i * 100)], rgb("#C7D5DA"), 3) for i in range(7)]; q = ez(t, .2, .7); team_card(c, "", x=-385 - 700 * (1 - q), y=-20, s=.57, rot=-.03); [rect(c, x, y, 120, 40, "#FFE27A", 5, r) for x, y, r in ((200, 230, -40), (800, 230, 38))] if q == 1 else None
    L = ("Anh Dấu kể,", "hôm nay mình", "có một đội."); x = y = None
    for i, s in enumerate(L):
        u = min(1, max(0, (k - .36 - i * .19) / .18)); e = write(c, s, 1030, 220 + i * 200, 84, "2F5C8A", u)
        if u > 0 or x is None:
            x, y = e, 220 + i * 200
    stroke(c, [(x, y + 20), (x + 90, y - 110)], INK, 30); stroke(c, [(x, y + 20), (x + 90, y - 110)], rgb("#FFC400"), 17); hand(c, [(x + 420, y + 720), (x + 260, y + 300), (x + 70, y - 20)], WHITE, None, 1.1)


# ---------- đồi ngắm sao
def stars(c, t, hy=820, n=150, seed=12):
    g = ca.LinearGradient(0, 0, 0, hy); g.add_color_stop_rgb(0, .035, .07, .17); g.add_color_stop_rgb(1, .14, .24, .42); c.set_source(g); c.paint(); r = random.Random(seed)
    for i in range(n):
        c.arc(r.random() * W, r.random() * hy, 1.4 + 2.6 * r.random(), 0, 2 * pi); c.set_source_rgba(1, 1, .92, .4 + .5 * abs(sin(t * 1.2 + i))); c.fill()


@insert("chair_wipe", live=True)
def chair_wipe(c, t, k, name):
    stars(c, t, 720); fill(c, [(-20, 760), (1940, 720), (1940, 1100), (-20, 1100)], rgb("#26384A"), 9)
    for x, col in ((560, "#7A4636"), (1240, "#37596A")):
        [stroke(c, [(x + a, 980), (x - a, 640)], INK, 22) for a in (-160, 160)]; fill(c, [(x - 170, 690), (x + 170, 690), (x + 190, 770), (x - 190, 770)], rgb(col), 11); fill(c, [(x - 160, 400), (x + 160, 400), (x + 168, 590), (x - 168, 590)], rgb(col), 11); [stroke(c, [(x + s * 168, 380), (x + s * 168, 760)], INK, 17) for s in (-1, 1)]
    q = ez(k, .5, .4); r = random.Random(7); sw = sin(t * 7) * 110 * (k > .48)
    for i in range(60):
        x, y = 1080 + r.random() * 320, (410 + r.random() * 170) if i % 2 else (698 + r.random() * 60); (i / 60 > q) and oval(c, x, y, 7, 6, (.86, .94, 1))
    u = ez(k, .30, .16); x = 1260 + sw; hand(c, [(2000, 1180), (x + 420, 820 + 300 * (1 - u)), (x, 500 + 600 * (1 - u))], TIN, VIEN, 1.25)


@insert("polaris", "polaris2", live=True)
def polaris(c, t, k, name):
    stars(c, t, 1080, 190); P = [(300, 300), (470, 250), (610, 290), (760, 350), (790, 480), (1000, 500), (1010, 370)]; stroke(c, P + [P[3]], (.65, .80, .95), 3); [oval(c, x, y, 8, 8, (1, 1, .92)) for x, y in P]; x, y = 1380, 210; s = 1 + .12 * sin(t * 4); glow(c, x, y, 230, (1, .95, .7), .75); fill(c, [(x + (78 if i % 2 == 0 else 20) * s * cos(i * pi / 4 - pi / 2), y + (78 if i % 2 == 0 else 20) * s * sin(i * pi / 4 - pi / 2)) for i in range(8)], (1, .98, .85), 0); fill(c, [(-20, 900), (500, 850), (1100, 890), (1940, 840), (1940, 1100), (-20, 1100)], rgb("#101C2C"), 6)
    if name == "polaris":
        q = ez(t, .1, .7); hand_tip(c, 1190 - 160 * (1 - q), 420 + 260 * (1 - q), WHITE, 2.25, 1.15)
    else:
        q = ez(t, .3, .9); c.set_dash([24, 20]); stroke(c, [(x, y + 110), (x, y + 110 + 520 * q)], rgb("#FFC400"), 9); c.set_dash([]); big(c, "BẮC", x, y + 700, 84, "FFC400", ez(t, 1.0, .4)); u = ez(k, .50, .12); hx, hy = 470, 800; fill(c, [(hx - 90, hy + 70), (hx - 90, hy - 20), (hx, hy - 90), (hx + 90, hy - 20), (hx + 90, hy + 70)], rgb("#26384A"), 8); rect(c, hx - 26, hy - 10, 52, 50, "#FFE27A", 6); glow(c, hx, hy + 15, 230, (1, .85, .45), .8 * u); big(c, "NHÀ?", hx, hy - 170, 92, "FFFFFF", u)


SPOT["polaris2"] = (900, 600)


def scope(c, ang=-.45):
    stars(c, 0, 900); [stroke(c, [(960, 640), (960 + d, 1120)], INK, 34) or stroke(c, [(960, 640), (960 + d, 1120)], rgb("#8A6A4C"), 18) for d in (-260, 0, 260)]; c.save(); c.translate(960, 600); c.rotate(ang); rect(c, -520, -90, 820, 180, "#E9E2D2", 13); rect(c, 300, -120, 250, 240, "#3E5F8A", 13); rect(c, -600, -58, 90, 116, "#3D4048", 11); oval(c, -150, 112, 48, 48, rgb("#C9A15A"), 10); c.restore()


@insert("scope_stop", live=True)
def scope_stop(c, t, k, name):
    scope(c); j = 34 * sin(t * 6) if t < 1.3 else 0; x, y = 870, 768; hand(c, [(160, 1260), (430, 1010), (x - 10 + j, y + 20 + j * .4)], TIN, VIEN, 1.2)


@insert("lenscap", live=True)
def lenscap(c, t, k, name):
    q = ez(t, .3, .8); stars(c, t, 1080, 90); rect(c, -40, 260, 1000, 560, "#E9E2D2", 14); oval(c, 960, 540, 150, 330, rgb("#3E5F8A"), 14); q < 1 and oval(c, 968, 540, 110, 280, rgb("#0E1A34"), 9); x = 1500 - 520 * q; oval(c, x, 540, 170, 345, rgb("#26313D"), 14); oval(c, x + 12, 540, 130, 285, rgb("#33404E"), 7); c.save(); c.translate(x + 14, 540); c.scale(.62, 1); text(c, "V", 0, 0, 260, "FFE7B0"); c.restore(); hand(c, [(x + 660, 1260), (x + 460, 960), (x + 170, 700)], TIN, VIEN, 1.35)


@insert("stone_glow", live=True)
def stone_glow(c, t, k, name):
    """Máy của anh Viễn mở nắp, đá sáng xanh hắt lên mặt anh: đúng màu ánh sáng lúc chạm giấy."""
    stars(c, t, 1080, 120); q = ez(k, .25, .25); a = q * (.72 + .28 * sin(t * 4.5)); person(c, "vien", "worry", "worry" if k < .5 else "surprise", 620, 1500, 3.6, 1); c.save(); c.set_operator(ca.OPERATOR_OVER); glow(c, 760, 520, 760, BLUE, .42 * a); c.restore(); rect(c, 1010, 620, 700, 420, "#6F7C86", 14); rect(c, 1070, 680, 580, 250, "#16202C", 10); fill(c, [(1010, 620), (1080, 620 - 300 * q), (1790, 620 - 300 * q), (1710, 620)], rgb("#8E9AA3"), 13); text(c, "BỘ ĐO NHIỄU", 1360, 985, 46, "FFE7B0"); fill(c, [(1220, 900), (1200, 790), (1290, 710), (1430, 726), (1510, 810), (1480, 900)], rgb("#7FC4F9" if q > .2 else "#857C77"), 11); fill(c, [(1200, 790), (1290, 710), (1330, 800), (1270, 870)], rgb("#D8F2FF" if q > .2 else "#A39A93"), 6); glow(c, 1355, 810, 620, BLUE, .95 * a); ring(c, 1355, 810, (t * .9) % 1.6, 560, .55 * q)


# ---------- đọc trang giấy
def sheet(c, t, lit, full=False, zoom=1.0, at=(0, 0)):
    back(c, "#1B1916", "#12110F"); c.save(); c.translate(960, 540); c.scale(zoom, zoom); c.translate(-960 - at[0], -540 - at[1]); c.save(); c.translate(960, 540); c.rotate(-.015); fill(c, [(-700, -400), (690, -410), (712, 390), (-180, 408), (-706, 384)], rgb("#8D7F5F"), 12)
    def words(col, dx=0, dy=0):
        text(c, "Biển sẽ đầy lại", dx, -120 + dy, 136, col, "black"); text(c, "sau ba mươi năm.", dx, 60 + dy, 136, col, "black"); text(c, "9 / 1994", 520 + dx, -330 + dy, 58, col, "black")
    c.push_group(); fill(c, [(-700, -400), (690, -410), (712, 390), (-180, 408), (-706, 384)], rgb("#F1DFB2"), 0); words("FFF6DC", 5, 6); words("7A5B32"); boat(c, -330, 270, .62, "#7A5B32"); seal(c, 560, 300, .9, "#A8854E", 9); m = c.pop_group(); g = ca.LinearGradient(-900, 0, -900 + 2000 * max(.02, lit), 0); g.add_color_stop_rgba(0, 1, 1, 1, 1); g.add_color_stop_rgba(.72, 1, 1, 1, .95); g.add_color_stop_rgba(1, 1, 1, 1, 0); c.set_source(m); c.mask(g) if lit < 1 else c.paint(); c.restore(); c.restore()


def boat(c, x, y, s, col, w=11):
    c.save(); c.translate(x, y); c.scale(s, s); p = lambda q, lw=w: stroke(c, q, rgb(col), lw); p([(-260, -40), (-200, 80), (190, 80), (280, -60), (-260, -40)]); p([(-20, -50), (-20, -250)]); p([(-20, -240), (140, -90), (-20, -80)]); c.arc(60, 18, 36, 0, 2 * pi); c.set_source_rgb(*rgb(col)); c.set_line_width(w); c.stroke(); c.restore()


def torch(c, x, y, ang, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); g = ca.LinearGradient(0, 0, 1700, 0); g.add_color_stop_rgba(0, 1, .94, .68, .55 * a); g.add_color_stop_rgba(1, 1, .94, .68, 0); c.set_source(g); c.move_to(0, -50); c.line_to(1700, -330); c.line_to(1700, 330); c.line_to(0, 50); c.close_path(); c.fill(); rect(c, -330, -46, 260, 92, "#3D4048", 11); rect(c, -80, -66, 86, 132, "#C9553C", 11); c.restore()


@insert("rake", "rake2", "rake3", live=True)
def rake(c, t, k, name):
    lit = ez(k, .30, .65) if name == "rake" else 1; sheet(c, t, lit, zoom=1 if name != "rake3" else 1.12 + .05 * k); torch(c, 150, 760 - 40 * (name != "rake"), -.16); name == "rake" and hand(c, [(-200, 1240), (-60, 1000), (20, 830)], "#F6C9A0", LAM, 1.2)


SPOT["rake3"] = (1500, 1000)


@insert("calc", live=True)
def calc(c, t, k, name):
    if k < .42:
        sheet(c, t, 1, zoom=2.1 + .2 * k, at=(420, -300)); torch(c, 100, 900, -.5, .8); return
    board(c, True); c.save(); lined(c, 1300, 820, 1.5); u = (k - .42) / .58; write(c, "1994", -480, -190, 170, "26313D", min(1, u / .22), "black"); write(c, "+ 30", -480, 20, 170, "26313D", min(1, max(0, (u - .25) / .22)), "black")
    if u > .5:
        stroke(c, [(-500, 130), (60, 130)], rgb("#26313D"), 12)
    write(c, "2024", -480, 260, 190, "C9553C", min(1, max(0, (u - .55) / .25)), "black"); c.restore()


@insert("boatdraw", live=True)
def boatdraw(c, t, k, name):
    sheet(c, t, 1, zoom=2.0 + .25 * k, at=(-330, 290)); torch(c, 60, 980, -.4, .7); q = ez(k, .5, .2)
    if q:
        z = 2.0 + .25 * k; x = 960 + (-330 + 60 * .62 + 330) * z; y = 540 + (270 + 18 * .62 - 290) * z; c.arc(x, y, 92, -1, -1 + 2 * pi * q); c.set_source_rgb(*GOLD); c.set_line_width(14); c.stroke()


@insert("blanket", live=True)
def blanket(c, t, k, name):
    back(c, "#4A3C33", "#2E261F", 900); glow(c, 1500, 300, 900, (1, .78, .4), .40); q = ez(t, .5, .9); actor(c, "cucla", "front", 960, 1180, 980, shadow=False); y = -420 * (1 - q); P = [(610, 1140), (640, 900), (760, 800), (900, 842), (960, 900), (1020, 842), (1160, 800), (1280, 900), (1310, 1140)]
    fill(c, [(a, b + y) for a, b in P], rgb("#4F7F95"), 13); stroke(c, [(760, 806 + y), (900, 850 + y), (960, 908 + y), (1020, 850 + y), (1160, 806 + y)], rgb("#FFF4E2"), 20); [oval(c, x, 1010 + y, 15, 15, rgb("#8FB0BC"), 4) for x in (720, 840, 1080, 1200)]; u = ez(t, 1.8, .8)
    for s in (-1, 1):
        x = 960 + s * (290 + 260 * u); hand(c, [(960 + s * 1150, 1000 + y * .3), (960 + s * 760, 930 + y * .6), (x, 856 + y)], TIN, ORANGE, 1.15)


SPOT["blanket"] = (1480, 330)


# ---------- con thuyền
def wreck(c, x, y, s, t, rise=1.0):
    """Mũi thuyền cũ nghiêng trên cát, miếng vá tròn ở mạn."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-.10); c.translate(0, 330 * (1 - rise)); fill(c, [(-620, -250), (-470, 60), (430, 90), (700, -330), (420, -240), (-300, -200)], (.10, .13, .19), 12); [stroke(c, [(-590 + i * 40, -190 + i * 70), (640 - i * 70, -230 + i * 84)], (.17, .21, .29), 8) for i in range(4)]; stroke(c, [(-620, -250), (-300, -200), (420, -240), (700, -330)], (.36, .46, .58), 9); r = random.Random(4); [oval(c, -420 + r.random() * 800, 10 + r.random() * 60, 12, 9, (.30, .36, .42), 3) for _ in range(18)]; a = .65 + .35 * sin(t * 2); glow(c, 170, -90, 170, GOLD, .35 * a * rise); c.arc(170, -90, 66, 0, 2 * pi); c.set_source_rgb(.30, .24, .17); c.fill_preserve(); c.set_source_rgba(*GOLD, .9); c.set_line_width(8); c.stroke(); [oval(c, 170 + 48 * cos(i * pi / 3), -90 + 48 * sin(i * pi / 3), 6, 6, (.05, .06, .08)) for i in range(6)]; c.restore()


@insert("boat_rise", live=True)
def boat_rise(c, t, k, name):
    night_sea(c, t, .12, .5); far_light(c, t, 1, pi + .10 + .28 * sin(t * .55), 1600); q = ez(k, .18, .62); fill(c, [(-40, 1120)] + [(x, 900 - 50 * q + 26 * sin(x * .0035 + 1)) for x in range(-40, 2000, 60)] + [(1980, 1120)], (.17, .18, .19), 0); wreck(c, 760, 900, 1.0, t, q); y = 800 + 210 * q + 6 * sin(t * 1.6); P = [(x, y + 16 * sin(x * .006 + t * .9)) for x in range(-40, 2000, 60)]
    fill(c, P + [(1980, 1120), (-40, 1120)], (.030, .075, .125), 0); stroke(c, P, (.45, .62, .74), 7)


@insert("end_boat", live=True)
def end_boat(c, t, k, name):
    """Nhìn vào lòng thuyền: trống không → câu treo → tên tập sau."""
    from longform.inserts import META
    if t < 4.2:
        z = 1 + .16 * ez(t, 0, 4.2); back(c, "#0D1626", "#070C16"); c.save(); c.translate(960, 560); c.scale(z, z); c.translate(-960, -560); fill(c, [(960, 40), (1330, 230), (1490, 620), (1400, 1120), (520, 1120), (430, 620), (590, 230)], (.16, .19, .25), 16); fill(c, [(960, 130), (1260, 280), (1390, 620), (1320, 1120), (600, 1120), (530, 620), (660, 280)], (.07, .09, .13), 11); [stroke(c, [(960 + d * .35, 150), (960 + d, 1120)], (.13, .16, .22), 8) for d in (-300, -150, 0, 150, 300)]
        for y, w in ((420, 330), (760, 430)):
            fill(c, [(960 - w, y), (960 + w, y), (960 + w + 10, y + 80), (960 - w - 10, y + 80)], (.24, .22, .22), 11)
        stroke(c, [(620, 980), (820, 900), (900, 1010), (1080, 930)], (.34, .32, .28), 16); g = ez(t, .6, 1.0); c.restore(); x = -400 + 2700 * ((t / 4.2) ** 1.0); G = ca.LinearGradient(x - 420, 0, x + 420, 0); G.add_color_stop_rgba(0, 1, .9, .55, 0); G.add_color_stop_rgba(.5, 1, .9, .55, .30); G.add_color_stop_rgba(1, 1, .9, .55, 0); c.set_source(G); c.paint()
        if t > 3.9:
            c.set_source_rgba(0, 0, 0, (t - 3.9) / .3); c.paint()
        return
    u = t - 4.2; night_sea(c, t, .25 + .4 * max(0, sin(min(pi, u * .5))), ez(u, .1, 1.0)); far_light(c, t, 1, pi + .30 - .10 * u, 1640)
    for i, q in enumerate(("TRÊN THUYỀN", "KHÔNG CÓ AI.")):
        a = ez(u, .3 + .5 * i, .7); big(c, q, 130, 236 + i * 168 + 20 * (1 - a), 150, "FFC400" if i else "FFFFFF", a, "l")
    d = ez(u, 2.9, .7)
    if d:
        c.rectangle(134, 762, 8, 112 * d); c.set_source_rgba(*GOLD, 1); c.fill(); big(c, f"Tập {META['no'] + 1}", 168, 780, 40, "BFD7DF", d, "l", "inter"); big(c, META["next"], 166, 846, 70, "FFFFFF", d, "l")
