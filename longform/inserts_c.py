"""Cận cảnh đạo cụ, kho 3 (từ Tập 3): thuyền cũ, hộp thiếc, ảnh tặng, ký ức trên thuyền, máy đo 47. Cùng luật inserts.py."""
from math import cos, pi, sin
import random

import cairocffi as ca
from visual_v22.engine import fill, oval, rgb, stroke
from longform.inserts import (GOLD, H, ORANGE, REG, SPOT, TIN, TOP, W, WHITE, actor, back, big, far_light, glow, hand, insert, lighthouse, night_sea, paper, person, rect, text)
from longform.inserts_b import (BLUE, C1, C2, DAU, INK, LAM, MAM, RIM, SKIN2, VIEN, blueish, board, ez, forget, hand_tip, lined, man, rain, ring, room, seal, stand_, stars, team_card, tray, vig, write)

TOP |= {"gift", "photo_back", "pocket_pat", "hook", "fish_drop", "basket_drop", "tape", "photo_who", "safe"}
SKY = ((0, "#6F9CC4"), (.62, "#A9C2D2"), (1, "#EBDCC3"))
DAWN = ((0, "#5D6E99"), (.6, "#D7A48C"), (1, "#F3D5A8"))


def sky(c, stops=SKY, hy=620):
    g = ca.LinearGradient(0, 0, 0, hy); [g.add_color_stop_rgb(t, *rgb(col)) for t, col in stops]; c.set_source(g); c.paint()
    fill(c, [(-20, hy), (1940, hy), (1940, 1100), (-20, 1100)], rgb("#5E93A4"), 0); [stroke(c, [(x, y), (x + 90, y + 6)], rgb("#E9F2EF"), 4) for x, y in ((150, 700), (700, 660), (1300, 720), (1650, 680), (420, 780), (1100, 800))]


def cliff(c, x, y, s, col="#7C7570"):
    fill(c, [(x - 420 * s, y), (x - 380 * s, y - 420 * s), (x - 200 * s, y - 690 * s), (x - 20 * s, y - 760 * s), (x + 170 * s, y - 610 * s), (x + 330 * s, y - 360 * s), (x + 430 * s, y)], rgb(col), 10); fill(c, [(x - 380 * s, y - 420 * s), (x - 200 * s, y - 690 * s), (x - 20 * s, y - 760 * s), (x - 60 * s, y - 800 * s), (x - 260 * s, y - 720 * s), (x - 400 * s, y - 450 * s)], rgb("#7C9468"), 6)


def hull(c, x, y, s, rot=-.08, k_=True, patch=True, new=False):
    """Con thuyền nằm nghiêng nhìn từ mạn: miếng vá tròn, chữ K ở mạn bên kia (k_ = vẽ chữ K mờ)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); body = "#7A5C3E" if new else "#4A3A2E"
    fill(c, [(-560, 0), (-470, -170), (380, -190), (600, -330), (520, -60), (300, 10)], rgb(body), 11); fill(c, [(-470, -170), (380, -190), (600, -330), (560, -350), (360, -225), (-490, -205)], rgb("#8A6A4C" if new else "#6B5646"), 7)
    for i in range(4):
        stroke(c, [(-500 + i * 18, -40 - i * 34), (480 - i * 14, -60 - i * 34)], rgb("#5B452F" if new else "#2E241D"), 6)
    if patch:
        c.arc(150, -105, 54, 0, 2 * pi); c.set_source_rgb(*rgb("#A07A52" if new else "#8A6A4C")); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke(); [oval(c, 150 + 40 * cos(i * pi / 3), -105 + 40 * sin(i * pi / 3), 5, 5, INK) for i in range(6)]
    if k_:
        stroke(c, [(-260, -40), (-270, -150)], rgb("#9A8468"), 10); stroke(c, [(-210, -150), (-265, -95), (-205, -40)], rgb("#9A8468"), 10)
    if not new:
        r = random.Random(3); [oval(c, -480 + r.random() * 900, -20 - r.random() * 60, 12, 9, rgb("#C9C2B4"), 3) for _ in range(16)]
    stroke(c, [(-90, -190), (-80, -520)], INK, 26); stroke(c, [(-90, -190), (-80, -520)], rgb("#5B4A3E"), 14); c.restore()


def sand(c, y=760):
    fill(c, [(-20, y), (1940, y - 40), (1940, 1100), (-20, 1100)], rgb("#C4B292"), 8); r = random.Random(6); [stroke(c, [(x, yy), (x + 60, yy - 6)], rgb("#A9987F"), 4) for x, yy in ((r.random() * W, y + 30 + r.random() * 280) for _ in range(40))]


# ---------- 1. phát hiện lúc rạng sáng
# ---------- 2. so ảnh, khóa giấy
def photo(c, x, y, s, rot, draw):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); rect(c, -380, -290, 760, 600, "#FBF8F0", 8); c.rectangle(-340, -250, 680, 470); c.save(); c.clip(); draw(); c.restore(); c.rectangle(-340, -250, 680, 470); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke(); c.restore()


def sketch_boat():
    rect = None; back_ = (.92, .86, .70); return back_


@insert("photos2", live=True)
def photos2(c, t, k, name):
    board(c)
    def a():
        c.set_source_rgb(.93, .87, .70); c.paint(); from longform.inserts_b import boat
        boat(c, 0, 20, .9, "#7A5B32")
    def b():
        c.save(); c.translate(-960, -620); sky(c, SKY, 380); sand(c, 520); hull(c, 980, 760, .78, -.08, False); c.restore()
    q = ez(t, 0, .5); photo(c, 520, 500 + 600 * (1 - q), .95, -.05, a); u = ez(t, .5, .5); photo(c, 1400, 520 + 600 * (1 - u), .95, .04, b)
    if k > .55:
        a_ = ez(k, .55, .12)
        for x, y in ((520 + 50, 512), (1400 + 135, 455)):
            c.arc(x, y, 88, 0, 2 * pi * a_); c.set_source_rgb(*GOLD); c.set_line_width(12); c.stroke()
    hand_tip(c, 1000 + 400 * ez(k, .55, .3), 860, WHITE, 2.9 if k < .55 else 2.9, 1.0)


@insert("safe", live=True)
def safe(c, t, k, name):
    back(c, "#8C9DA5", "#6F8089"); rect(c, 560, 120, 800, 900, "#5B6670", 14); rect(c, 610, 170, 700, 800, "#6F7C86", 9); oval(c, 1180, 560, 70, 70, rgb("#C9CED6"), 10); [stroke(c, [(1180, 560), (1180 + 54 * cos(a), 560 + 54 * sin(a))], INK, 7) for a in (0, 2.1, 4.2)]
    q = ez(t, .2, .9); c.save(); c.translate(610 + 700 * (1 - q) * 0, 0); fill(c, [(610, 170), (610 + 700 * q, 170 - 40 * (1 - q)), (610 + 700 * q, 970 + 40 * (1 - q)), (610, 970)], rgb("#76838D"), 10); c.restore()
    if q < .9:
        c.save(); c.translate(880, 560 - 300 * ez(t, 0, .4)); c.rotate(-.05); fill(c, [(-180, -130), (180, -140), (190, 130), (-180, 140)], rgb("#EBD9AE"), 8); c.restore()
    u = ez(t, 1.2, .5)
    if u:
        keyx = 1180; stroke(c, [(keyx, 560), (keyx + 20, 560)], INK, 10); c.save(); c.translate(1180, 560); c.rotate(pi / 2 * u); rect(c, -12, -70, 24, 80, "#D9B35A", 6); c.restore()
    hand(c, [(1700, 1260), (1500, 900), (1240, 600)], "#F6C9A0", LAM, 1.15)


# ---------- 3. bến cá: bà Mầm
@insert("wrist", live=True)
def wrist(c, t, k, name):
    back(c, "#BFB29B", "#A79A83"); q = ez(t, .2, .6); hand(c, [(2000, 900), (1500, 700), (1050, 560)], TIN, ORANGE, 1.3); hand(c, [(-200, 300), (400, 450), (720 + 260 * q, 520 + 20 * q)], SKIN2, MAM, 1.25); g = .25 * ez(t, .7, .5); glow(c, 1000, 540, 300, (1, .8, .5), g)


# ---------- 4–5. bãi đá
@insert("hull_k", live=True)
def hull_k(c, t, k, name):
    back(c, "#3E3128", "#2E241D"); [stroke(c, [(-20, y), (1940, y - 60)], rgb("#2A211A"), 12) for y in range(140, 1100, 170)]; z = 1 + .08 * k; c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960, -540)
    a = .45 + .4 * ez(t, .6, .8); [stroke(c, q, (.62 * a + .2, .52 * a + .17, .40 * a + .14), 46) for q in ([(760, 250), (740, 830)], [(1180, 240), (800, 540), (1200, 850)])]; c.restore(); r = random.Random(4); [oval(c, r.random() * W, r.random() * H, 14, 10, rgb("#C9C2B4"), 3) for _ in range(30)]
    hand_tip(c, 1500 - 200 * ez(t, .1, .6), 860, TIN, 2.8, 1.1, ORANGE) if t > .9 else None


@insert("gap", live=True)
def gap(c, t, k, name):
    """Nhìn qua khe ván thủng: dưới ghế có chiếc hộp vuông."""
    back(c, "#3E3128", "#2E241D"); c.save(); c.rectangle(620, 360, 700, 380); c.clip(); back(c, "#141A20", "#0B0F14"); rect(c, 680, 420, 600, 70, "#3E3128", 7); rect(c, 720, 490, 40, 220, "#3E3128", 6); rect(c, 1200, 490, 40, 220, "#3E3128", 6)
    a = .5 + .5 * ez(t, .5, .8); rect(c, 880, 560, 220, 150, "#6F7C86", 8); stroke(c, [(880, 600), (1100, 600)], rgb("#9AA4AC"), 6); glow(c, 990, 630, 260, (1, .85, .5), .3 * a); c.restore()
    fill(c, [(620, 360), (1320, 330), (1340, 380), (600, 400)], rgb("#4A3A2E"), 9); fill(c, [(600, 740), (1340, 760), (1320, 800), (620, 790)], rgb("#4A3A2E"), 9); c.rectangle(620, 360, 700, 380); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()


@insert("hook", live=True)
def hook(c, t, k, name):
    back(c, "#C4B292", "#A9987F"); hull(c, 1260, 520, 1.3, -.05, False, False); q = ez(k, .25, .55); bx = 1260 - 640 * q; by = 690 + 220 * ez(k, .70, .2)
    rect(c, bx - 110, by - 80, 220, 150, "#6F7C86", 8); stroke(c, [(bx - 110, by - 40), (bx + 110, by - 40)], rgb("#9AA4AC"), 6); [oval(c, bx - 60 + i * 45, by + 20, 10, 8, rgb("#A0522D")) for i in range(4)]
    stroke(c, [(-60, 200), (bx - 60, by - 120), (bx - 120, by - 70)], INK, 22); stroke(c, [(-60, 200), (bx - 60, by - 120), (bx - 120, by - 70)], rgb("#8A9097"), 11); hand(c, [(-300, 300), (-100, 240), (60, 220)], TIN, ORANGE, 1.1)


@insert("tin_sand", live=True)
def tin_sand(c, t, k, name):
    back(c, "#C4B292", "#A9987F"); r = random.Random(8); [stroke(c, [(x, y), (x + 70, y - 6)], rgb("#A9987F"), 5) for x, y in ((r.random() * W, r.random() * H) for _ in range(50))]; c.save(); c.translate(960, 600); c.rotate(-.06)
    fill(c, [(-330, -160), (330, -175), (345, 165), (-340, 180)], rgb("#6F7C86"), 13); fill(c, [(-340, -170), (340, -186), (345, -120), (-340, -105)], rgb("#8A949C"), 10)
    for _ in range(26):
        oval(c, -300 + r.random() * 600, -150 + r.random() * 300, 10 + r.random() * 30, 8 + r.random() * 20, rgb(r.choice(("#A0522D", "#8B4A2B", "#B8693A"))))
    c.restore(); glow(c, 960, 600, 420, (1, .85, .5), .2 + .1 * sin(t * 2)); hand_tip(c, 1340, 820 - 20 * sin(t * 2), "#F6C9A0", 2.6, .95, LAM)


@insert("pano2", live=True)
def pano(c, t, k, name):
    """Ảnh toàn cảnh bãi đá. pano2: phóng to góc đồi, có chân máy ba chân và bóng người."""
    z = 1 if name == "pano" else 1 + 2.2 * ez(k, .1, .5); c.save(); c.translate(380, 250); c.scale(z, z); c.translate(-380, -250); sky(c, SKY, 560); sand(c, 700); cliff(c, 360, 960, 1.4); hull(c, 1320, 870, .78, -.08)
    x, y = 380, 245; [stroke(c, [(x, y), (x + d, y + 70)], INK, 5) for d in (-30, 0, 30)]; rect(c, x - 34, y - 26, 60, 26, "#3E5F8A", 4); fill(c, [(x + 52, y + 70), (x + 50, y - 10), (x + 66, y - 40), (x + 82, y - 10), (x + 80, y + 70)], (.15, .18, .24), 3); oval(c, x + 66, y - 54, 14, 14, (.15, .18, .24))
    c.restore()
    if name == "pano":
        c.set_source_rgba(1, 1, 1, max(0, 1 - t / .3)); c.paint()
    else:
        a = ez(k, .65, .15); c.arc(480, 380, 300, 0, 2 * pi * a); c.set_source_rgb(*GOLD); c.set_line_width(14); c.stroke()


@insert("walkie2", live=True)
def walkie2(c, t, k, name):
    sky(c, SKY, 560); sand(c, 720); hull(c, 1500, 900, .7); j = 5 * sin(t * 34); c.save(); c.translate(960 + j, 560); c.rotate(.10); stroke(c, [(-90, -300), (-90, -560)], INK, 46); stroke(c, [(-90, -300), (-90, -560)], rgb("#3D4048"), 26); rect(c, -170, -310, 340, 640, "#F2B21C", 13); rect(c, -120, -260, 240, 130, "#14212B", 8); text(c, "47", 0, -194, 80, "9BE08A"); [stroke(c, [(-110, -70 + i * 46), (110, -70 + i * 46)], INK, 12) for i in range(5)]; c.restore(); hand(c, [(1500, 1300), (1360, 1080), (1170, 800)], TIN, DAU, 1.35)
    for i in range(3):
        q = (t * 1.2 + i / 3) % 1; c.arc(960, 560, 250 + 520 * q, pi - .55, pi + .55); c.set_source_rgba(1, .85, .4, 1 - q); c.set_line_width(13); c.stroke()


SPOT["walkie2"] = (520, 560)


# ---------- 6. món quà
def gift_photo(c, back_=False, text_=True):
    """Tấm ảnh nhỏ (ảnh nhóm ở phòng đèn); mặt sau có dòng chữ bác Tín viết."""
    if not back_:
        team_card(c, "", s=.5); return
    c.save(); c.translate(960, 540); c.scale(.5, .5); c.translate(-960, -540); paper(c, 1180, 900, -2); text_ and (text(c, "Đi đâu cũng được.", 0, -80, 110, "2F5C8A", "inter"), text(c, "Nhớ đường về.", 0, 110, 120, "2F5C8A", "inter")); c.restore()


@insert("gift", live=True)
def gift(c, t, k, name):
    board(c); q = ez(t, .2, .9); c.save(); c.translate(500 * (1 - q), 60 * (1 - q)); gift_photo(c); c.restore(); hand(c, [(1980, 900), (1700, 760), (1340 + 500 * (1 - q), 620)], TIN, ORANGE, 1.15)
    u = ez(t, 1.6, .6)
    if u:
        hand(c, [(-100, 1300), (300, 1000), (600 + 60 * u, 820 - 40 * u)], WHITE, None, 1.05)


@insert("photo_back", live=True)
def photo_back(c, t, k, name):
    board(c); s = cos(pi * ez(t, .1, .7)); c.save(); c.translate(960, 0); c.scale(max(.02, abs(s)), 1); c.translate(-960, 0); gift_photo(c, s < 0, s < 0); c.restore(); c.save(); c.translate(960, 540); c.scale(2, 2); c.translate(-960, -540); c.restore()
    if s < 0:
        c.save(); c.translate(960, 540); c.scale(1.8, 1.8); c.translate(-960, -540); gift_photo(c, True); c.restore()


@insert("pocket_pat", live=True)
def pocket_pat(c, t, k, name):
    back(c, "#C9A04A", "#A57F2E"); fill(c, [(300, 0), (1620, 0), (1660, 1100), (260, 1100)], rgb("#FFC400"), 10); stroke(c, [(300, 260), (1620, 260)], INK, 14); fill(c, [(1000, 300), (1500, 300), (1480, 800), (1020, 800)], rgb("#E8B000"), 10)
    q = ez(t, .1, .7); c.save(); c.translate(1250, 300 - 360 * (1 - q)); c.rotate(-.05); rect(c, -200, -260, 400, 300, "#FBF8F0", 7); c.restore(); fill(c, [(1000, 300), (1500, 300), (1500, 420), (1000, 420)], rgb("#E8B000"), 10)
    d = 30 * abs(sin(max(0, t - 1.0) * 9)) * (1 < t < 1.7); hand(c, [(1250, 1300), (1250, 900), (1250, 560 + d)], WHITE, None, 1.2)


# ---------- 7. mở hộp, trang năm
def page5(c, x, y, s, rot=-.04, notes=True):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); fill(c, [(-420, -280), (410, -290), (430, 270), (-80, 290), (-430, 262)], rgb("#E7D2A2"), 10); text(c, "5", 330, -200, 90, "7A5B32", "black")
    if notes:
        [stroke(c, [(-330, -150 + i * 26), (220, -150 + i * 26)], rgb("#7A5B32"), 3) for i in range(5)]
        for i, (a, b) in enumerate(((-260, -150), (-150, -124), (-40, -98), (70, -124))):
            oval(c, a, b + 8, 20, 15, rgb("#7A5B32")); stroke(c, [(a + 18, b + 6), (a + 18, b - 70)], rgb("#7A5B32"), 5)
    B_ = rgb("#7A5B32"); [stroke(c, [(-400 + i * 50, 70 + 10 * sin(i * 1.6)), (-350 + i * 50, 70 + 10 * sin(i * 1.6 + 1.6))], B_, 4) for i in range(16)]          # mặt nước
    fill(c, [(-420, 30), (-330, 20), (-300, 70), (-420, 75)], rgb("#C9B486"), 5)                                                                  # bờ
    c.save(); c.translate(-120, 190); c.move_to(-10, -80); c.curve_to(70, -95, 95, -10, 50, 30); c.curve_to(25, 55, 35, 85, 0, 90); c.curve_to(-35, 92, -50, 60, -40, 40)
    c.set_source_rgb(*B_); c.set_line_width(9); c.stroke(); c.move_to(5, -45); c.curve_to(45, -50, 50, 0, 15, 15); c.set_line_width(6); c.stroke(); c.restore()                   # chiếc tai dưới nước
    stroke(c, [(-130, 112), (-200, 140), (-300, 120), (-360, 50)], B_, 5)                                                                   # dây lên bờ
    for i in range(3):
        y0 = -10 - i * 40; fill(c, [(330 - 20 + i * 3, y0), (330 - 17 + i * 3, y0 - 40), (330 + 17 - i * 3, y0 - 40), (330 + 20 - i * 3, y0)], (.91, .82, .63), 4)
    fill(c, [(312, -130), (330, -150), (348, -130)], B_, 4)                                                                                     # hải đăng nhỏ
    stroke(c, [(-20, 180), (120, 100), (240, 20)], B_, 6); fill(c, [(270, 0), (230, 10), (250, 40)], B_, 0); c.restore()


@insert("open_tin", live=True)
def open_tin(c, t, k, name):
    board(c, True); c.save(); c.translate(960, 620); fill(c, [(-420, -200), (420, -215), (435, 205), (-430, 220)], rgb("#6F7C86"), 13); fill(c, [(-380, -160), (380, -172), (392, 170), (-388, 180)], rgb("#2B3036"), 8)
    q = ez(t, .2, .8); c.save(); c.translate(0, -200 - 380 * q); c.rotate(-.4 * q); fill(c, [(-430, -30), (430, -45), (440, 40), (-440, 50)], rgb("#8A949C"), 11); c.restore(); c.restore()
    u = ez(t, 1.0, .9); u and (c.save(), c.translate(0, -180 * u), page5(c, 960, 640, .55 * (.6 + .4 * u)), c.restore()); [glow(c, 960, 560, 420, (1, .85, .5), .3 * u)]


@insert("tape", live=True)
def tape(c, t, k, name):
    board(c, True); q = ez(t, .2, .9); rect(c, 120, 640, 1700 * q, 46, "#FFC400", 5); [stroke(c, [(140 + i * 60, 648), (170 + i * 60, 680)], rgb("#E0A800"), 4) for i in range(int(28 * q))]; page5(c, 1250, 330, .55)
    u = ez(t, 1.2, .8); actor(c, "cucla", "front", 560 - 300 * (1 - u), 1210, 760, shadow=False)


@insert("slip", live=True)
def slip(c, t, k, name):
    """Trang giấy dính nhíp rồi tuột, rơi ngay trước mặt Cục Lạ."""
    board(c, True); rect(c, 120, 900, 1700, 46, "#FFC400", 5); q = ez(t, .6, .9); x, y = 1250 - 500 * q, 330 + 460 * q * q; page5(c, x, y, .55, -.04 + .5 * q * (1 - q) * 2)
    stroke(c, [(x + 600 + 200 * q, y - 500), (x + 160 + 40 * (1 - q), y - 140)], INK, 18); stroke(c, [(x + 600 + 200 * q, y - 500), (x + 160 + 40 * (1 - q), y - 140)], rgb("#C9CED6"), 9); hand(c, [(x + 1000, y - 900), (x + 860, y - 700), (x + 640 + 200 * q, y - 520)], "#F6C9A0", LAM, 1.1)


@insert("touch3", "touch4", live=True)
def touch3(c, t, k, name):
    """Như touch/touch2 nhưng là trang năm, ngay mép bàn."""
    x0, y0 = 760, 760
    if name == "touch3":
        z = 1 + .3 * ez(k, 0, 1); q = ez(k, .05, .95) * .86
    else:
        z = 1.3 + .25 * ez(t, 0, 1.2); q = .86 + .14 * ez(t, 0, .28)
    c.save(); c.translate(x0, y0); c.scale(z, z); c.translate(-x0, -y0); board(c, True); page5(c, 1000, 760, .62); hand_tip(c, x0 - 400 * (1 - q), y0 + 240 * (1 - q), WHITE, 2.55, 1.15)
    if name == "touch4" and t > .28:
        glow(c, x0, y0, 240 + 500 * min(1, t - .28), BLUE, .95)
    c.restore()
    if name == "touch4" and t > .28:
        u = t - .28; blueish(c, min(1, u / .8)); ring(c, x0, y0, u, 1400); glow(c, x0, y0, 300 + 900 * min(1, u), BLUE, .8)


# ---------- 8. ký ức trên thuyền
def woman(c, x, y, s, f=1, sing=0.0):
    """Bóng người phụ nữ ngồi ôm gối, tóc dài, không thấy mặt."""
    c.save(); c.translate(x, y); c.scale(s * f, s); fill(c, [(-130, 0), (-120, -150), (-70, -300), (40, -300), (110, -160), (140, 0)], rgb(C2), 10); fill(c, [(-40, -150), (110, -170), (150, -60), (120, 0), (-20, -40)], rgb(C1), 8)
    oval(c, -10, -370, 80, 86, rgb("#3E6484"), 10); fill(c, [(-90, -380), (-80, -460), (0, -480), (80, -440), (100, -360), (90, -200), (40, -260), (-60, -250), (-100, -300)], rgb(C1), 8); stroke(c, [(20, -470), (90, -420), (96, -330)], rgb(RIM), 6); c.restore()
    if sing:
        for i in range(3):
            u = (sing + i / 3) % 1; nx, ny = x + f * (120 + 160 * u) * s, y - (420 + 220 * u) * s; oval(c, nx, ny, 20 * s, 15 * s, (.8, .92, 1)); stroke(c, [(nx + 18 * s, ny), (nx + 18 * s, ny - 70 * s)], (.8, .92, 1), 6 * s)


def deck(c, t, wet=False):
    g = ca.LinearGradient(0, 0, 0, 640); g.add_color_stop_rgb(0, .03, .07, .17); g.add_color_stop_rgb(1, .10, .20, .38); c.set_source(g); c.paint(); glow(c, 1500, 180, 300, (.85, .93, 1), .7); oval(c, 1500, 180, 70, 70, (.92, .96, 1))
    r = random.Random(5); [oval(c, r.random() * W, r.random() * 560, 3, 3, (1, 1, .95)) for _ in range(70)]; fill(c, [(-20, 640), (1940, 640), (1940, 780), (-20, 780)], rgb("#17304F"), 0); [stroke(c, [(x, 650 + (x % 7) * 15), (x + 90, 655 + (x % 7) * 15)], (.55, .72, .88), 4) for x in range(40, 1900, 170)]
    fill(c, [(-60, 1100), (-60, 760), (300, 700), (1620, 700), (1980, 760), (1980, 1100)], rgb("#2A3B55"), 12); [stroke(c, [(x, 720), (x * 1.15 - 140, 1100)], rgb("#1E2D44"), 8) for x in range(160, 1800, 180)]; stroke(c, [(300, 700), (1620, 700)], rgb(RIM), 6)


@insert("mem_wave2", live=True)
def mem_wave2(c, t, k, name):
    room(c, "station", "wide"); a = max(0, 1 - ez(t, .5, 1.3)); r = 2300 * ez(t, .1, 2.2)
    if a:
        c.push_group(); person(c, "lam", "worry", "surprise", 560, 980, 2.0, 1); person(c, "tin", "surprise", "surprise", 1500, 990, 2.0, -1); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.save(); c.arc(960, 700, max(1, r), 0, 2 * pi); c.clip(); deck(c, t); c.restore(); c.arc(960, 700, max(1, r), 0, 2 * pi); c.set_source_rgba(*BLUE, .85); c.set_line_width(30); c.stroke(); actor(c, "cucla", "rear180", 960, 1010, 470)


@insert("mem_boat", "mem_box", "mem_sing", "mem_turn", live=True)
def mem_boat(c, t, k, name):
    deck(c, t); vig(c, .6); bob = 6 * sin(t * 1.3); c.save(); c.translate(0, bob)
    if name == "mem_box":
        q = ez(t, .2, 1.0); man(c, 820, 980, 1.2, True, [[(60, -150), (120 + 120 * q, -60 + 60 * q)]]); rect(c, 900 + 120 * q, 900 + 50 * q, 150, 100, "#9AA4AC", 7); rect(c, 980, 950, 600, 50, "#3A4E6C", 8); woman(c, 1420, 980, 1.0, -1)
    else:
        man(c, 700, 980, 1.2, True); woman(c, 1320, 980, 1.05, -1 if name != "mem_turn" else 1, t * .6 if name == "mem_sing" else 0)
    c.restore()
    if name == "mem_boat":
        actor(c, "cucla", "rear180", 330, 1190, 620, shadow=False)
    if name == "mem_turn":
        hand(c, [(60, 1300), (330, 1010), (640, 800)], WHITE, None, 1.35)


SPOT["mem_sing"] = (1320, 300); SPOT["mem_box"] = (900, 330); SPOT["mem_turn"] = (1320, 300)


# ---------- hiện tại: cứng người, bác Tín kéo ra, quên
@insert("frozen2", "pull2", live=True)
def frozen2(c, t, k, name):
    room(c, "station", "wide", "night", 1.25); j = 9 * sin(t * 11); pulled = name == "pull2" and t > 1.0
    person(c, "lam", "worry", "worry", 1660, 1230, 2.6, -1); stand_(c, 1345, 660, 300); x = 900 - (120 * ez(t, 1.0, .25) if name == "pull2" else 0)
    actor(c, "cucla", "point" if not pulled else "strain", x, 1070, 800)
    if not pulled:
        g = .75 + .25 * sin(t * 6); glow(c, 1245, 640, 330, BLUE, .9 * g); glow(c, x + 30, 480, 620, BLUE, .30 * g)
    else:
        ring(c, 1395, 640, max(0, .75 - (t - 1.0)), 700, .9)
    if name == "pull2":
        q = ez(t, .2, .7); hand(c, [(1700, -200), (1400, 300), (1180 - 40 * ez(t, 1.0, .25), 640 - 60 * q)], TIN, ORANGE, 1.25)
    else:
        person(c, "tin", "surprise", "talk" if int(t * 5) % 2 else "surprise", 500 + j, 1180, 2.5, 1)


@insert("forget_gift", live=True)
def forget_gift(c, t, k, name):
    """Khoảnh khắc được tặng ảnh trắng dần."""
    g = ca.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .04, .08, .16); g.add_color_stop_rgb(1, .02, .04, .09); c.set_source(g); c.paint(); glow(c, 960, 520, 900, BLUE, .22)
    c.save(); c.translate(960, 540); c.rotate(.015 * sin(t * .8)); c.scale(.84, .84); c.translate(-960, -540); c.rectangle(0, 0, W, H); c.clip(); gift(c, 2.3, 1, "gift"); blueish(c, .35); c.restore()
    q = ez(t, .9, 3.1); c.save(); c.translate(960, 540); c.scale(.84, .84); c.rectangle(-960, -540, W, H); c.clip(); r = 760 * (1 - q); G = ca.RadialGradient(0, -60, max(0, r - 160), 0, -60, r + 60); G.add_color_stop_rgba(0, .985, .965, .92, min(1, q * 1.15) ** 3); G.add_color_stop_rgba(1, .985, .965, .92, min(1, q * 6)); c.set_source(G); c.paint(); c.restore()


@insert("photo_who", live=True)
def photo_who(c, t, k, name):
    back(c, "#5E4A38", "#3E3128"); glow(c, 960, 400, 800, (1, .8, .45), .3); c.save(); c.translate(0, 10 * sin(t * 1.3)); gift_photo(c); c.restore(); hand(c, [(200, 1300), (400, 1000), (560, 820)], WHITE, None, 1.1); hand(c, [(1720, 1300), (1520, 1000), (1360, 820)], WHITE, None, 1.1)
    a = ez(t, .6, .5); big(c, "?", 1500, 250, 200, "FFC400", a)


@insert("labnote2", live=True)
def labnote2(c, t, k, name):
    board(c, True); c.save(); lined(c, 1300, 820, -1.5); text(c, "CỤC LẠ", 0, -320, 62, "7B4FA6"); write(c, "Lần 1: quên lúc đặt tên đội.", -540, -160, 66, "26313D", 1); write(c, "Lần 2: quên lúc được tặng ảnh.", -540, 0, 66, "26313D", min(1, t / 1.2)); q = ez(t, 1.4, .4)
    if q:
        c.save(); c.translate(-415, 0); c.scale(1, .55); c.arc(0, 0, 140, -1, -1 + 2 * pi * q); c.restore(); c.set_source_rgb(*rgb("#C9553C")); c.set_line_width(12); c.stroke()
    c.restore()


@insert("diary2", live=True)
def diary2(c, t, k, name):
    board(c, True); rect(c, 170, 90, 1580, 900, "#4F7F95", 13); rect(c, 200, 120, 750, 840, "#FBF6EA", 8); rect(c, 970, 120, 750, 840, "#FBF6EA", 8); [stroke(c, [(1010, 250 + i * 100), (1680, 250 + i * 100)], rgb("#C7D5DA"), 3) for i in range(7)]
    team_card(c, "", x=-385, y=-20, s=.57, rot=-.03); write(c, "Anh Dấu kể, hôm nay", 240, 760, 40, "2F5C8A", 1); write(c, "mình có một đội.", 240, 820, 40, "2F5C8A", 1)
    L = ("Bác Tín kể: bác", "tặng mình ảnh.", "Mình đã cười."); x = y = None
    for i, s in enumerate(L):
        u = min(1, max(0, (k - .15 - i * .25) / .22)); e = write(c, s, 1030, 220 + i * 200, 80, "2F5C8A", u)
        if u > 0 or x is None:
            x, y = e, 220 + i * 200
    stroke(c, [(x, y + 20), (x + 90, y - 110)], INK, 30); stroke(c, [(x, y + 20), (x + 90, y - 110)], rgb("#FFC400"), 17); hand(c, [(x + 420, y + 720), (x + 260, y + 300), (x + 70, y - 20)], WHITE, None, 1.1)


# ---------- 10. bến cá lúc chiều
@insert("mam_alone", live=True)
def mam_alone(c, t, k, name):
    g = ca.LinearGradient(0, 0, 0, 620); g.add_color_stop_rgb(0, .45, .38, .52); g.add_color_stop_rgb(1, .96, .64, .42); c.set_source(g); c.paint(); glow(c, 1500, 600, 300, (1, .7, .4), .7); fill(c, [(-20, 620), (1940, 620), (1940, 1100), (-20, 1100)], rgb("#4F6E86"), 0)
    fill(c, [(1340, 630), (1390, 585), (1470, 570), (1560, 578), (1640, 600), (1680, 630)], rgb("#5B5560"), 6)                      # đảo đá, hải đăng xa (đèn sáng đứng yên)
    for i, col in enumerate(("#F0EADF", "#C9553C", "#F0EADF", "#C9553C")):
        y0, y1 = 585 - i * 40, 585 - (i + 1) * 40; a, b = 26 - i * 2, 26 - (i + 1) * 2; fill(c, [(1510 - a, y0), (1510 - b, y1), (1510 + b, y1), (1510 + a, y0)], rgb(col), 5)
    rect(c, 1494, 400, 32, 28, "#FFE27A", 5); fill(c, [(1486, 400), (1510, 374), (1534, 400)], rgb("#C9553C"), 5); glow(c, 1510, 414, 110, (1, .9, .55), .55)
    fill(c, [(-20, 1100), (-20, 820), (1940, 800), (1940, 1100)], rgb("#6B5646"), 8); person(c, "mam", "back", "back", 760, 1130, 2.6, 1)
    for i in range(2):
        u = (t * .4 + i / 2) % 1; oval(c, 800 + 120 * u, 500 - 200 * u, 18, 14, (1, .95, .85)); stroke(c, [(818 + 120 * u, 500 - 200 * u), (818 + 120 * u, 440 - 200 * u)], (1, .95, .85), 5)


SPOT["mam_alone"] = (760, 360)


# ---------- 11. nắp chữ V, ánh mắt anh Viễn
@insert("screen_cap", live=True)
def screen_cap(c, t, k, name):
    back(c, "#2B3036", "#1B1F24"); rect(c, 160, 80, 1600, 900, "#14181D", 12); z = 1 + 3.2 * ez(k, .1, .6); c.save(); c.rectangle(200, 120, 1520, 820); c.clip(); c.translate(825, 864); c.scale(z, z); c.translate(-825, -864)
    c.translate(200, 120); c.scale(1520 / W, 820 / H); sky(c, SKY, 560); sand(c, 700); hull(c, 1320, 870, .78, -.08); fill(c, [(680, 1000), (800, 970), (860, 1040), (720, 1070)], rgb("#857C77"), 6); oval(c, 790, 980, 26, 26, rgb("#26313D"), 4); text(c, "V", 792, 982, 26, "FFE7B0"); c.restore()
    if k > .75:
        a = ez(k, .75, .1); c.arc(825, 864, 130, 0, 2 * pi * a); c.set_source_rgb(*GOLD); c.set_line_width(14); c.stroke()


@insert("safe_look", live=True)
def safe_look(c, t, k, name):
    room(c, "station", "wide", "night", 1.1); rect(c, 1420, 380, 300, 520, "#5B6670", 10); oval(c, 1650, 640, 26, 26, rgb("#C9CED6"), 6); person(c, "vien", "back", "back", 640, 1160, 2.5, 1); a = ez(t, .5, 1)
    c.set_source_rgba(0, 0, 0, .35 * a); c.set_fill_rule(ca.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); c.rectangle(1380, 340, 380, 600); c.fill(); c.set_fill_rule(ca.FILL_RULE_WINDING)


# ---------- 12. trang năm và máy đo
@insert("page5_zoom", live=True)
def page5_zoom(c, t, k, name):
    from longform.inserts_b import torch
    back(c, "#1B1916", "#12110F"); z = 1.35 + .25 * k; ox, oy = 60 * k, -120 * k; c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960 + ox, -540 + oy); page5(c, 960, 540, 1.0, -.02, False); c.restore(); torch(c, 120, 900, -.45, .8)
    for (px, py), at in (((-110, 190), .15), ((330, -90), .6)):                       # vòng vàng: chiếc tai, rồi hải đăng
        a = ez(k, at, .15)
        if a:
            c.arc(960 + z * (px + ox), 540 + z * (py + oy), 130, 0, 2 * pi * a); c.set_source_rgb(*GOLD); c.set_line_width(12); c.stroke()


@insert("meter47", live=True)
def meter47(c, t, k, name):
    """Cửa sổ đài trên đồi nhấp sáng → màn hình máy đo dâng lên, dừng ở 47."""
    if k < .32:
        stars(c, t, 900); fill(c, [(-20, 900), (500, 640), (900, 600), (1300, 700), (1940, 900), (1940, 1100), (-20, 1100)], rgb("#101C2C"), 6); rect(c, 820, 470, 220, 140, "#26313D", 7); a = 1 if .12 < k < .2 else 0; rect(c, 860, 500, 60, 50, "#FFE27A" if a else "#3A4658", 4); glow(c, 890, 525, 260, BLUE, .9 * a); return
    back(c, "#14212B", "#0C151D"); rect(c, 200, 140, 1520, 760, "#0E1820", 10); [stroke(c, [(200, y), (1720, y)], rgb("#1E3140"), 3) for y in range(220, 900, 90)]; u = ez(k, .35, .45); P = [(220 + i * 15, 800 - (420 * u) * max(0, sin(i * .05)) ** 2 * (i / 100) - 18 * sin(i * .7 + t * 6)) for i in range(101)]; stroke(c, P, rgb("#9BE08A"), 8)
    v = int(47 * u); big(c, f"{v} Hz", 1500, 260, 110, "9BE08A" if v < 47 else "FFC400", 1); v == 47 and glow(c, 1500, 260, 300, (1, .8, .3), .4 + .2 * sin(t * 6))


@insert("end_q", live=True)
def end_q(c, t, k, name):
    from longform.inserts import META
    u = t; night_sea(c, t, .25 + .4 * max(0, sin(min(pi, u * .5))), ez(u, .1, 1.0)); far_light(c, t, 1, pi + .30 - .10 * u, 1640)
    for i in range(3):
        q = (t * .35 + i / 3) % 1; c.arc(1000, 900, 80 + 600 * q, pi + .2, 2 * pi - .2); c.set_source_rgba(.6, .85, 1, (1 - q) * .5); c.set_line_width(6); c.stroke()
    for i, q in enumerate(META.get("hook", ("AI ĐANG GỌI", "TỪ DƯỚI NƯỚC?"))):
        a = ez(u, .3 + .5 * i, .7); big(c, q, 130, 236 + i * 168 + 20 * (1 - a), 150, "FFC400" if i else "FFFFFF", a, "l")
    d = ez(u, 2.9, .7)
    if d:
        c.rectangle(134, 762, 8, 112 * d); c.set_source_rgba(*GOLD, 1); c.fill(); big(c, f"Tập {META['no'] + 1}", 168, 780, 40, "BFD7DF", d, "l", "inter"); big(c, META["next"], 166, 846, 70, "FFFFFF", d, "l")


# ---------- bản sửa 18/12 theo góp ý chủ kênh (rõ hành động hơn)
def viewfinder(c, t, focus=None, gold=0.0):
    """Khung ngắm máy ảnh: góc vuông trắng, chấm REC, ô lấy nét."""
    for (x, y, dx, dy) in ((110, 80, 1, 1), (1810, 80, -1, 1), (110, 1000, 1, -1), (1810, 1000, -1, -1)):
        stroke(c, [(x, y + 90 * dy), (x, y), (x + 90 * dx, y)], (1, 1, 1), 9)
    oval(c, 190, 150, 16, 16, (.9, .2, .2) if int(t * 1.5) % 2 == 0 else (.45, .1, .1), 0); text(c, "REC", 270, 152, 40, "FFFFFF", "inter")
    rect(c, 1640, 128, 90, 44, (1, 1, 1), 4); rect(c, 1650, 136, 60, 28, "#9BE08A", 0)
    fx, fy, s = focus or (960, 540, 120)
    col = tuple(a * (1 - gold) + b * gold for a, b in zip((1, 1, 1), GOLD))
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        stroke(c, [(fx + s * dx, fy + s * dy - 40 * dy), (fx + s * dx, fy + s * dy), (fx + s * dx - 40 * dx, fy + s * dy)], col, 8)


@insert("dawn", live=True)
def dawn(c, t, k, name):
    """Qua khung ngắm máy ảnh của anh Dấu: đàn chim bay → máy lia xuống mũi đá → khựng lại ở con thuyền mắc kẹt."""
    p = 1080 * ez(k, .35, .4); sh = 6 * sin(t * 9) * (.35 < k < .75)
    c.save(); c.translate(sh, -p)
    c.save(); c.rectangle(0, 0, W, H); c.clip(); g = ca.LinearGradient(0, 0, 0, H); [g.add_color_stop_rgb(a, *rgb(col)) for a, col in ((0, "#55628F"), (.7, "#C99A8E"), (1, "#EBC9A6"))]; c.set_source(g); c.paint()
    for i in range(9):
        x = (300 + (i % 5) * 230 + (i // 5) * 115 + t * 90) % 2200 - 140; y = 330 + (i // 5) * 120 + 70 * abs((i % 5) - 2); w = 26 * sin(t * 7 + i)
        stroke(c, [(x - 52, y - w), (x - 16, y - 6), (x, y), (x + 16, y - 6), (x + 52, y - w)], rgb("#26313D"), 10)
    c.restore(); c.translate(0, H); c.save(); c.rectangle(0, 0, W, H); c.clip(); sky(c, DAWN, 330); sand(c, 640); scene_wedge(c, 1.0); c.restore(); c.restore()
    g_ = ez(k, .8, .12); s = 120 - 30 * g_; viewfinder(c, t, (960 + (BX - 960) * ez(k, .72, .12), 540 + (BY - 540) * ez(k, .72, .12), s), g_)


BX, BY = 1150, 755                                                # chỗ miếng vá trong scene_wedge (đã lia xong)


def scene_wedge(c, s=1.0):
    """Mũi đá bên trái, mũi thuyền cắm vào khe đá, thân thuyền nghiêng trên cát."""
    c.save(); c.translate(1260, 860); c.scale(-1, 1); hull(c, 0, 0, .95, -.16, False); c.restore()
    fill(c, [(-40, 1100), (-40, 120), (240, 60), (520, 220), (700, 470), (760, 640), (700, 760), (820, 900), (760, 1100)], rgb("#857C77"), 11)
    fill(c, [(-40, 120), (240, 60), (520, 220), (470, 260), (230, 130), (-40, 190)], rgb("#7C9468"), 6)
    [stroke(c, q, rgb("#5F5853"), 7) for q in ([(600, 560), (690, 640), (660, 720)], [(300, 400), (380, 520)], [(140, 700), (260, 820)])]
    fill(c, [(680, 900), (740, 840), (860, 870), (890, 940), (780, 960)], rgb("#6F6863"), 8)
    [stroke(c, [(x, 1010 + 8 * sin(x)), (x + 80, 1004)], rgb("#E9F2EF"), 6) for x in (900, 1200, 1500, 1750)]


@insert("boat_far", live=True)
def boat_far(c, t, k, name):
    """Bản đồ nhìn từ trên: từ bến nhìn ra bị mũi đá che; từ đồi nhìn xuống thì thấy thuyền."""
    c.set_source_rgb(*rgb("#5E93A4")); c.paint(); [stroke(c, [(x, y), (x + 70, y + 4)], rgb("#86B5C2"), 5) for x, y in ((200, 200), (700, 140), (1300, 220), (1650, 120), (500, 420), (1500, 380))]
    fill(c, [(-20, 760), (300, 740), (820, 800), (900, 760), (1000, 820), (1400, 860), (1940, 820), (1940, 1100), (-20, 1100)], rgb("#C4B292"), 9)
    fill(c, [(-20, 860), (600, 880), (1000, 940), (1940, 900), (1940, 1100), (-20, 1100)], rgb("#7C9468"), 8)
    fill(c, [(860, 790), (900, 520), (960, 330), (1040, 300), (1080, 420), (1060, 620), (1090, 830)], rgb("#857C77"), 10)
    fill(c, [(1110, 830), (1180, 700), (1480, 690), (1560, 800), (1420, 850)], rgb("#D8C9A8"), 7)
    c.save(); c.translate(1330, 760); c.rotate(-.12); fill(c, [(-150, 0), (-100, -40), (120, -40), (170, 0), (120, 40), (-100, 40)], rgb("#4A3A2E"), 8); oval(c, 20, 0, 22, 22, rgb("#8A6A4C"), 6); c.restore()
    rect(c, 330, 560, 70, 230, "#8A6A4C", 8); [rect(c, x, 900, 90, 70, "#E6D3B3", 7) for x in (90, 230, 520)]
    fill(c, [(1520, 1100), (1600, 900), (1760, 860), (1940, 900), (1940, 1100)], rgb("#6E8A5C"), 8)
    for s_, x, y in (("BẾN", 365, 520), ("MŨI ĐÁ", 970, 250), ("ĐỒI", 1780, 1010)):
        text(c, s_, x, y, 54, "FFFFFF")
    a = ez(k, .05, .3); x0, y0, x1, y1 = 400, 600, 880, 690
    n = int(14 * a)
    for i in range(n):
        u0, u1 = i / 14, (i + .55) / 14; stroke(c, [(x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0), (x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1)], (1, 1, 1), 9)
    if a >= 1:
        stroke(c, [(855, 650), (905, 720)], rgb("#E0443A"), 16); stroke(c, [(905, 650), (855, 720)], rgb("#E0443A"), 16)
    b = ez(k, .45, .3); xa, ya, xb, yb = 1720, 900, 1400, 770
    for i in range(int(12 * b)):
        u0, u1 = i / 12, (i + .55) / 12; stroke(c, [(xa + (xb - xa) * u0, ya + (yb - ya) * u0), (xa + (xb - xa) * u1, ya + (yb - ya) * u1)], rgb("#FFC400"), 9)
    rect(c, 1700, 870, 70, 48, "#26313D", 5); oval(c, 1735, 894, 14, 14, rgb("#9BD0F0"), 3)
    if b >= 1:
        a_ = ez(k, .8, .1); c.arc(1340, 760, 120, 0, 2 * pi * a_); c.set_source_rgb(*GOLD); c.set_line_width(10); c.stroke()


SPOT["boat_far"] = (1300, 360)


@insert("tide_clock", live=True)
def tide_clock(c, t, k, name):
    """Ba tấm lịch: nước ròng muộn dần mỗi ngày gần một tiếng."""
    board(c)
    for i, (day, h) in enumerate((("HÔM QUA", 1), ("HÔM NAY", 2), ("NGÀY MAI", 3))):
        a = ez(t, .3 + .5 * i, .5); x = 330 + 630 * i; y = 560 + 40 * (1 - a)
        if not a:
            continue
        rect(c, x - 260, y - 330, 520, 640, "#FBF8F0", 9); text(c, day, x, y - 260, 52, "26313D")
        oval(c, x, y - 40, 150, 150, rgb("#FFFFFF"), 9); [oval(c, x + 125 * cos(j * pi / 6), y - 40 + 125 * sin(j * pi / 6), 7, 7, INK) for j in range(12)]
        an = -pi / 2 + h * pi / 6; stroke(c, [(x, y - 40), (x + 85 * cos(an), y - 40 + 85 * sin(an))], INK, 14); stroke(c, [(x, y - 40), (x, y - 160)], INK, 9)
        text(c, f"{12 + h}:00", x, y + 180, 64, "2F5C8A"); fill(c, [(x - 200, y + 280), (x - 120, y + 240), (x + 120, y + 240), (x + 200, y + 280)], rgb("#C4B292"), 6)
        if i == 1:
            u = ez(t, 1.5, .4); c.set_source_rgba(*GOLD, u); c.set_line_width(14); c.rectangle(x - 270, y - 340, 540, 660); c.stroke()
        if i:
            fill(c, [(x - 345, y - 70), (x - 295, y - 40), (x - 345, y - 10)], rgb("#C9553C"), 0); text(c, "+1 tiếng", x - 315, y + 20, 30, "C9553C", "inter")


@insert("tide_in", live=True)
def tide_in(c, t, k, name):
    """Nhìn ngang bãi đá: nước dâng nhanh phủ cát và chân thuyền; cả nhóm men theo lối đá cũ quay về."""
    q = ez(k, .05, .9); sky(c, SKY, 520)
    c.save(); c.rectangle(0, 520, W, 560); c.set_source_rgb(*rgb("#C4B292")); c.fill(); c.restore()
    hull(c, 1420, 860, .62, -.08, False)
    for x in range(120, 1300, 150):
        fill(c, [(x - 60, 870), (x - 40, 820), (x + 40, 815), (x + 70, 870)], rgb("#857C77"), 7)
    lvl = 960 - 230 * q; pts = [(x, lvl + 14 * sin(x * .012 + t * 3)) for x in range(-20, 1960, 40)]
    c.save(); fill(c, [(-20, 1100)] + pts + [(1960, 1100)], (.37, .58, .64), 0); c.restore(); stroke(c, pts, rgb("#E9F2EF"), 9)
    cliff(c, 120, 1020, .9)
    for i, (who, col) in enumerate((("tin", None), ("lam", None), ("dau", None))):
        x = 1100 - 300 * ez(k, .1, .9) - i * 150; person(c, who, "stand", "worry", x, 820, .55, -1)
    actor(c, "cucla", "front", 1100 - 300 * ez(k, .1, .9) + 150, 822, 150, shadow=False)
    a = .6 + .4 * sin(t * 4); stroke(c, [(1750, 900), (1750, 700)], (1, 1, 1), 16); fill(c, [(1715, 710), (1750, 650), (1785, 710)], (1, 1, 1), 0); c.set_source_rgba(1, 1, 1, a)


@insert("fish_drop", live=True)
def fish_drop(c, t, k, name):
    """Cục Lạ chìa tấm ảnh có miếng vá tròn; bà Mầm đang cầm con cá thì buông tay, cá rơi vào rổ."""
    back(c, "#BFB29B", "#A79A83"); rect(c, 820, 700, 900, 360, "#A5804F", 12); [stroke(c, [(840 + i * 70, 720), (870 + i * 70, 1040)], rgb("#86663C"), 7) for i in range(13)]
    for i in range(6):
        x, y = 940 + i * 120, 770 + (i % 2) * 40; fill(c, [(x - 60, y), (x, y - 26), (x + 60, y), (x, y + 26)], rgb("#9FB7C2"), 6)
    def ph():
        c.save(); c.translate(-960, -620); sky(c, SKY, 380); sand(c, 520); hull(c, 980, 760, .78, -.08, False); c.restore()
        c.arc(135, -55, 70, 0, 2 * pi); c.set_source_rgb(*GOLD); c.set_line_width(12); c.stroke()
    hand(c, [(250, 1200), (380, 900), (450, 690)], WHITE, None, .7); photo(c, 450, 430, .62, -.08, ph)
    q = ez(t, .9, .5); fx, fy = 1270, 330 + 470 * q * q
    c.save(); c.translate(fx, fy); c.rotate(.2 + 1.1 * q); fill(c, [(-140, 0), (0, -56), (140, 0), (0, 56)], rgb("#C9D9E0"), 8); fill(c, [(130, 0), (210, -56), (210, 56)], rgb("#C9D9E0"), 8); oval(c, -80, -10, 11, 11, INK); c.restore()
    o = 60 * ez(t, .9, .3); hand(c, [(1960, 120), (1640, 220), (1400 + o, 300 - o * .5)], SKIN2, MAM, 1.2); hand(c, [(1960, 560), (1650, 470), (1420 + o, 400 + o)], SKIN2, MAM, 1.2)
    if q >= 1:
        u = ez(t, 1.4, .4); [stroke(c, [(fx + d * 40, 760), (fx + d * (80 + 60 * u), 700 - 50 * u)], (1, 1, 1), 7) for d in (-1, 1)]


@insert("basket_drop", live=True)
def basket_drop(c, t, k, name):
    """Bến chiều: Cục Lạ ngân bài hát, bà Mầm đứng sững, chiếc rổ tuột khỏi tay rơi xuống ván, cá văng ra."""
    g = ca.LinearGradient(0, 0, 0, 700); g.add_color_stop_rgb(0, .55, .42, .50); g.add_color_stop_rgb(1, .97, .68, .45); c.set_source(g); c.paint()
    fill(c, [(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], rgb("#4F6E86"), 0); fill(c, [(-20, 900), (1940, 880), (1940, 1100), (-20, 1100)], rgb("#8B7361"), 8); [stroke(c, [(-20, y), (1940, y - 18)], rgb("#6F5A4B"), 5) for y in (950, 1010, 1070)]
    q = ez(t, .9, .45); drop = q > 0
    person(c, "mam", "surprise" if drop else "hold", "surprise" if drop else "neutral", 640, 1010, 2.3, 1)
    hx, hy = 640 + 66 * 2.3, 1010 - 164 * 2.3; bx, by = hx + 60 + 80 * q, hy + 110 + (930 - hy - 110) * q * q
    c.save(); c.translate(bx, by); c.rotate(.6 * q); fill(c, [(-130, -40), (130, -40), (100, 80), (-100, 80)], rgb("#B08A5A"), 9); [stroke(c, [(-115 + i * 38, -36), (-90 + i * 30, 76)], rgb("#8A6A4C"), 5) for i in range(7)]; c.restore()
    if not drop:
        stroke(c, [(hx, hy), (bx - 100, by - 40)], INK, 6); stroke(c, [(hx, hy), (bx + 100, by - 40)], INK, 6)
    if q >= 1:
        u = ez(t, 1.35, .5)
        for i, (dx, rr) in enumerate(((-160, .4), (-60, -.3), (90, .6), (200, -.5))):
            c.save(); c.translate(bx + dx * u, 930 + 20 * i % 40 - 60 * sin(pi * u)); c.rotate(rr); fill(c, [(-50, 0), (0, -20), (50, 0), (0, 20)], rgb("#9FB7C2"), 6); c.restore()
    actor(c, "cucla", "front", 1450, 1010, 520, shadow=False)
    for i in range(3):
        u = (t * .5 + i / 3) % 1; x, y = 1500 - 500 * u, 520 - 80 * sin(pi * u); oval(c, x, y, 18, 14, (1, .95, .85)); stroke(c, [(x + 17, y), (x + 17, y - 60)], (1, .95, .85), 5)


@insert("boat_wedge", live=True)
def boat_wedge(c, t, k, name):
    """Cận cảnh: mũi thuyền cắm vào khe mũi đá, thân nghiêng trên cát ướt."""
    sky(c, SKY, 380); sand(c, 640); z = 1 + .05 * k; c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960, -540); scene_wedge(c); c.restore()
    [stroke(c, [(x + 30 * sin(t + x), 1040), (x + 120 + 30 * sin(t + x), 1030)], rgb("#E9F2EF"), 6) for x in (900, 1250, 1600)]


@insert("pano", live=True)
def pano(c, t, k, name):
    """Màn hình máy ảnh của anh Dấu: ảnh toàn cảnh bãi đá vừa chụp (nắp nhựa nhỏ nằm ở chân đá, chưa ai để ý)."""
    back(c, "#C4B292", "#A9987F"); rect(c, 230, 110, 1460, 860, "#2B3036", 16); rect(c, 300, 170, 1150, 740, "#111111", 6)
    c.save(); c.rectangle(310, 180, 1130, 720); c.clip(); c.translate(310, 180); c.scale(1130 / W, 720 / H); sky(c, SKY, 560); sand(c, 700); cliff(c, 380, 1000, 1.2); hull(c, 1320, 870, .78, -.08)
    fill(c, [(680, 1000), (800, 970), (860, 1040), (720, 1070)], rgb("#857C77"), 6); oval(c, 790, 980, 20, 20, rgb("#26313D"), 3); c.restore()
    oval(c, 1570, 420, 60, 60, rgb("#3D4048"), 8); oval(c, 1570, 640, 40, 40, rgb("#3D4048"), 8); text(c, "1/250  F8", 1220, 875, 30, "FFFFFF", "inter")
    hand(c, [(1960, 1200), (1800, 1000), (1650, 900)], "#C98E5E", DAU, 1.1)
    c.set_source_rgba(1, 1, 1, max(0, 1 - t / .35)); c.paint()


@insert("tin_wipe", live=True)
def tin_wipe(c, t, k, name):
    """Bác Tín quay đi lau bàn: mắt đỏ hoe, một giọt nước mắt lăn xuống."""
    room(c, "station", "close", "dusk", 1.1); c.set_source_rgba(.2, .12, .08, .25); c.paint()
    u = 5.0; x, y = 900, 1950; person(c, "tin", "worry", "closed", x, y, u, -1)
    for ex in (x - 11.4 * u, x - 36.4 * u):
        g = ca.RadialGradient(ex, y - 262 * u, 0, ex, y - 262 * u, 70); g.add_color_stop_rgba(0, .95, .25, .2, .55); g.add_color_stop_rgba(1, .95, .25, .2, 0); c.set_source(g); c.arc(ex, y - 262 * u, 70, 0, 2 * pi); c.fill()
    d = (t * .45) % 1; tx, ty = 905, 660 + 90 * d
    c.save(); c.translate(tx, ty); fill(c, [(0, -26), (16, 4), (0, 20), (-16, 4)], (.75, .9, 1), 4); c.restore()
    rect(c, -20, 920, 1960, 200, "#A5804F", 9); w = 110 * sin(t * 3); rect(c, 1150 + w, 900, 260, 90, "#D9D2C0", 7); hand(c, [(1960, 1200), (1600, 1050), (1270 + w, 950)], TIN, ORANGE, 1.1)
