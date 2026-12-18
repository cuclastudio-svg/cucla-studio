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
@insert("dawn", live=True)
def dawn(c, t, k, name):
    """Qua ống ngắm: đàn chim → máy lia xuống mũi đá → khựng lại ở con thuyền."""
    p = ez(k, .35, .4); c.save(); c.translate(0, -900 * p); sky(c, DAWN, 760); r = random.Random(2)
    for i in range(9):
        x = (200 + i * 170 + t * 60) % 2100 - 90; y = 260 + 50 * sin(i * 1.7); w = 18 * sin(t * 8 + i); stroke(c, [(x - 34, y - w), (x, y), (x + 34, y - w)], rgb("#26313D"), 7)
    c.translate(0, 900); sky(c, DAWN, 260); sand(c, 640); cliff(c, 380, 900, 1.25); hull(c, 1260, 820, .95, -.10, False)
    c.restore(); z = 1 + .25 * ez(k, .78, .2); c.set_source_rgba(0, 0, 0, 1); c.set_fill_rule(ca.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); c.arc(960, 540, 470 * z, 0, 2 * pi); c.fill(); c.set_fill_rule(ca.FILL_RULE_WINDING)
    c.arc(960, 540, 470 * z, 0, 2 * pi); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke(); stroke(c, [(900, 540), (1020, 540)], (1, 1, 1), 4); stroke(c, [(960, 480), (960, 600)], (1, 1, 1), 4)
    if k > .8:
        a = ez(k, .82, .1); c.arc(960 + 60, 540 - 40, 120, 0, 2 * pi); c.set_source_rgba(*GOLD, a); c.set_line_width(10); c.stroke()


@insert("boat_far", live=True)
def boat_far(c, t, k, name):
    sky(c, DAWN, 560); sand(c, 700); cliff(c, 260, 1000, 1.15); hull(c, 1180, 900, 1.05, -.10, False); fill(c, [(-20, 1100), (-20, 860), (300, 830), (700, 900), (900, 1100)], rgb("#5E6B4A"), 8); far_light(c, t, .4, pi + .3, 1700)
    c.set_source_rgba(.95, .75, .55, .18); c.paint()


SPOT["boat_far"] = (1300, 360)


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
@insert("fish_drop", live=True)
def fish_drop(c, t, k, name):
    back(c, "#BFB29B", "#A79A83"); rect(c, 420, 640, 1080, 420, "#A5804F", 12); [stroke(c, [(440 + i * 70, 660), (480 + i * 70, 1040)], rgb("#86663C"), 7) for i in range(15)]
    for i in range(7):
        x, y = 560 + i * 130, 720 + (i % 2) * 40; fill(c, [(x - 60, y), (x, y - 26), (x + 60, y), (x, y + 26)], rgb("#9FB7C2"), 6); fill(c, [(x + 56, y), (x + 92, y - 26), (x + 92, y + 26)], rgb("#9FB7C2"), 6)
    q = ez(t, .7, .45); y = 330 + 400 * q * q; x = 980; c.save(); c.translate(x, y); c.rotate(.9 * q); fill(c, [(-90, 0), (0, -36), (90, 0), (0, 36)], rgb("#C9D9E0"), 7); fill(c, [(84, 0), (134, -36), (134, 36)], rgb("#C9D9E0"), 7); oval(c, -50, -6, 7, 7, INK); c.restore()
    s = (1 - q) * 1.0; hand(c, [(160, -100), (500, 120), (x - 130 + 60 * q, 300 + 60 * q)], SKIN2, MAM, 1.2); hand(c, [(1760, -100), (1420, 120), (x + 150 - 40 * q, 300 + 60 * q)], SKIN2, MAM, 1.2)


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


@insert("pano", "pano2", live=True)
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


@insert("tide_in", live=True)
def tide_in(c, t, k, name):
    sky(c, SKY, 520); sand(c, 640); q = ez(k, .1, .8); fill(c, [(-20, 640)] + [(x, 640 + 360 * q + 20 * sin(x * .01 + t * 2)) for x in range(0, 1960, 60)] + [(1940, 640)], rgb("#5E93A4"), 0); stroke(c, [(x, 640 + 360 * q + 20 * sin(x * .01 + t * 2)) for x in range(0, 1960, 60)], rgb("#E9F2EF"), 10)
    [oval(c, x, 960, 26, 12, (.35, .30, .26)) for x in (700, 820, 940)]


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
    stroke(c, [(-300, 80), (-140, 80), (-140, 200)], rgb("#7A5B32"), 6); oval(c, -140, 220, 30, 22, rgb("#7A5B32"), 6); [stroke(c, [(-100 + i * 70, 220 + 30 * sin(i * 1.3)), (-30 + i * 70, 220 + 30 * sin(i * 1.3 + 1.3))], rgb("#7A5B32"), 5) for i in range(5)]
    stroke(c, [(230, 180), (330, 80)], rgb("#7A5B32"), 6); fill(c, [(330, 80), (300, 92), (318, 110)], rgb("#7A5B32"), 0); c.restore()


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
@insert("basket_drop", live=True)
def basket_drop(c, t, k, name):
    back(c, "#C9946A", "#8A6248"); fill(c, [(-20, 800), (1940, 780), (1940, 1100), (-20, 1100)], rgb("#8B7361"), 8); q = ez(t, .5, .35); y = 420 + 460 * q * q; c.save(); c.translate(960, y); c.rotate(.35 * q)
    fill(c, [(-260, -40), (260, -40), (210, 170), (-210, 170)], rgb("#B08A5A"), 11); [stroke(c, [(-240 + i * 60, -36), (-200 + i * 50, 166)], rgb("#8A6A4C"), 6) for i in range(9)]; c.restore()
    if q < 1:
        hand(c, [(160, -100), (500, 160), (720, y - 40)], SKIN2, MAM, 1.2); hand(c, [(1760, -100), (1420, 160), (1200, y - 40)], SKIN2, MAM, 1.2)


@insert("mam_alone", live=True)
def mam_alone(c, t, k, name):
    g = ca.LinearGradient(0, 0, 0, 620); g.add_color_stop_rgb(0, .45, .38, .52); g.add_color_stop_rgb(1, .96, .64, .42); c.set_source(g); c.paint(); glow(c, 1500, 600, 300, (1, .7, .4), .7); fill(c, [(-20, 620), (1940, 620), (1940, 1100), (-20, 1100)], rgb("#4F6E86"), 0)
    lighthouse(c, t, k, "lighthouse_far") if False else None; fill(c, [(1490, 600), (1500, 470), (1520, 470), (1530, 600)], rgb("#2E2830"), 0); far_light(c, t, .5, pi + .2, 1510) if False else None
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
    back(c, "#1B1916", "#12110F"); z = 1.5 + .5 * k; c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-960 + 140 * k, -540 - 200 * k); page5(c, 960, 540, 1.0, -.02, False); c.restore(); torch(c, 120, 900, -.45, .8)
    a = ez(k, .55, .15)
    if a:
        c.arc(1300, 380, 170, 0, 2 * pi * a); c.set_source_rgb(*GOLD); c.set_line_width(13); c.stroke()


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
