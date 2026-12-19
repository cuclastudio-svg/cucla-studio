"""Cận cảnh đạo cụ cho phim dài, cùng nét mực V2.2. Mỗi hàm nhận (c, t giây, k tiến độ 0..1) vẽ khung 1920×1080.
Thêm: viết hàm trang trí @insert("tên"). LIVE = hình có chuyển động, vẽ lại từng khung."""
from math import cos, pi, sin
import random

import cairocffi as ca
from visual_v22 import engine as E, stage as S, world
from visual_v22.engine import fill, oval, rgb, stroke

META = {"no": 1, "name": "Tiếng hát dưới biển", "next": "Sau tiếng gọi"}          # số tập, tên tập, tên tập sau: bộ dựng gán theo phim đang dựng
W, H = 1920, 1080
REG, LIVE = {}, set()
SPOT = {}                                                         # chỗ miệng người nói trong cận cảnh (x, y): ô thoại đặt gần đó, có đuôi
TOP = {"crate", "crate_stuck", "crate_lift", "caps", "caps_fall", "bowl_bip"}          # cận cảnh có việc chính ở đáy khung: phụ đề đưa lên trên


def insert(*names, live=False):
    def add(fn):
        for n in names:
            REG[n] = fn
            if live:
                LIVE.add(n)
        return fn
    return add


def back(c, a, b, table=None):
    g = ca.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb(a)); g.add_color_stop_rgb(1, *rgb(b)); c.set_source(g); c.paint()
    if table:
        fill(c, [(-20, table), (W + 20, table), (W + 20, H + 20), (-20, H + 20)], rgb("#A5804F"), 9)
        for i in range(5):
            y = table + 40 + i * i * 22; stroke(c, [(0, y), (W, y + 6)], rgb("#86663C"), 4)


def rect(c, x, y, w, h, col, lw=7, rot=0):
    c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(rot * pi / 180); fill(c, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], rgb(col) if isinstance(col, str) else col, lw); c.restore()


def text(c, t, x, y, size, col="0B0E16", font="black", an="m"):
    import ink
    ink.label(c, t, x, y, size, col, font, 1800, an)


def actor(c, who, pose, x, y, h, flip=False, shadow=True):
    E.actor(c, dict(id=who, pose=pose, x=x, y=y, h=h, flip=flip, shadow=shadow), 9, 9)


def person(c, who, pose, face, x, y, u, f=1):
    S.draw_person(c, who, dict(x=x, y=y, ppu=u), pose, face, f)


def glow(c, x, y, r, col=(1, .84, .42), a=.8):
    g = ca.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.arc(x, y, r, 0, 2 * pi); c.fill()


# ---------- bàn tay và đồ dùng dùng chung
def hand(c, path, skin, sleeve=None, size=1.0, cuff=None, up=False):
    """Cánh tay từ ngoài khung tới điểm chạm (điểm cuối path), có tay áo và bàn tay nắm."""
    w = 78 * size; stroke(c, path, world.INK, w + 20); stroke(c, path, rgb(skin), w)
    if sleeve:
        stroke(c, path[:-1], world.INK, w * 1.75 + 20); stroke(c, path[:-1], rgb(sleeve), w * 1.75)
    x, y = path[-1]; px, py = path[-2]; d = max(1, ((x - px) ** 2 + (y - py) ** 2) ** .5); ux, uy = (x - px) / d, (y - py) / d; oval(c, x, y, 56 * size, 50 * size, rgb(skin), 9)
    for i in range(3):
        q = (i - 1) * 24 * size; a, b = x + ux * 22 * size - uy * q, y + uy * 22 * size + ux * q; stroke(c, [(a, b), (a + ux * 24 * size, b + uy * 24 * size)], world.INK, 7)


ORANGE, TIN, WHITE = "#F5751F", "#FDB26C", "#EEF0F6"


def steam(c, x, y, t, n=3, a=.75):
    """Hơi nóng: sợi cong mềm bốc lên rồi tan."""
    for i in range(n):
        for j in range(2):
            u = (t * .42 + i * .31 + j * .5) % 1; X = x + (i - (n - 1) / 2) * 62; c.new_path()
            for m in range(13):
                v = m / 12; c.line_to(X + 13 * sin(v * 6 + t * 2.2 + i * 2), y - u * 150 - v * 74)
            c.set_source_rgba(1, 1, 1, a * sin(pi * u)); c.set_line_width(11); c.stroke()


def bowl(c, x, y, w, col="#4F7F95", food=True, spoon=1):
    """Bát cháo sâu lòng: thành cong, miệng elip, cháo trắng ngà có hành lá và lát cá."""
    h = w * .52; c.new_path(); c.move_to(x - w, y); c.curve_to(x - w * .92, y + h * 1.05, x - w * .5, y + h * 1.25, x - w * .36, y + h * 1.28); c.line_to(x + w * .36, y + h * 1.28); c.curve_to(x + w * .5, y + h * 1.25, x + w * .92, y + h * 1.05, x + w, y); c.close_path(); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgb(*world.INK); c.set_line_width(11); c.stroke()
    c.new_path(); c.move_to(x - w * .88, y + h * .48); c.curve_to(x - w * .4, y + h * .72, x + w * .4, y + h * .72, x + w * .88, y + h * .48); c.set_source_rgb(*rgb("#FFF4E2")); c.set_line_width(13); c.stroke(); oval(c, x, y, w, w * .27, rgb("#FFF4E2"), 11)
    if food:
        oval(c, x, y + 4, w * .86, w * .205, rgb("#F2E7CB"), 6); r = random.Random(int(x))
        for i in range(34):
            a, d = r.random() * 2 * pi, r.random() ** .5; stroke(c, [(x + cos(a) * d * w * .76, y + 4 + sin(a) * d * w * .17), (x + cos(a) * d * w * .76 + 9, y + 2 + sin(a) * d * w * .17)], rgb("#FFFDF4"), 6)
        for a, b in ((-.34, -.04), (-.1, .07), (.2, -.06), (.36, .05), (.02, -.1)):
            oval(c, x + a * w, y + b * w, w * .05, w * .022, rgb("#6E9A4E"), 3)
        for a, b in ((-.22, .05), (.14, .06)):
            fill(c, [(x + a * w - 34, y + b * w), (x + a * w + 4, y + b * w - 15), (x + a * w + 38, y + b * w + 3), (x + a * w, y + b * w + 15)], rgb("#E7B79A"), 5)
    if spoon:
        s_ = spoon; stroke(c, [(x + s_ * w * .42, y - 4), (x + s_ * w * 1.06, y - w * .52)], world.INK, 30); stroke(c, [(x + s_ * w * .42, y - 4), (x + s_ * w * 1.06, y - w * .52)], rgb("#D5DAE1"), 16)


@insert("towel")
def towel(c, t, k, name):
    back(c, "#93A4AB", "#7F929B", 700); fill(c, [(420, 930), (520, 700), (760, 640), (1180, 630), (1440, 710), (1530, 930), (1200, 990), (700, 990)], rgb("#FFF4E2"), 10); actor(c, "bip", "bip_alert", 960, 900, 640, shadow=False); fill(c, [(400, 950), (560, 800), (820, 830), (1010, 790), (1260, 840), (1420, 790), (1550, 950), (1220, 1010), (680, 1010)], rgb("#F3E3C4"), 10)
    for q in ([(640, 860), (600, 960)], [(930, 850), (960, 980)], [(1290, 860), (1330, 970)]):
        stroke(c, q, rgb("#C9B08A"), 6)


@insert("radio_on", "radio_knob", "radio_dead", "radio_voice", "radio_off", live=True)
def radio(c, t, k, name):
    night = name in ("radio_voice",) or name == "radio_dead"; back(c, "#8FA1A9" if not night else "#5A6C7C", "#73868F" if not night else "#3A4A5C", 800)
    rect(c, 420, 270, 1080, 560, "#5B4A3E", 11); rect(c, 462, 312, 500, 220, "#E8C979" if name in ("radio_on", "radio_knob") else "#6B665C", 8)
    for i in range(11):
        x = 492 + i * 44; stroke(c, [(x, 500), (x, 470 if i % 5 else 448)], world.INK, 4)
    a = .12 if name == "radio_off" else .5 + (.05 * sin(t * 2) if name != "radio_voice" else .28 * sin(t * 17) * sin(t * 5)); stroke(c, [(712, 520), (712 + 180 * (a - .5) * 2, 340)], rgb("#C9553C"), 8)
    for i in range(9):
        for j in range(5):
            c.arc(500 + i * 52, 590 + j * 46, 10, 0, 2 * pi); c.set_source_rgb(*world.INK); c.fill()
    for i, x in enumerate((1110, 1340)):
        oval(c, x, 430, 88, 88, rgb("#C9CED6"), 9); an = -.8 + i * 1.4 + (.9 * min(1, t / 1.2) if name == "radio_on" and i == 1 else 0); stroke(c, [(x, 430), (x + 66 * cos(an), 430 + 66 * sin(an))], world.INK, 11)
    text(c, "KÊNH", 1110, 556, 34, "FFE7B0"); text(c, "TO NHỎ", 1340, 556, 34, "FFE7B0")
    if name == "radio_knob":
        for i, (x, col) in enumerate(((1110, "#C9553C"), (1340, "#FFC400"))):
            if t > i * 4.6:
                c.arc(x, 430, 118 + 6 * sin(t * 4), 0, 2 * pi); c.set_source_rgb(*rgb(col)); c.set_line_width(12); c.stroke()
    stroke(c, [(1430, 270), (1600, -20)], world.INK, 12)
    if name in ("radio_dead", "radio_voice"):
        for i in range(3):
            q = (t * .8 + i / 3) % 1; c.arc(720, 690, 120 + q * 620, -1.0, 1.0 - .2); c.set_source_rgba(.95, .85, .45, .6 * (1 - q)); c.set_line_width(9); c.stroke(); c.arc(720, 690, 120 + q * 620, pi - .8, pi + 1.0); c.stroke()
        if name == "radio_voice":
            glow(c, 720, 690, 420, (1, .72, .30), .22 + .16 * abs(sin(t * 9)))


@insert("frame")
def frame(c, t, k, name):
    back(c, "#93A4AB", "#84959D"); rect(c, -20, 760, 1960, 70, "#7A5C3E", 10); fill(c, [(560, 762), (1030, 762), (1090, 706), (640, 700)], rgb("#8A6A4C"), 10); fill(c, [(560, 762), (1030, 762), (1030, 742), (566, 740)], rgb("#5B4A3E"), 7); stroke(c, [(800, 702), (880, 640), (930, 704)], rgb("#5B4A3E"), 12)
    oval(c, 1340, 600, 150, 150, rgb("#6BA0AE"), 12); oval(c, 1340, 600, 112, 112, rgb("#F6F3EE"), 7); stroke(c, [(1340, 600), (1340, 520)], world.INK, 9); stroke(c, [(1340, 600), (1396, 626)], world.INK, 9); rect(c, 1240, 738, 200, 26, "#5B4A3E", 6)
    for x, h, col in ((200, 300, "#B5674E"), (262, 340, "#5F8063"), (330, 280, "#C9B48D")):
        rect(c, x, 760 - h, 60, h, col, 7)


def paper(c, w, h, rot):
    c.translate(960, 540); c.rotate(rot * pi / 180); fill(c, [(-w / 2 + 14, -h / 2 + 18), (w / 2 + 14, -h / 2 + 18), (w / 2 + 14, h / 2 + 18), (-w / 2 + 14, h / 2 + 18)], (.15, .17, .2)); fill(c, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], rgb("#FBF6EA"), 9)


@insert("photo1", "photo2", live=True)
def photo(c, t, k, name):
    back(c, "#A5804F", "#8A6A45"); c.save(); paper(c, 1180, 900, -2.5 if name == "photo1" else 2); c.rectangle(-540, -400, 1080, 660); c.save(); c.clip(); c.translate(-960, -540)
    back(c, "#A9C2C8", "#8FA9B0"); rect(c, 400, 640, 1120, 300, "#8B7361", 6)
    if name == "photo1":
        actor(c, "cucla", "front", 880, 760, 560); actor(c, "bip", "bip_happy", 1230, 770, 300)
    else:
        for w_, pose, x, u, f in (("lam", "listen", 560, 1.28, 1), ("tin", "front_listen", 770, 1.28, 1), ("dau", "talk", 1330, 1.24, -1), ("nhip", "listen", 1150, 1.24, -1)):
            person(c, w_, pose, ("front_smile" if pose.startswith("front") else "smile"), x, 790, u, f)
        actor(c, "cucla", "front", 950, 800, 300); actor(c, "bip", "bip_happy", 1060, 820, 135)
    c.restore(); c.rectangle(-540, -400, 1080, 660); c.set_source_rgb(*world.INK); c.set_line_width(7); c.stroke(); text(c, "Hai vị khách mới ở Cửa Vọng" if name == "photo1" else "Cửa Vọng, buổi sáng đầu tiên", 0, 352, 52, "26313D", "inter"); c.restore()
    if t < .28:
        c.set_source_rgba(1, 1, 1, 1 - t / .28); c.paint()


@insert("meter", live=True)
def meter(c, t, k, name):
    back(c, "#93A4AB", "#73868F"); rect(c, 300, 130, 1320, 820, "#3D4048", 12); rect(c, 360, 190, 1200, 600, "#14212B", 8)
    for j in range(3):
        y = 300 + j * 190; stroke(c, [(380, y), (1540, y)], rgb("#2C4250"), 3); text(c, f"TRẠM {j + 1}", 450, y - 62, 28, "9FC4D0"); P = []
        for i in range(0, 1140, 8):
            e = 1 + 6.5 * max(0, 1 - abs((i - 640) / 170)) if t > .6 else 1; P.append((390 + i, y + 8 * e * sin(i * .13 + t * 9 + j) * (.6 + .4 * sin(i * .031 + j))))
        stroke(c, P, rgb(("#FFC400", "#4CC9FF", "#F5751F")[j]), 6)
    for i in range(4):
        oval(c, 1180 + i * 110, 870, 34, 34, rgb("#C9CED6"), 7)


@insert("float", live=True)
def float_(c, t, k, name):
    back(c, "#BFB29B", "#A79A83"); [stroke(c, [(x, 0), (x - 120, H)], rgb("#95896F"), 6) for x in range(120, 2200, 260)]
    q = E.ease(min(1, t / 1.1)); x = 1500 - 620 * q; oval(c, x, 800, 120, 24, (.2, .2, .2), a=.3); c.save(); c.translate(x, 680); c.rotate(-q * 5); oval(c, 0, 0, 118, 118, rgb("#E3702F"), 11); c.rectangle(-30, -116, 60, 232); c.set_source_rgb(*rgb("#FFF4E2")); c.fill(); stroke(c, [(-30, -112), (-30, 112)], world.INK, 6); stroke(c, [(30, -112), (30, 112)], world.INK, 6); oval(c, 0, 0, 20, 20, rgb("#3D4048"), 6); c.restore(); actor(c, "bip", "bip_sniff", 560, 830, 470, flip=True)


@insert("crab", live=True)
def crab(c, t, k, name):
    back(c, "#BFB29B", "#A79A83"); [stroke(c, [(x, 0), (x - 120, H)], rgb("#95896F"), 6) for x in range(120, 2200, 260)]
    x = 820 + 420 * t; y = 780 - abs(sin(t * 12)) * 12; s = 1 if int(t * 10) % 2 else -1
    for d in (-1, 1):
        for i in range(3):
            stroke(c, [(x + d * 60, y + 10 + i * 14), (x + d * (118 + i * 10), y + 12 + i * 26 + s * d * 8), (x + d * (128 + i * 8), y + 56 + i * 16)], world.INK, 10)
        stroke(c, [(x + d * 70, y - 16), (x + d * 124, y - 66)], rgb("#C9553C"), 20); oval(c, x + d * 136, y - 88, 34, 28, rgb("#E0664A"), 8); stroke(c, [(x + d * 20, y - 44), (x + d * 26, y - 84)], world.INK, 8); oval(c, x + d * 27, y - 92, 13, 14, (1, 1, 1), 5); oval(c, x + d * 30, y - 91, 5, 7, world.INK)
    oval(c, x, y, 92, 58, rgb("#E0664A"), 10); fill(c, [(1560, 560), (1960, 560), (1960, 900), (1600, 900)], rgb("#B98B4E"), 11); stroke(c, [(1570, 660), (1960, 660)], rgb("#94692F"), 14); stroke(c, [(1584, 770), (1960, 770)], rgb("#94692F"), 14); actor(c, "bip", "bip_run", min(x - 330, 1120), 860, 440, flip=True)


@insert("lighthouse_far", "window_night", live=True)
def lighthouse(c, t, k, name):
    night = name == "window_night"; back(c, "#0E1A34" if night else "#6F9CC4", "#2B3E62" if night else "#EBDCC3"); r = random.Random(6)
    if night:
        for i in range(70):
            c.arc(r.random() * W, r.random() * 560, 1.5 + r.random() * 2.4, 0, 2 * pi); c.set_source_rgba(1, 1, .9, .5 + .4 * sin(t * 2 + i)); c.fill()
    c.rectangle(0, 700, W, 400); c.set_source_rgb(*rgb("#17304C" if night else "#5E93A4")); c.fill()
    for i in range(40):
        x, y, w = r.random() * W, 720 + r.random() * 340, 40 + r.random() * 110; stroke(c, [(x + 8 * sin(t + i), y), (x + w / 2, y - 6), (x + w, y)], rgb("#33577A" if night else "#E9F2EF"), 4)
    fill(c, [(1090, 742), (1120, 690), (1200, 640), (1290, 650), (1330, 596), (1480, 590), (1520, 634), (1620, 644), (1700, 700), (1724, 742)], rgb("#26313D" if night else "#857C77"), 9); fill(c, [(1120, 690), (1200, 640), (1290, 650), (1330, 596), (1480, 590), (1520, 634), (1440, 640), (1300, 680)], rgb("#33404E" if night else "#A39A93"), 5)
    stroke(c, [(1060, 748), (1300, 756), (1500, 750), (1752, 748)], rgb("#5F86A6" if night else "#EAF3EF"), 10)
    for x, w, h in ((980, 46, 34), (1830, 56, 44)):
        fill(c, [(x - w, 750), (x - w * .6, 750 - h * .8), (x, 750 - h), (x + w * .6, 750 - h * .7), (x + w, 750)], rgb("#26313D" if night else "#857C77"), 8)
    for i, col in enumerate(("#F0EADF", "#C9553C", "#F0EADF", "#C9553C")):
        y0, y1 = 576 - i * 90 + 30 * (i == 0), 576 - (i + 1) * 90; a, b = 52 - i * 4, 52 - (i + 1) * 4; fill(c, [(1400 - a, y0), (1400 - b, y1), (1400 + b, y1), (1400 + a, y0)], tuple(v * (.55 if night else 1) for v in rgb(col)), 8)
    rect(c, 1372, 164, 56, 52, "#FFE27A", 7); fill(c, [(1358, 164), (1400, 118), (1442, 164)], rgb("#C9553C"), 8)
    if night:
        an = sin(t * .8) * .5 + pi; c.save(); c.translate(1400, 190); c.rotate(an); g = ca.LinearGradient(0, 0, 1500, 0); g.add_color_stop_rgba(0, 1, .9, .55, .55); g.add_color_stop_rgba(1, 1, .9, .55, 0); c.set_source(g); c.move_to(0, 0); c.line_to(1500, -170); c.line_to(1500, 170); c.close_path(); c.fill(); c.restore(); glow(c, 1400, 190, 240)
        for x in (-10, 930, 1890):
            rect(c, x, -20, 44, 1120, "#4A382B", 9)
        rect(c, -20, -20, 1960, 44, "#4A382B", 9); rect(c, -20, 520, 1960, 34, "#4A382B", 8); rect(c, -20, 1030, 1960, 80, "#5B4A3E", 9)


@insert("notebook", "notebook2", live=True)
def notebook(c, t, k, name):
    back(c, "#B9AD98", "#9C907C"); c.save(); paper(c, 1240, 860, -2)
    for i in range(11):
        stroke(c, [(-580, -330 + i * 68), (580, -330 + i * 68)], rgb("#C7D5DA"), 3)
    stroke(c, [(-450, -430), (-450, 430)], rgb("#D98560"), 4); text(c, "TIẾNG Ù", -60, -350, 60, "7B4FA6")
    for i, h in enumerate(("09 : 12", "09 : 59", "10 : 46")):
        text(c, h, -190, -190 + i * 204, 96, "26313D"); oval(c, -380, -190 + i * 204, 17, 17, rgb("#C9553C"), 5)
    if name == "notebook2":
        for i in range(2):
            d = min(1, max(0, (t - .3 - i * .5) / .4)); y = -160 + i * 204; stroke(c, [(60, y), (60 + 70 * d, y + 20), (60 + 70 * d, y + 124), (60, y + 146)], rgb("#FFC400"), 12)
        if t > 1.3:
            text(c, "gần bằng nhau", 350, 14, 52, "C9553C", "inter")
    c.restore()


@insert("stone", live=True)
def stone(c, t, k, name):
    back(c, "#8FA9B0", "#73868F"); fill(c, [(-20, 250), (1180, 60), (1230, 330), (-20, 560)], rgb("#4F7F95"), 12); a = max(0, min(1, (t - .4) / .4)) * max(0, min(1, (2.0 - t) / .3)); rect(c, 1000, 380, 440, 360, "#6F7C86", 12); rect(c, 1050, 430, 340, 220, "#26313D", 9); fill(c, [(1130, 620), (1110, 540), (1180, 478), (1270, 490), (1320, 560), (1296, 620)], rgb("#7FC4C9" if a > .4 else "#857C77"), 9); fill(c, [(1110, 540), (1180, 478), (1200, 548), (1150, 600)], rgb("#BFEFF0" if a > .4 else "#A39A93"), 5); text(c, "BỘ ĐO NHIỄU", 1220, 698, 36, "FFE7B0"); actor(c, "bip", "bip_sniff", 610, 1010, 760, flip=True)
    if a:
        glow(c, 1215, 550, 360, (.55, .95, 1), .6 * a); glow(c, 300, 720, 360, (1, .95, .55), .75 * a)


@insert("chairs", "chairs2")
def chairs(c, t, k, name):
    back(c, "#A9C2D2", "#EBDCC3"); fill(c, [(-20, 720), (1940, 720), (1940, 1100), (-20, 1100)], rgb("#B9AD98"), 9); stroke(c, [(-20, 470), (1940, 470)], rgb("#7A5C3E"), 30); stroke(c, [(-20, 600), (1940, 600)], rgb("#7A5C3E"), 24)
    for x, col in ((640, "#C2694B"), (1250, "#4F7F95")):
        for a, b in ((-150, 130), (150, -130)):
            stroke(c, [(x + a, 960), (x + b, 640)], world.INK, 20)
        fill(c, [(x - 160, 700), (x + 160, 700), (x + 180, 770), (x - 180, 770)], rgb(col), 11); fill(c, [(x - 150, 420), (x + 150, 420), (x + 158, 600), (x - 158, 600)], rgb(col), 11)
        for s in (-1, 1):
            stroke(c, [(x + s * 158, 400), (x + s * 158, 760)], world.INK, 16)
    if name == "chairs2":                                       # tay Viễn giữ trên lưng ghế trống
        fill(c, [(1250, -20), (1430, -20), (1380, 300), (1270, 300)], rgb("#2740A6"), 12); fill(c, [(1262, 270), (1392, 270), (1384, 350), (1268, 350)], rgb("#62B4E4"), 10); fill(c, [(1264, 345), (1384, 345), (1400, 440), (1330, 478), (1256, 440)], rgb("#FDB26C"), 10); [stroke(c, [(x, 420), (x + 2, 466)], world.INK, 6) for x in (1290, 1324, 1358)]


@insert("map", live=True)
def map_(c, t, k, name):
    from visual_v22 import place
    back(c, "#A5804F", "#86663C"); c.save(); c.translate(960, 540); c.rotate(-.03); c.translate(-960, -540); fill(c, [(190, 90), (1730, 90), (1730, 990), (190, 990)], rgb("#F0E4C6"), 10); c.rectangle(230, 130, 1460, 820); c.save(); c.clip(); c.set_source_rgb(*rgb("#BFD9DC")); c.paint(); sx = lambda x: 640 + x * .30; sy = lambda z: 560 - z * .24
    fill(c, [(sx(x), sy(z)) for x, z in place.LAND] + [(2600, 1100), (-600, 1100)], rgb("#E6D8AE"), 8); q = {"station": (1620, -170), "lighthouse": (2560, 1420), "pier": (230, 0), "observatory": (-760, -1000)}; r = [(1620, -170), (2100, 160), (2330, 620), (2560, 1420)]; n = min(1, t / 1.6); P = [(sx(x), sy(z)) for x, z in r]; stroke(c, P[:1 + max(1, round(n * 3))], rgb("#C9553C"), 12)
    fill(c, [(sx(x), sy(z)) for x, z in place.ISLET], rgb("#A39A93"), 8)
    if t > 1.7:
        stroke(c, [P[3], (P[3][0] - 10, P[3][1] + 120)], rgb("#7B4FA6"), 12); rect(c, P[3][0] - 62, P[3][1] + 120, 104, 74, "#B592DC", 7); text(c, "ĐÃ NIÊM PHONG", P[3][0] - 10, P[3][1] + 222, 34, "5F3A86")
    for a, (x, z) in q.items():
        oval(c, sx(x), sy(z), 17, 17, rgb("#FFC400"), 6); text(c, {"station": "Trạm", "lighthouse": "Hải đăng", "pier": "Bến cá", "observatory": "Đài quan sát"}[a], sx(x) - (190 if a == "lighthouse" else 0), sy(z) + (50 if a not in ("lighthouse", "observatory") else 0 if a == "lighthouse" else -46), 40)
    c.restore(); c.rectangle(230, 130, 1460, 820); c.set_source_rgb(*world.INK); c.set_line_width(5); c.stroke(); c.restore()


def keyshape(c, x, y, s, rot, col="#E3B04B"):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); stroke(c, [(30, 0), (250, 0)], world.INK, 40); stroke(c, [(30, 0), (250, 0)], rgb(col), 24)
    for a, h in ((190, 54), (236, 66)):
        stroke(c, [(a, 0), (a, h)], world.INK, 34); stroke(c, [(a, 0), (a, h - 4)], rgb(col), 20)
    c.arc(-30, 0, 66, 0, 2 * pi); c.set_source_rgb(*world.INK); c.set_line_width(44); c.stroke(); c.arc(-30, 0, 66, 0, 2 * pi); c.set_source_rgb(*rgb(col)); c.set_line_width(28); c.stroke(); c.restore()


@insert("key")
def key(c, t, k, name):
    back(c, "#93A4AB", "#84959D"); rect(c, 1020, 120, 700, 840, "#F6F3EE", 10); text(c, "THỦY TRIỀU", 1370, 200, 62, "26313D")
    P = [(1080 + i * 5.8, 560 + 170 * cos(i * .063)) for i in range(100)]; stroke(c, P, rgb("#4F7F95"), 12); oval(c, 1370, 728, 24, 24, rgb("#C9553C"), 7); text(c, "cạn nhất", 1370, 800, 44, "C9553C", "inter"); stroke(c, [(430, 230), (430, 330)], world.INK, 14); keyshape(c, 430, 420, 1.5, pi / 2)


@insert("keydrop", live=True)
def keydrop(c, t, k, name):
    back(c, "#8B7361", "#6B5646"); [stroke(c, [(x, 0), (x, H)], rgb("#5C4A3E"), 6) for x in range(160, 1920, 240)]
    q = max(.02, min(1, t / .42)); b = abs(sin(min(1, max(0, (t - .42) / .4)) * pi)) * 70 * (t < .82); y = -200 + 900 * q * q - b; oval(c, 960, 800, 260 * q, 30 * q, (.1, .1, .12), a=.3); keyshape(c, 890, y, 1.4, .3 + 2.6 * q + (.2 * (t > .5)))


@insert("step12")
def step12(c, t, k, name):
    back(c, "#6A6C6E", "#4E5052")
    for i in range(5):
        y = 180 + i * 190; x = 260 - i * 60; fill(c, [(x, y), (W - x, y), (W - x + 30, y + 70), (x - 30, y + 70)], rgb("#B3AEA6"), 9); fill(c, [(x - 30, y + 70), (W - x + 30, y + 70), (W - x + 30, y + 190), (x - 30, y + 190)], rgb("#8A857E"), 9)
        text(c, str(13 - i), x + 90, y + 130, 60, "3D4048")
    fill(c, [(900, 368), (1010, 372), (1060, 420), (1180, 400), (1250, 444), (1230, 520), (1120, 562), (990, 530), (930, 470)], rgb("#26282B"), 10); fill(c, [(1010, 640), (1090, 620), (1130, 680), (1040, 700)], rgb("#B3AEA6"), 8); fill(c, [(1230, 650), (1290, 640), (1300, 690)], rgb("#B3AEA6"), 8)


def wall(c):
    back(c, "#A9ADA8", "#8F9591")
    for j in range(8):
        stroke(c, [(0, j * 150), (W, j * 150)], rgb("#80867F"), 6); [stroke(c, [(i * 300 + (j % 2) * 150, j * 150), (i * 300 + (j % 2) * 150, j * 150 + 150)], rgb("#80867F"), 6) for i in range(8)]


def salt(c, x0, x1, y0, y1, seed):
    r = random.Random(seed); n = 22; P = [(x0 + (x1 - x0) * i / n, y0 + r.random() * 60) for i in range(n + 1)] + [(x1 - (x1 - x0) * i / n, y1 - r.random() * 60) for i in range(n + 1)]; fill(c, P, rgb("#EDEDE6"), 6); [oval(c, x0 + r.random() * (x1 - x0), y0 + 60 + r.random() * (y1 - y0 - 120), 8 + r.random() * 18, 5 + r.random() * 9, (1, 1, 1)) for _ in range(40)]


def carve(c, t, x, y, size):
    text(c, t, x + 5, y + 6, size, "DDE0DA"); text(c, t, x, y, size, "3D4340")


def notes(c, x, y):
    for j in range(5):
        stroke(c, [(x - 330, y + j * 30), (x + 330, y + j * 30)], rgb("#4A514D"), 5)
    for a, b in ((-210, 75), (0, 45), (200, 105)):
        oval(c, x + a, y + b, 24, 18, rgb("#3D4340")); stroke(c, [(x + a + 21, y + b), (x + a + 21, y + b - 100)], rgb("#3D4340"), 8)


@insert("wall0", "wall1", "wall2", live=True)
def wall_text(c, t, k, name):
    wall(c); q = E.ease(min(1, t / 1.5))
    if name in ("wall0", "wall1"):
        carve(c, "HẠNH — 10/1994", 960, 400, 150); notes(c, 960, 590); w = q * (.45 if name == "wall0" else .55) + (.45 if name == "wall1" else 0); x = 230 + 1480 * w
        if x < 1690:
            salt(c, x, 1720, 230, 820, 4)
    else:
        carve(c, "HẠNH — 10/1994", 560, 190, 84); x = 330 + 1300 * q; carve(c, "CỤC LẠ", 960, 590, 290)
        if x < 1600:
            salt(c, x, 1640, 380, 800, 7)
    if t < 1.6:                                                # tay cầm khăn lau
        x -= 40; y = 560 + 90 * sin(t * 11); fill(c, [(x - 130, y - 70), (x + 110, y - 90), (x + 140, y + 70), (x - 90, y + 110)], rgb("#FFF4E2"), 10); stroke(c, [(x, y + 20), (x - 160, H + 60)], world.INK, 66); stroke(c, [(x, y + 20), (x - 160, H + 60)], (.93, .94, .98), 46); oval(c, x, y + 8, 58, 48, (.95, .96, .99), 9)


@insert("arrow", live=True)
def arrow(c, t, k, name):
    wall(c); carve(c, "CỤC LẠ", 1300, 400, 170); g = [(1060, 700), (560, 700)]; stroke(c, g, rgb("#4A514D"), 22); stroke(c, [(690, 600), (550, 700), (690, 800)], rgb("#4A514D"), 22); fill(c, [(280, 560), (330, 520), (350, 820), (300, 900), (262, 760)], rgb("#26282B"), 9)
    a = .5 + .5 * sin(t * 14); glow(c, 1920, 0, 900, (1, .35, .22), .34 * a)


def crate_box(c, rot, dy=0, hands=False, u=0):
    """Thùng gỗ tựa góc phải dưới, góc trái vểnh lên; tay ai chạm vào đâu thì xoay theo thùng."""
    def arm(q, skin, cuff=None):                                  # tay đi từ ngoài khung tới điểm chạm
        stroke(c, q, world.INK, 118); stroke(c, q, rgb(skin), 96)
        if cuff:
            stroke(c, q[:2], world.INK, 168); stroke(c, q[:2], rgb(cuff), 144)
    c.save(); c.translate(1560, 900 + dy); c.rotate(rot)
    if hands:
        arm([(-1500, 330), (-1120, 120), (-960, 10)], "#E9ECF4")
    rect(c, -980, -560, 980, 560, "#A9824F", 13); rect(c, -930, -510, 880, 460, "#BF9660", 8); [stroke(c, [(-930, y), (-50, y)], rgb("#A17A47"), 8) for y in (-400, -290, -170)]; stroke(c, [(-915, -70), (-65, -490)], world.INK, 62); stroke(c, [(-915, -70), (-65, -490)], rgb("#8A6738"), 44)
    if hands:
        for i in range(4):                                        # ngón tay Cục Lạ móc lên mép dưới thùng
            x = -950 + i * 62; stroke(c, [(x, 14), (x + 6, -58)], world.INK, 70); stroke(c, [(x, 14), (x + 6, -58)], rgb("#F4F6FB"), 50)
        arm([(330, -1010), (130, -860), (-150, -610)], "#FFB56B")
        for i in range(4):                                        # bàn tay Dấu đè lên mép trên
            x = -270 + i * 62; stroke(c, [(x, -600), (x - 6, -520)], world.INK, 70); stroke(c, [(x, -600), (x - 6, -520)], rgb("#FFB56B"), 50)
    c.restore()


def crate_room(c):
    back(c, "#8E8F90", "#6F7173"); [stroke(c, [(0, y), (W, y)], rgb("#7C7E80"), 7) for y in (160, 350, 540)]; fill(c, [(-20, 740), (1940, 740), (1940, 1100), (-20, 1100)], rgb("#7D7A78"), 10)


@insert("crate_lift", live=True)
def crate_lift(c, t, k, name):
    """Tay Dấu giữ đầu thùng, tay Cục Lạ nâng mép kia, Bíp lách ra phía trước."""
    ez = lambda v: (lambda v: v * v * (3 - 2 * v))(max(0, min(1, v))); u, v = ez((t - 1.0) / .7), ez((t - 2.2) / 1.1); crate_room(c); rect(c, 450, 712, 170, 198, "#6E747A", 11)
    draw = lambda: crate_box(c, .21 + .13 * u, 0, True, u)
    if v < .5:
        actor(c, "bip", "bip_alert", 790 - 90 * v, 925 + 60 * v, 225 + 45 * v); draw()
    else:
        draw(); actor(c, "bip", "bip_happy" if v > .95 else "bip_alert", 790 - 90 * v, 925 + 60 * v, 225 + 45 * v)


@insert("unplug", live=True)
def unplug(c, t, k, name):
    back(c, "#54667A", "#3A4A5C"); rect(c, 1190, 350, 330, 380, "#E9E2D2", 11); [oval(c, 1300 + i * 110, 540, 22, 22, world.INK) for i in range(2)]; q = E.ease(min(1, max(0, (t - .5) / .4))); x = 1170 - 430 * q; y = 540 + 40 * q; [stroke(c, [(x + 40, y + d), (x + 130, y + d)], rgb("#C9CED6"), 18) for d in (-36, 36)] if q > .05 else None; rect(c, x - 130, y - 78, 180, 156, "#3D4048", 11); stroke(c, [(x - 130, y), (x - 330, y + 120), (x - 480, 1120)], world.INK, 34); stroke(c, [(x - 130, y), (x - 330, y + 120), (x - 480, 1120)], rgb("#3D4048"), 20); fill(c, [(x - 250, 1100), (x - 180, y + 70), (x - 110, y + 10), (x + 10, y + 10), (x + 10, y + 96), (x - 50, y + 130), (x - 70, 1100)], rgb("#FDB26C"), 11)


# ---------- mở đầu và kết thúc
GOLD = (1, .77, 0)


def night_sea(c, t, amp, glow_=1.0):
    """Biển đêm: trời gần đen, một đường chân trời vàng rung thành sóng âm. amp = biên độ rung 0..1."""
    g = ca.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .020, .035, .075); g.add_color_stop_rgb(.56, .045, .095, .16); g.add_color_stop_rgb(.561, .025, .060, .105); g.add_color_stop_rgb(1, .010, .020, .040); c.set_source(g); c.paint(); r = random.Random(21)
    for i in range(120):
        x, y, z = r.random() * W, r.random() ** 1.3 * 560, .8 + r.random() * 1.9; c.arc(x, y, z, 0, 2 * pi); c.set_source_rgba(.86, .92, 1, (.25 + .5 * r.random()) * (.7 + .3 * sin(t * 1.7 + i))); c.fill()
    for i in range(46):                                          # vệt nước lấp lánh, gần thì to
        d = r.random() ** .6; y = 632 + d * 440; w = 26 + d * 190; x = (r.random() * (W + 400) + t * (6 + 16 * d)) % (W + 400) - 200; c.move_to(x, y); c.curve_to(x + w * .3, y - 5 - 5 * d, x + w * .7, y + 5 + 5 * d, x + w, y); c.set_source_rgba(.40, .62, .74, .10 + .16 * d); c.set_line_width(2 + 3 * d); c.stroke()
    def wave(y0, k, al, lw, ph=0.0):
        c.new_path()
        for i in range(0, W + 9, 8):
            u = (i - 960) / 960; e = max(0, 1 - u * u) ** 2; c.line_to(i, y0 + k * amp * e * (46 * sin(i * .047 + t * 5.2 + ph) * sin(t * 1.3 + i * .004) + 20 * sin(i * .094 - t * 4.1)))
        c.set_source_rgba(*GOLD, al); c.set_line_width(lw); c.stroke()
    for j in range(5):                                           # bóng của sóng âm trên mặt nước
        wave(650 + j * 40 + j * j * 8, .62 - .1 * j, (.30 - .055 * j) * glow_, 7 - j, .5 * j)
    wave(606, 1, .20 * glow_, 26); wave(606, 1, .34 * glow_, 12); wave(606, 1, .98 * glow_, 4.5)


def far_light(c, t, on=1.0, beam=None, x=1500):
    """Bóng hải đăng trên đảo ở chân trời; beam = góc luồng sáng (rad) hoặc None."""
    ink_ = (.012, .022, .042); fill(c, [(x - 190, 612), (x - 150, 584), (x - 70, 570), (x - 44, 552), (x + 60, 550), (x + 84, 574), (x + 170, 590), (x + 206, 612)], ink_); fill(c, [(x - 24, 552), (x - 16, 372), (x + 16, 372), (x + 24, 552)], ink_); fill(c, [(x - 24, 372), (x - 24, 364), (x + 24, 364), (x + 24, 372)], ink_); fill(c, [(x - 20, 336), (x, 312), (x + 20, 336)], ink_); c.rectangle(x - 13, 336, 26, 28); c.set_source_rgba(1, .90, .55, on); c.fill()
    if on > 0:
        glow(c, x, 350, 170, (1, .86, .45), .75 * on); glow(c, x, 350, 46, (1, .97, .82), on)
        for i in range(6):
            c.rectangle(x - 18 - 5 * i + 6 * sin(t * 3 + i * 2), 628 + i * 34, 36 + 10 * i, 5); c.set_source_rgba(1, .86, .45, .34 * on * (1 - i / 6)); c.fill()
    if beam is not None and on > 0:
        for w, al in ((.15, .10), (.085, .16), (.035, .22)):
            g = ca.RadialGradient(x, 350, 10, x, 350, 1750); g.add_color_stop_rgba(0, 1, .92, .62, al * 2.4 * on); g.add_color_stop_rgba(.5, 1, .88, .52, al * on); g.add_color_stop_rgba(1, 1, .85, .45, 0); c.set_source(g); c.move_to(x, 350); c.line_to(x + 1750 * cos(beam - w), 350 + 1750 * sin(beam - w)); c.line_to(x + 1750 * cos(beam + w), 350 + 1750 * sin(beam + w)); c.close_path(); c.fill()


def big(c, t, x, y, size, col, al=1.0, an="m", font="black"):
    c.push_group(); text(c, t, x, y, size, col, font, an); c.pop_group_to_source(); c.paint_with_alpha(max(0, min(1, al)))


@insert("sea1", "sea2", live=True)
def sea1(c, t, k, name):
    """Bắt đầu gần như không có gì: bóng tối, rồi một đường sáng mảnh rung lên theo tiếng hát."""
    if name == "sea1":
        a = E.ease(min(1, max(0, (t - .3) / 1.6))); night_sea(c, t, .10 + .75 * E.ease(min(1, max(0, (t - 1.0) / 2.6))), a)
    else:
        night_sea(c, t + 4.6, .85 + .25 * sin(t * 3))
    far_light(c, t, 0)


@insert("title", live=True)
def title(c, t, k, name):
    """Đèn hải đăng bừng sáng, luồng sáng quét qua tới đâu thì tên phim hiện ra tới đó."""
    night_sea(c, t + 6.6, .9 - .55 * E.ease(min(1, t / 2.5))); on = min(1, max(0, (t - .35) / .25)); q = E.ease(min(1, max(0, (t - .6) / 2.9))); an = pi + .62 - q * .80      # quét từ dưới trái lên
    far_light(c, t, on, an if q < 1 or t < 3.7 else pi - .18 + .05 * sin(t * .7), 1640); out = min(1, max(0, (T_(t, k) - t) / .5))
    edge = 120 + 1740 * E.ease(min(1, max(0, (t - .8) / 2.5)))      # mép sáng quét ngang dòng chữ
    if t > .8:                                                    # chữ sáng dần theo mép quét mềm; ngay mép thì lóe trắng
        for col, lo, hi, al in (("FFC400", edge - 260, edge, 1), ("FFF3C4", edge - 420, edge - 40, .9)):
            c.push_group(); text(c, "TẦN SỐ 47", 130, 330, 236, col, "black", "l"); m = c.pop_group(); g = ca.LinearGradient(lo, 0, hi, 0)
            if col == "FFC400":
                g.add_color_stop_rgba(0, 1, 1, 1, out); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            else:
                g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(.6, 1, 1, 1, al * (edge < 1850) * out); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(m); c.mask(g)
    d = min(1, max(0, (t - 3.5) / .7))
    if d > 0:
        c.rectangle(134, 762, 8, 112 * E.ease(d)); c.set_source_rgba(*GOLD, out); c.fill(); big(c, f"Tập {META['no']}", 168, 780, 40, "BFD7DF", d * out, "l", "inter"); big(c, META["name"], 166, 846, 70, "FFFFFF", d * out, "l")


def T_(t, k):
    return t / max(k, 1e-3)


@insert("end", live=True)
def end(c, t, k, name):
    """Radio đã rút điện mà kim tự nhích tới 47 → đèn hải đăng vụt tắt → câu hỏi → đèn sáng lại, tên tập sau."""
    if t < 6.2:
        z = 1 + .16 * E.ease(min(1, t / 5.6)); c.save(); c.translate(820, 470); c.scale(z, z); c.translate(-820, -470)
        back(c, "#1B2638", "#131B2A", 850); rect(c, 1290, 110, 520, 430, "#0E1A30", 14); far_s = .62; c.save(); c.rectangle(1300, 120, 500, 410); c.clip(); c.translate(1530 - 1500 * far_s, 440 - 606 * far_s); c.scale(far_s, far_s); night_sea(c, t, .04, 0); far_light(c, t, 1 if t < 6.0 else 0, pi + .25 + .3 * sin(t * .9)); c.restore(); stroke(c, [(1550, 116), (1550, 536)], world.INK, 16); stroke(c, [(1296, 330), (1804, 330)], world.INK, 14); rect(c, 1262, 536, 576, 30, "#4A382B", 9)
        rect(c, 230, 300, 960, 560, "#4A3C33", 12); rect(c, 286, 352, 850, 290, "#2B2A28", 9); u = min(1, max(0, (t - 1.2) / 2.5)); gl = .25 + .75 * u; g = ca.LinearGradient(286, 0, 1136, 0); g.add_color_stop_rgba(0, 1, .72, .25, .16 * gl); g.add_color_stop_rgba(.66, 1, .80, .36, .62 * gl); g.add_color_stop_rgba(1, 1, .72, .25, .14 * gl); c.set_source(g); c.rectangle(292, 358, 838, 278); c.fill()
        X = lambda f: 340 + (f - 20) * 19.2                       # thang 20–60
        for f in range(20, 61):
            on = f % 10 == 0; stroke(c, [(X(f), 560), (X(f), 560 - (70 if on else 48 if f % 5 == 0 else 28))], rgb("#FFE7B0" if on else "#B59B6A"), 7 if on else 4)
            if on:
                text(c, str(f), X(f), 600, 40, "FFE7B0")
        st = [(0, 24), (1.1, 24), (1.5, 31), (1.9, 31), (2.25, 38), (2.6, 38), (2.95, 43.5), (3.2, 43.5), (3.65, 47)]; f = 47
        for (a, x0), (b, x1) in zip(st, st[1:]):
            if a <= t < b:
                f = x0 + (x1 - x0) * E.ease((t - a) / (b - a)); break
        lit = E.ease(min(1, max(0, (t - 3.65) / .5))); f += .12 * sin(t * 30) * (1 - lit)
        if lit:
            glow(c, X(47), 500, 260, (1, .80, .30), .55 * lit); fill(c, [(X(47) - 92, 366), (X(47) + 92, 366), (X(47) + 92, 474), (X(47) - 92, 474)], (.07, .06, .05), 0); big(c, "47", X(47), 420, 100 + 12 * lit, "FFC400", lit)
        stroke(c, [(X(f), 372 if not lit else 486), (X(f), 628)], world.INK, 18); stroke(c, [(X(f), 372 if not lit else 486), (X(f), 628)], rgb("#E4573A"), 10)
        for i, x in enumerate((420, 560)):
            oval(c, x, 752, 56, 56, rgb("#8E949C"), 9); stroke(c, [(x, 752), (x + 40 * cos(-.8 + i), 752 + 40 * sin(-.8 + i))], world.INK, 9)
        for i in range(8):
            for j in range(3):
                oval(c, 720 + i * 50, 712 + j * 40, 9, 9, world.INK)
        pl = [(1080, 1010), (1170, 960), (1300, 985), (1420, 958)]; stroke(c, [(1190, 800), (1250, 900), (1110, 960), (1080, 1010)] + pl[1:], world.INK, 24); stroke(c, [(1190, 800), (1250, 900), (1110, 960), (1080, 1010)] + pl[1:], rgb("#3D4048"), 12); rect(c, 1420, 924, 92, 70, "#3D4048", 9); [stroke(c, [(1514, 943 + d), (1556, 943 + d)], rgb("#C9CED6"), 12) for d in (0, 32)]      # phích cắm nằm trên bàn
        c.restore()
        if t > 5.75:
            c.set_source_rgba(0, 0, 0, min(1, (t - 5.75) / .12)); c.paint()
        return
    u = t - 6.2; back_ = E.ease(min(1, max(0, (u - 5.4) / .5))); night_sea(c, t, .30 + .5 * max(0, sin(min(pi, max(0, u - 1.2) * .55))), .25 + .75 * E.ease(min(1, max(0, (u - .9) / 1.2)))); far_light(c, t, back_, (pi + .30 - .14 * (u - 5.4)) if back_ else None, 1640)
    a = E.ease(min(1, max(0, (u - .7) / .9))); up = 0
    L = ("AI ĐÃ GỌI", "TÊN BÁC TÍN?")
    for i, q in enumerate(L):
        big(c, q, 130, 236 + i * 168 + 20 * (1 - a), 164, "FFC400" if i else "FFFFFF", min(1, max(0, (u - .7 - .5 * i) / .7)), "l")
    d = min(1, max(0, (u - 5.7) / .7))
    if d > 0:
        c.rectangle(134, 762, 8, 112 * E.ease(d)); c.set_source_rgba(*GOLD, 1); c.fill(); big(c, "Tập 2", 168, 780, 40, "BFD7DF", d, "l", "inter"); big(c, "Sau tiếng gọi", 166, 846, 70, "FFFFFF", d, "l")


# ---------- bãi đá lúc tỉnh dậy
def beach(c, t):
    """Bãi đá nhìn chếch sát mặt cát: trời, biển, đảo hải đăng xa, đá, cát ướt, sóng liếm vào."""
    g = ca.LinearGradient(0, 0, 0, 430); g.add_color_stop_rgb(0, *rgb("#7FAACB")); g.add_color_stop_rgb(1, *rgb("#F0E2C6")); c.set_source(g); c.paint(); c.rectangle(0, 400, W, 400); c.set_source_rgb(*rgb("#5E93A4")); c.fill(); r = random.Random(31); stroke(c, [(-10, 400), (W + 10, 400)], world.INK, 5)
    for i in range(34):
        d = r.random(); y = 418 + d * 190; w = 40 + d * 150; x = (r.random() * 2200 + t * 14) % 2200 - 140; stroke(c, [(x, y), (x + w / 2, y - 7), (x + w, y)], rgb("#E9F2EF" if i % 3 else "#417F93"), 3 + 2 * d)
    k = .34; X = lambda a: 1440 + a * k; Y = lambda b: 408 - b * k                          # đảo xa
    fill(c, [(X(a), Y(b)) for a, b in ((-520, 0), (-440, 70), (-260, 96), (-190, 130), (190, 136), (270, 90), (460, 60), (540, 0))], rgb("#857C77"), 6)
    for i, col in enumerate(("#F0EADF", "#C9553C", "#F0EADF", "#C9553C")):
        a, b = 70 - i * 6, 64 - i * 6; fill(c, [(X(-a), Y(130 + i * 120)), (X(-b), Y(250 + i * 120)), (X(b), Y(250 + i * 120)), (X(a), Y(130 + i * 120))], rgb(col), 5)
    fill(c, [(X(-36), Y(612)), (X(-36), Y(674)), (X(36), Y(674)), (X(36), Y(612))], rgb("#FFE27A"), 5); fill(c, [(X(-50), Y(674)), (X(0), Y(724)), (X(50), Y(674))], rgb("#C9553C"), 5)
    s_ = 26 * sin(t * 1.1); edge = lambda dy: [(x, 640 + dy + 26 * sin(x * .0042) + 12 * sin(x * .011 + 1)) for x in range(-20, W + 60, 60)]
    fill(c, edge(-40) + [(W + 40, H + 20), (-40, H + 20)], rgb("#A8946F")); fill(c, edge(56) + [(W + 40, H + 20), (-40, H + 20)], rgb("#CDBB98")); fill(c, [(-40, 560)] + edge(-30 + s_) + [(W + 40, 560)], rgb("#78A9B3")); stroke(c, edge(-30 + s_), rgb("#F4F8F3"), 18); stroke(c, edge(-18 + s_), rgb("#D9E6E2"), 6)
    for x, y, k_ in ((150, 700, 1.35), (1790, 720, 1.5), (1480, 664, .8), (520, 650, .62)):
        P = lambda q: [(x + a * k_, y - b * k_) for a, b in q]; oval(c, x, y + 4, 200 * k_, 20 * k_, (.2, .2, .22), a=.28); fill(c, P([(-190, -8), (-160, 90), (-60, 170), (70, 150), (170, 70), (200, -8)]), rgb("#857C77"), 9); fill(c, P([(-160, 90), (-60, 170), (70, 150), (10, 92), (-80, 70)]), rgb("#A39A93"), 4)
    for i in range(30):
        x, y = r.random() * W, 800 + r.random() * 270; oval(c, x, y, 7 + r.random() * 12, 5 + r.random() * 5, rgb("#A9987F" if i % 3 else "#8D8378"), 3)


@insert("wake", "wake2", live=True)
def wake(c, t, k, name):
    beach(c, t); actor(c, "cucla", "backlie", 900, 930, 560); q = E.ease(min(1, max(0, (t - .3) / 1.5))) if name == "wake" else 1; walk = name == "wake" and .3 < t < 1.8; x = 1800 - 420 * q; actor(c, "bip", ("bip_walk" if int(t * 8) % 2 else "bip_stand") if walk else "bip_sniff", x, 950, 290)
    if name == "wake" and t < .9:                               # mở mắt: hai mí khép từ từ mở ra
        h_ = 540 * (1 - E.ease(t / .9)); c.set_source_rgb(0, 0, 0); c.rectangle(0, 0, W, h_); c.fill(); c.rectangle(0, H - h_, W, h_); c.fill()


# ---------- trạm, buổi sáng
def table(c, y=560):
    back(c, "#93A4AB", "#7F929B", y)


@insert("porridge", live=True)
def porridge(c, t, k, name):
    """Hai tay bác Tín bưng khay có hai bát cháo, đặt xuống bàn, đẩy một bát sang cho Bíp."""
    table(c, 470); q = E.ease(min(1, t / 1.1)); y = -330 * (1 - q); rect(c, 470, 742 + y, 980, 56, "#6E4A3A", 11); rect(c, 440, 712 + y, 1040, 44, "#8A5A44", 11); bowl(c, 730, 590 + y, 205, "#4F7F95"); bowl(c, 1190, 610 + y, 180, "#E3B04B", spoon=0)
    if q > .9:
        steam(c, 730, 560, t); steam(c, 1190, 580, t + .4)
    away = E.ease(min(1, max(0, (t - 1.7) / .7))); hand(c, [(-60 - 300 * away, 1180), (160 - 420 * away, 960 + y), (446 - 640 * away, 742 + y)], TIN, ORANGE, 1.25); hand(c, [(1980 + 300 * away, 1180), (1760 + 420 * away, 960 + y), (1474 + 640 * away, 742 + y)], TIN, ORANGE, 1.25)


@insert("bowl_bip", live=True)
def bowl_bip(c, t, k, name):
    """Bíp bỏ bát vàng của mình, thò mũi sang bát xanh của Cục Lạ."""
    table(c, 520); bowl(c, 620, 700, 200, "#4F7F95", spoon=-1); bowl(c, 1440, 730, 180, "#E3B04B", spoon=0); steam(c, 1440, 690, t + .5); q = E.ease(min(1, max(0, (t - .5) / .9))); actor(c, "bip", "bip_sniff" if q > .8 else "bip_look_up", 1290 - 330 * q, 900, 470); bob = 5 * sin(t * 9) * (q > .95)
    text(c, "bát của Cục Lạ", 620, 470, 46, "26313D"); text(c, "bát của Bíp", 1560, 470, 46, "26313D")
    if q > .95:
        for i in range(3):
            oval(c, 700 + i * 34, 664 - 18 * abs(sin(t * 9 + i)) + bob, 7, 7, rgb("#F2E7CB"), 4)


@insert("fold", "fold2", live=True)
def fold(c, t, k, name):
    """fold: hai tay Cục Lạ kéo chiếc khăn nhăn ra; fold2: gấp đôi lại rồi vuốt phẳng."""
    table(c, 250); L, R_, T0, B = 470, 1450, 430, 900
    if name == "fold":
        q = E.ease(min(1, max(0, (t - .8) / 1.4))); r = random.Random(5); n = 60; J = lambda: 0; W_ = lambda i, s_: (1 - q) * (34 * sin(i * .42 + s_) + 20 * sin(i * .95 + 2 * s_))
        P = [(L + (1 - q) * 190 + (R_ - L - (1 - q) * 380) * i / n, T0 + (1 - q) * 110 + W_(i, 1)) for i in range(n + 1)] + [(R_ - (1 - q) * 190 - (R_ - L - (1 - q) * 380) * i / n, B - (1 - q) * 90 + W_(i, 4)) for i in range(n + 1)]; fill(c, P, rgb("#FFF4E2"), 11)
        for i in range(5):
            x = 700 + i * 130; stroke(c, [(x, T0 + 120 + J()), (x + 60 * (1 - q) + 4, B - 110 + J())], rgb("#D8C3A0"), 4 + 8 * (1 - q))
        for y in (T0 + 70, B - 70):
            q > .97 and stroke(c, [(L + 14, y), (R_ - 14, y)], rgb("#E0664A"), 16)
        hl, hr = (L + (1 - q) * 190 + 10, 690), (R_ - (1 - q) * 190 - 10, 690)
    else:
        q = E.ease(min(1, max(0, (t - .4) / 1.2))); fill(c, [(L, T0), ((L + R_) / 2, T0), ((L + R_) / 2, B), (L, B)], rgb("#FFF4E2"), 11); [stroke(c, [(L + 14, y), ((L + R_) / 2 - 10, y)], rgb("#E0664A"), 16) for y in (T0 + 70, B - 70)]; m = (L + R_) / 2; an = pi * q; x = m + (R_ - m) * cos(an); lift = 190 * sin(an); fill(c, [(m, T0), (x, T0 - lift), (x, B - lift), (m, B)], rgb("#FFF4E2" if q < .5 else "#F3E3C4"), 11)
        for y in (T0 + 70, B - 70):
            stroke(c, [(m + (12 if x > m else -12), y), (x + (-14 if x > m else 14), y - lift)], rgb("#E0664A"), 16)
        sm = max(0, t - 1.9); hr = (x, 690 - lift) if q < 1 else (560 + 260 * (.5 - .5 * cos(min(2 * pi, sm * 3))), 640); hl = (L + 30, 800)
    hand(c, [(hl[0] - 560, 1200), (hl[0] - 260, 960), hl], WHITE, None, .86); hand(c, [(hr[0] + 560, 1200), (hr[0] + 270, 960), hr], WHITE, None, .86)


@insert("frame2", live=True)
def frame2(c, t, k, name):
    frame(c, t, k, name); q = E.ease(min(1, t / .6)); hand(c, [(160, 1220), (430 - 120 * (1 - q), 900), (800 - 360 * (1 - q), 676 + 200 * (1 - q))], TIN, ORANGE, 1.2)


@insert("fishdrop", live=True)
def fishdrop(c, t, k, name):
    """Con cá tuột khỏi tay bà Mầm, rơi xuống sàn cạnh rổ."""
    back(c, "#93A4AB", "#84959D"); fill(c, [(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], rgb("#8B7361"), 10); [stroke(c, [(x, 640), (x - 260, 1100)], rgb("#6B5646"), 5) for x in range(100, 2300, 200)]; q = min(1, max(0, (t - .7) / .45)); b = abs(sin(min(1, max(0, (t - 1.15) / .5)) * pi)) * 46; y = 400 + 470 * q * q - b; rot = -1.1 + 1.1 * q + (.10 * sin(t * 30) * max(0, 1 - (t - 1.15) / 1.2) if t > 1.15 else 0)
    person(c, "mam", "surprise", "surprise" if t > .5 else "smile", 1290, 1030, 2.75, -1); oval(c, 800, 905, 20 + 180 * q, 6 + 20 * q, (.1, .1, .12), a=.35); c.save(); c.translate(800 + 40 * (1 - q), y); c.rotate(rot)
    fill(c, [(-230, 0), (-150, -72), (20, -86), (140, -30), (230, -92), (214, 0), (230, 84), (140, 30), (20, 78), (-150, 66)], rgb("#8FB3C4"), 12); fill(c, [(-210, 16), (-60, 34), (120, 22), (20, 70), (-150, 60)], rgb("#DCE8EA"), 4); oval(c, -158, -14, 17, 17, (1, 1, 1), 6); oval(c, -158, -14, 7, 7, world.INK); stroke(c, [(-96, -52), (-82, 0), (-100, 46)], world.INK, 7); fill(c, [(-30, -84), (30, -130), (66, -76)], rgb("#6F96A8"), 9); c.restore()


# ---------- bến cá
@insert("market", "market2", live=True)
def market(c, t, k, name):
    """Chợ cá đông: ba lớp bóng người đi ngược chiều nhau sau và trước nhân vật."""
    g = ca.LinearGradient(0, 0, 0, 560); g.add_color_stop_rgb(0, *rgb("#8FB6CC")); g.add_color_stop_rgb(1, *rgb("#F0E2C6")); c.set_source(g); c.paint(); c.rectangle(0, 480, W, 200); c.set_source_rgb(*rgb("#5E93A4")); c.fill(); stroke(c, [(-10, 480), (W + 10, 480)], world.INK, 5)
    for x, col in ((260, "#D9694A"), (1230, "#4F7F95"), (1760, "#5F8063")):
        y = 560 + 5 * sin(t * 1.2 + x); fill(c, [(x - 170, y - 50), (x - 120, y + 30), (x + 130, y + 30), (x + 200, y - 66), (x + 60, y - 34)], rgb(col), 8); stroke(c, [(x, y - 40), (x, y - 330)], world.INK, 8)
    fill(c, [(-20, 640), (1940, 640), (1940, 1100), (-20, 1100)], rgb("#BFB29B"), 9); [stroke(c, [(960 + (x - 960) * .7, 640), (960 + (x - 960) * 1.9, 1100)], rgb("#A39780"), 4) for x in range(-1000, 2921, 190)]
    class Pen:                                                   # dùng lại bóng người của bối cảnh bến cá
        def card(_, o, P, col, w=0, sh=1.0):
            x, y, u = o; fill(c, [(x + a * u, y - b * u) for a, b in P], world.rgb(col, sh), 0)
    pen = Pen(); r = random.Random(14 if name == "market" else 15)
    def crowd(n, y, u, col, v):
        for i in range(n):
            f = 1 if i % 2 else -1; sp = v * (.6 + .8 * r.random()) * f; still = r.random() < .35; sp = 0 if still else sp; span = W + 600; x = (i * span / n + r.random() * 120 + sp * t) % span - 300; kind = r.randrange(5); ph = r.random() * 6; shade_at(pen, x, y - (0 if still else abs(sin(t * 5 + ph)) * 7 * u), u * (.94 + .12 * r.random()), kind, f, col, 0 if still else sin(t * 5 + ph))
    crowd(9, 742, .86, "#9CB0B6", 46)
    for x, col in ((330, "#D9694A"), (960, "#4F7F95"), (1590, "#E3B04B")):
        for a in (-215, 215):
            rect(c, x + a - 8, 330, 16, 470, "#7A5C3E", 6)
        rect(c, x - 230, 660, 460, 150, "#B08B62", 9); [fill(c, [(x - 170 + i * 92 + a, 652 + b) for a, b in ((-40, 0), (-14, -20), (26, -12), (48, -24), (48, 12), (26, 4), (-14, 14))], rgb(("#8FB3C4", "#A9C6D2", "#7FA2B5", "#C7D8DC", "#8FB3C4")[i]), 5) for i in range(5)]; n = 7
        for i in range(n):
            a, b = x - 270 + 540 * i / n, x - 270 + 540 * (i + 1) / n; fill(c, [(a + 26, 262), (b + 26 - 52 / n, 262), (b, 372), (a, 372)], rgb(col if i % 2 == 0 else "#FFF4E2"), 6)
    crowd(7, 862, 1.12, "#6B8290", 70)
    if name == "market2":
        x = 560 + 120 * t; s_ = int(t * 5) % 2; person(c, "tin", "side_walk" if s_ else "side_listen", "side_neutral", x + 170, 1000 - 6 * s_, 1.5, 1); actor(c, "cucla", "right90", x - 80, 1004 - 8 * (1 - s_), 350); actor(c, "bip", "bip_walk" if s_ else "bip_stand", x - 300, 1010, 160, flip=True)
    crowd(3 if name == "market" else 4, 1150 if name == "market" else 1500, 1.95, "#3D5060", 130)


def shade_at(pen, x, y, u, kind, f, col, step):
    class P:
        def card(_, o, q, c_, w=0, sh=1.0):
            pen.card((x, y, u), q, c_, 0, sh)
    world.shade(P(), 0, 0, kind, f, 1.0, col, step)


# ---------- nắp chai
CAP = {"red": "#C9553C", "yellow": "#E3B04B", "blue": "#4F7F95", "green": "#7C9468"}


def cap(c, x, y, col, rot=0.0, k=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); fill(c, [(-78, -8), (78, -8), (74, 22), (-74, 22)], rgb(col), 7)
    for i in range(9):
        stroke(c, [(-64 + i * 16, 2), (-64 + i * 16, 20)], world.INK, 3)
    oval(c, 0, -8, 78, 24, rgb(col), 7); oval(c, 0, -10, 56, 15, rgb("#FFF4E2"), 4); c.restore()


def jar(c, x, y):
    """Hũ đựng nắp chai và một nắp đang đựng ốc vít, cho thấy chúng dùng để làm gì."""
    rect(c, x - 120, y - 300, 240, 300, "#CFE0E4", 10); r = random.Random(3)
    for i in range(13):
        cap(c, x - 70 + (i % 3) * 68, y - 34 - (i // 3) * 46, list(CAP.values())[r.randrange(4)], r.random() * .8 - .4, .62)
    rect(c, x - 132, y - 336, 264, 46, "#8A6A4C", 9); stroke(c, [(x - 92, y - 270), (x - 92, y - 60)], (1, 1, 1), 12)


def screws(c, x, y):
    oval(c, x, y, 120, 36, rgb("#C9553C"), 9); oval(c, x, y - 4, 94, 25, rgb("#FFF4E2"), 5)
    for a, b, r_ in ((-40, -4, .3), (0, 4, -.5), (36, -6, 1.0), (14, -14, .1)):
        c.save(); c.translate(x + a, y + b); c.rotate(r_); stroke(c, [(-22, 0), (20, 0)], world.INK, 14); stroke(c, [(-22, 0), (20, 0)], rgb("#C9CED6"), 7); stroke(c, [(-24, -10), (-24, 10)], world.INK, 8); c.restore()


STACK = ((690, "red", 5), (930, "yellow", 6), (1170, "blue", 5))


def desk_caps(c):
    table(c, 560); rect(c, 1500, 250, 380, 330, "#5B4A3E", 10); rect(c, 1530, 280, 180, 100, "#6B665C", 7); [oval(c, 1760 + i * 66, 330, 24, 24, rgb("#C9CED6"), 6) for i in range(2)]; jar(c, 280, 860); screws(c, 1560, 900)


@insert("caps", live=True)
def caps(c, t, k, name):
    """Tay Cục Lạ đặt từng nắp lên đúng chồng cùng màu."""
    desk_caps(c); seq = [(0, 3), (1, 4), (2, 3), (1, 5), (0, 4), (2, 4)]; step = 1.15; n = int(t / step); u = (t % step) / step; done = [3, 4, 3]
    for j, _ in seq[:n]:
        done[j] += 1
    for j, (x, col, m) in enumerate(STACK):
        for i in range(min(done[j], m)):
            cap(c, x + (i % 2) * 5, 860 - i * 42, CAP[col])
    if n < len(seq):
        j = seq[n][0]; x, col, _ = STACK[j]; y1 = 860 - done[j] * 42; q = E.ease(min(1, u / .7)); X, Y = 330 + (x - 330) * q, 520 - 120 * sin(pi * q) + (y1 - 520) * q; cap(c, X, Y, CAP[col], .5 * (1 - q)); hand(c, [(X - 120, 1240), (X - 130, Y + 290), (X - 62, Y + 24)], WHITE, None, .8)


@insert("caps_shake", live=True)
def caps_shake(c, t, k, name):
    desk_caps(c); a = min(1, t / .8)
    for j, (x, col, m) in enumerate(STACK):
        for i in range(m):
            cap(c, x + (i % 2) * 5 + a * (2 + i * 2.4) * sin(t * 46 + i * 1.3 + j), 860 - i * 42 - a * 3 * abs(sin(t * 46 + i)), CAP[col], a * .02 * i * sin(t * 40 + j))
        for s_ in (-1, 1):
            for i in range(2):
                y = 700 + i * 70; stroke(c, [(x + s_ * (118 + 8 * sin(t * 40)), y), (x + s_ * (142 + 8 * sin(t * 40)), y + 22), (x + s_ * (118 + 8 * sin(t * 40)), y + 44)], rgb("#FFE7B0"), 8)


@insert("caps_fall", live=True)
def caps_fall(c, t, k, name):
    desk_caps(c); r = random.Random(9); s0 = .45
    for j, (x, col, m) in enumerate(STACK):
        for i in range(m):
            dx, rot, v = (r.random() * 1.6 - .5) * (40 + 62 * i), (r.random() - .4) * 5, r.random(); q = min(1, max(0, (t - s0 - .04 * (m - i)) / (.55 + .2 * v))); h_ = i * 42; y = 860 + 70 * v * q * (i > 0) - h_ * (1 - q * q) - 60 * sin(pi * q) * (i > 1)
            sh = (1 - q) * 4 * sin(t * 46 + i); cap(c, x + dx * q * (i > 0) + sh, y, CAP[col], (rot * q if q < 1 else round(rot / pi) * pi * 0 + .12 * (v - .5)) * (i > 0))


# ---------- cửa niêm phong
def door(c, water=False):
    back(c, "#8E8F90", "#6F7173"); [stroke(c, [(0, j * 170), (W, j * 170)], rgb("#5F6163"), 7) for j in range(7)]; rect(c, 460, -40, 1000, 1200, "#4A5358", 18); rect(c, 520, 20, 880, 1200, "#66737A", 10)
    for y in (130, 620, 1010):
        rect(c, 520, y, 880, 70, "#4A5358", 8); [oval(c, x, y + 35, 18, 18, rgb("#2A3238"), 6) for x in (580, 960, 1340)]
    for a, b in (((540, 250), (1380, 590)), ((540, 590), (1380, 250))):      # dải băng niêm phong chéo cửa
        stroke(c, [a, b], world.INK, 74); stroke(c, [a, b], rgb("#E3B04B"), 56); [stroke(c, [(a[0] + (b[0] - a[0]) * i / 12 - 12, a[1] + (b[1] - a[1]) * i / 12 + 18), (a[0] + (b[0] - a[0]) * i / 12 + 12, a[1] + (b[1] - a[1]) * i / 12 - 18)], rgb("#3D4048"), 12) for i in range(1, 12)]
    rect(c, 620, 330, 680, 190, "#FBF3DC", 11); text(c, "NIÊM PHONG", 960, 396, 78, "B5412C"); text(c, "Cấm vào · Khu nghiên cứu", 960, 474, 40, "26313D", "inter"); stroke(c, [(1270, 740), (1270, 930)], world.INK, 44); stroke(c, [(1270, 740), (1270, 930)], rgb("#C98B3E"), 28)


@insert("irondoor", live=True)
def irondoor(c, t, k, name):
    """Tay Cục Lạ rụt rè đưa tới tay nắm, dừng lại ngay trước khi chạm."""
    door(c); q = E.ease(min(1, max(0, (t - 1.9) / 2.0))); x = 1880 - 520 * q + 4 * sin(t * 5); hand(c, [(x + 560, 1230), (x + 260, 1010), (x, 846)], WHITE, None, 1.05)


@insert("irondoor2", live=True)
def irondoor2(c, t, k, name):
    """Vệt nước cũ, rêu và muối dưới chân cửa; nước rỉ ra từ khe: lý do không được mở."""
    z = 1 + .10 * E.ease(min(1, t / 6)); c.save(); c.translate(960, 760); c.scale(z, z); c.translate(-960, -760); door(c); e = [(x, 700 + 12 * sin(x * .013) + 7 * sin(x * .031)) for x in range(-200, 2201, 40)]
    c.move_to(*e[0]); [c.line_to(*p) for p in e]; c.line_to(2200, 1300); c.line_to(-200, 1300); c.close_path(); c.set_source_rgba(.10, .25, .27, .40); c.fill(); stroke(c, e, rgb("#DCE6E0"), 8); stroke(c, [(x, y + 40) for x, y in e], rgb("#9FB0A6"), 4); r = random.Random(8)
    for i in range(26):
        x = r.random() * W; y = 730 + r.random() * 300; oval(c, x, y, 12 + r.random() * 26, 7 + r.random() * 10, rgb("#5F7A5A" if i % 3 else "#7C9468"), 3)
    for i in range(4):
        x = 640 + i * 215; u = (t * .8 + i * .3) % 1; y = 690 + 300 * u * u; fill(c, [(x, y - 26), (x + 13, y), (x, y + 14), (x - 13, y)], rgb("#A9DCE8"), 5)
    h_ = 70 + 10 * sin(t * 1.2); c.rectangle(-200, 1080 - h_, 2400, 400); c.set_source_rgba(.36, .62, .70, .78); c.fill(); stroke(c, [(x, 1080 - h_ + 6 * sin(x * .012 + t * 2)) for x in range(-200, 2201, 40)], rgb("#E9F2EF"), 8); c.restore()


# ---------- thùng đổ
@insert("crate", live=True)
def crate(c, t, k, name):
    """Thùng để trên bậc cao rung rồi lật xuống; Bíp đang chạy ngang qua bên dưới."""
    crate_room(c); fall = 2.6; u = min(1, max(0, (t - fall) / .55)); q = u * u; rect(c, 1500, 470, 520, 640, "#8A857E", 11); rect(c, 1470, 430, 560, 60, "#B3AEA6", 10); rect(c, 450, 712, 170, 198, "#6E747A", 11)
    run = min(1, max(0, (t - 1.3) / 1.25)); bx = 1330 - 540 * run; sh = .012 * sin(t * 44) * (t < fall) * min(1, t); actor(c, "bip", ("bip_run" if int(t * 9) % 2 else "bip_walk") if 1.3 < t < 2.55 else "bip_alert", bx, 925, 225)
    # thùng: từ đứng thẳng trên bậc (góc phải dưới 2440,430) xuống tựa nghiêng (1560,900)
    c.save(); ox, oy, rot = 2440 + (1560 - 2440) * q, 430 + 470 * q - 120 * sin(pi * u), .21 * q + sh - .5 * sin(pi * u) * .4; c.translate(ox - 1560, oy - 900); crate_box(c, rot); c.restore()
    if 0 < t - fall - .5 < .8:
        v = t - fall - .5
        for i in range(9):
            a = -pi * i / 8; d = v * 420; oval(c, 1060 + cos(a) * (420 + d), 900 + sin(a) * (40 + d * .5), 26 * (1.1 - v), 22 * (1.1 - v), rgb("#D8D2C6"))


@insert("crate_stuck", live=True)
def crate_stuck(c, t, k, name):
    """Cận khoảng trống: góc thùng gác lên bậc đá, Bíp ngồi lọt bên dưới."""
    z = 1 + .55 * E.ease(min(1, t / 1.6)); c.save(); c.translate(820, 850); c.scale(z, z); c.translate(-860, -830); crate_room(c); rect(c, 450, 712, 170, 198, "#6E747A", 11); actor(c, "bip", "bip_alert" if int(t * 1.6) % 2 else "bip_sit", 790, 925, 225); crate_box(c, .21); c.restore()
    if t > 2.2:                                                  # vòng chỉ chỗ gác lên bậc đá
        a = min(1, (t - 2.2) / .3); c.arc(820 + (604 - 860) * z, 850 + (704 - 830) * z, 74 + 5 * sin(t * 5), 0, 2 * pi); c.set_source_rgba(*GOLD, a); c.set_line_width(12); c.stroke()


# ---------- phòng ngủ
def bedroom(c, t, night):
    back(c, "#C9B594", "#B5A07F"); [stroke(c, [(x, 0), (x, 760)], rgb("#AD9A7B"), 5) for x in range(60, 1960, 170)]; fill(c, [(-20, 760), (1940, 760), (1940, 1100), (-20, 1100)], rgb("#947A63"), 9); [stroke(c, [(x, 760), (x - 130, 1100)], rgb("#735D4A"), 5) for x in range(140, 2300, 210)]
    rect(c, 1180, 110, 430, 330, "#8FB6CC" if not night else "#16243F", 13); c.save(); c.rectangle(1188, 118, 414, 314); c.clip(); c.rectangle(1180, 300, 440, 150); c.set_source_rgb(*rgb("#5E93A4" if not night else "#1D3450")); c.fill(); fill(c, [(1430, 306), (1456, 284), (1540, 282), (1570, 306)], rgb("#857C77" if not night else "#0D1626"), 5); fill(c, [(1486, 284), (1490, 196), (1508, 196), (1512, 284)], rgb("#F0EADF" if not night else "#0D1626"), 4); rect(c, 1488, 180, 22, 18, "#FFE27A", 3)
    if night:
        for i in range(14):
            c.arc(1200 + (i * 137) % 400, 130 + (i * 71) % 130, 2.4, 0, 2 * pi); c.set_source_rgba(1, 1, .9, .7); c.fill()
        glow(c, 1499, 189, 120, (1, .88, .5), .7 + .25 * sin(t * 1.4))
    c.restore(); stroke(c, [(1395, 116), (1395, 436)], world.INK, 11); rect(c, 1156, 436, 480, 28, "#A5804F", 8)


def bed(c, who=True, bip="sleep", mid=False, empty=False):
    """Giường gỗ nhìn ngang: đầu giường trái, gối, nệm, chăn xanh phủ nửa người, cuối giường phải. Người vẽ xen giữa nệm và chăn."""
    rect(c, 150, 330, 74, 660, "#8A6A4C", 13); rect(c, 1640, 560, 66, 430, "#8A6A4C", 13); rect(c, 200, 800, 1470, 110, "#A5804F", 12); rect(c, 212, 690, 1440, 120, "#F3E8D0", 12)
    fill(c, [(236, 700), (250, 600), (420, 570), (590, 596), (610, 700)], rgb("#FFF9EC"), 11)


def quilt(c, x0, x1=1652, body=True):
    P = [(x0, 820), (x0 - 8, 660 if body else 690), (x0 + 90, 596 if body else 672), (x0 + 330, 590 if body else 676), (x0 + 520, 640 if body else 676), (x1, 676), (x1 + 4, 872)] ; fill(c, P + [(x1 - 260, 900), (x0 + 420, 872), (x0 + 170, 896)], rgb("#4F7F95"), 12); fill(c, [(x0 - 8, 660 if body else 690), (x0 + 90, 596 if body else 672), (x0 + 150, 596 if body else 672), (x0 + 70, 700), (x0 + 74, 840), (x0, 820)], rgb("#FFF4E2"), 9)
    for x in range(int(x0) + 240, int(x1) - 60, 190):
        oval(c, x, 770, 15, 15, rgb("#8FB0BC"), 4)


def dim(c, a=.46):
    c.set_source_rgba(.05, .08, .24, a); c.paint(); g = ca.RadialGradient(700, 600, 60, 700, 600, 900); g.add_color_stop_rgba(0, 1, .80, .42, .16); g.add_color_stop_rgba(1, 1, .80, .42, 0); c.set_source(g); c.paint()


@insert("bed", "bed_glow", live=True)
def bed_night(c, t, k, name):
    """Đêm: Cục Lạ nằm trên giường, gối đầu, đắp chăn; Bíp cuộn tròn phía cuối giường."""
    bedroom(c, t, True); bed(c); g_ = name == "bed_glow"; br = 3 * sin(t * 1.7); actor(c, "cucla", "sleep", 640, 742 + br * .4, 560, shadow=False); quilt(c, 690); up = g_ and t > .8; actor(c, "bip", "bip_alert" if up else "bip_sleep", 1410, 700, 250, shadow=False); dim(c)
    if g_:
        a = E.ease(min(1, max(0, (t - .3) / .6))) * (.75 + .25 * sin(t * 5)); glow(c, 1520, 600, 420, (.55, .95, 1), .55 * a); glow(c, 1520, 600, 170, (1, .96, .55), .85 * a)
    else:
        for i in range(2):
            u = (t * .35 + i * .5) % 1; big(c, "z", 900 + 90 * u, 470 - 130 * u, 50 + 34 * u, "FFF4E2", sin(pi * u))


SPOT["bed"] = (600, 400); SPOT["bed_bip2"] = (560, 250); SPOT["bed_bowl"] = (330, 200); SPOT["fold2"] = (1640, 330)


@insert("bed_bip", "bed_bip2", live=True)
def bed_day(c, t, k, name):
    """Bíp nhảy lên giường, nằm dài chính giữa; sau đó Cục Lạ đứng cạnh giường bảo nhích qua."""
    bedroom(c, t, False); bed(c); quilt(c, 660, body=False)
    if name == "bed_bip":
        q = min(1, max(0, (t - .3) / .7)); x, y = 1800 - 880 * q, 960 - 290 * q - 330 * sin(pi * q); land = t > 1.0; actor(c, "bip", "bip_run" if not land else "bip_happy" if t < 1.7 else "bip_sleep", x, y + (10 * sin(min(1, (t - 1) / .25) * pi) if land else 0), 400, shadow=land)
    else:
        actor(c, "bip", "bip_sleep" if t < 1.3 else "bip_look_up", 920 + 260 * E.ease(min(1, max(0, (t - 1.5) / .8))), 670, 400); actor(c, "cucla", "explain", 520, 1050, 640)


@insert("bed_bowl", live=True)
def bed_bowl(c, t, k, name):
    """Cục Lạ để đồ cạnh gối; bát nằm sát mép, tay bác Tín đẩy vào trong."""
    back(c, "#C9B594", "#B5A07F"); [stroke(c, [(x, 0), (x, 420)], rgb("#AD9A7B"), 5) for x in range(60, 1960, 170)]; fill(c, [(-20, 420), (1560, 420), (1560, 1100), (-20, 1100)], rgb("#4F7F95"), 12); fill(c, [(-20, 420), (520, 420), (460, 640), (-20, 680)], rgb("#FFF9EC"), 11); stroke(c, [(1500, 430), (1500, 1100)], rgb("#8FB0BC"), 8); [cap(c, 600 + i * 120, 560 + (i % 2) * 40, list(CAP.values())[i], .1 * i, .8) for i in range(3)]
    q = E.ease(min(1, max(0, (t - 2.2) / 1.0))); x = 1480 - 430 * q; wob = .05 * sin(t * 7) * (t < 2.2); c.save(); c.translate(x, 790); c.rotate(wob); bowl(c, 0, -60, 190, "#4F7F95", food=False, spoon=0); oval(c, 0, -58, 160, 36, rgb("#D8C9A8"), 5); c.restore(); hand(c, [(2020 + 40 * (1 - q), 1150), (x + 470 + 320 * (t < 1.5), 960), (x + 215 + 420 * (1 - E.ease(min(1, max(0, (t - 1.3) / .9)))), 812)], TIN, ORANGE, 1.15)


from longform import inserts_b  # noqa: E402,F401  kho cận cảnh 2, tự ghi vào REG
from longform import inserts_c  # noqa: E402,F401  kho cận cảnh 3
from longform import inserts_d  # noqa: E402,F401  kho cận cảnh 4
