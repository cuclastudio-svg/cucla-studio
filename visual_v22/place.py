"""Bản đồ mở cảnh: cho người xem biết đang ở đâu, rồi trôi thẳng vào cảnh. Tinh tế, không lạm dụng.

plan(scenes) tự quyết mỗi cảnh: "map" (bản đồ ~2,6 giây), "tag" (dòng chữ nhỏ góc dưới 2 giây) hoặc None.
  - bản đồ chỉ khi tới một nơi LẦN ĐẦU trong tập, tối đa 3 lần/tập; cảnh đầu tập luôn có;
  - quay lại nơi cũ hoặc đổi buổi: chỉ dòng chữ nhỏ; vẫn ở chỗ cũ, cùng buổi: không hiện gì.
Mỗi cảnh khai "place" (id trong PLACES) và "when" (day | dusk | night), tùy chọn "note" ("Sáng hôm sau").
"""
from math import cos, pi, sin
from pathlib import Path
import random, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "studio/v8")) if p not in sys.path]
import cairocffi as ca  # noqa: E402
from visual_v22 import engine as E, world  # noqa: E402

# x → đông, z → bắc (biển ở phía bắc). Thuyền cạn nằm sau mũi đá nên đứng ở bến không thấy.
PLACES = {"station": ("Trạm radio của bác Tín", (1620, 0, -170)), "lighthouse": ("Hải đăng", (2560, 46, 1420)), "cellar": ("Hầm dưới hải đăng", (2560, 46, 1420)),
          "pier": ("Bến cá", (230, 0, 40)), "shore": ("Bãi đá Cửa Vọng", (1150, 0, 110)), "shoal": ("Bãi cạn sau mũi đá", (-1620, 0, 300)), "observatory": ("Đài quan sát", (-760, 330, -1000)),
          "village": ("Đường làng", (420, 0, -900)), "buoy": ("Phao chuông", (1500, -20, 1500))}
WHEN = {"day": "Ban ngày", "dusk": "Chiều xuống", "night": "Ban đêm"}
SECONDS, MAX_MAPS = 2.6, 3
TALL = {"lighthouse": 640, "cellar": 120, "observatory": 200, "station": 220, "village": 190, "buoy": 120}
LAND = [(-9000, -200), (-3200, -120), (-2400, 120), (-1800, 190), (-1480, 260), (-1250, 640), (-980, 700), (-820, 420), (-700, 130), (-250, 30), (500, 70), (1050, 30), (1500, 120), (1950, 250), (2230, 330), (2480, 290), (2900, 120), (3750, 60), (5200, -160), (12000, -300)]
ISLET = [(2250, 1330), (2330, 1530), (2520, 1640), (2740, 1610), (2880, 1460), (2850, 1290), (2680, 1200), (2430, 1210)]
BAR = [(2290, 300), (2330, 620), (2420, 900), (2500, 1230)]        # đường cát ra đảo, chỉ lộ khi triều rút


def village(p, when="day", tide=1.0):
    """Toàn cảnh Cửa Vọng nhìn từ trên cao, cùng nét mực với các bối cảnh. tide: 1 = nước cao, đảo hải đăng tách hẳn; 0 = cạn, lộ dải cát."""
    c, cam = p.c, p.cam; R = random.Random(11); far = 30000
    p.poly([(-far, -30, -2000), (far, -30, -2000), (far, -30, far), (-far, -30, far)], "#5E9DAE", 0)
    p.disc(lambda a, b: (a, -29, b), 900, 3300, 1100, "#3B7389", 0, 420); p.disc(lambda a, b: (a, -28, b), 900, 3300, 700, "#2C5C73", 0, 240)
    for i in range(60):
        x, z, w = (R.random() - .5) * 8000 + 800, 500 + R.random() ** 1.5 * 4200, 60 + R.random() * 170; p.line([(x, -27, z), (x + w / 2, -27, z + 22), (x + w, -27, z)], "#DCEBEA" if i % 3 else "#417F93", 5)
    foam = [(x, -26, z + 46) for x, z in LAND]; p.line(foam, "#EAF3EF", 16)
    p.poly([(x, 0, z) for x, z in LAND] + [(12000, 0, -9000), (-9000, 0, -9000)], "#D3C09A", 9)
    p.poly([(x, 1, z - 120 - 60 * sin(x * .004)) for x, z in LAND] + [(12000, 1, -9000), (-9000, 1, -9000)], "#93A873", 5)
    for _ in range(26):
        x, z = R.random() * 5600 - 2400, -R.random() * 2600 - 300; p.disc(lambda a, b: (a, 2, b), x, z, 120 + R.random() * 200, "#859A66", 0, 60 + R.random() * 60)
    road = lambda q: (p.line([(x, 3, z) for x, z in q], "#5C5344", 34), p.line([(x, 3, z) for x, z in q], "#DCC9A0", 26))
    road([(-2000, -820), (-1250, -700), (-400, -720), (420, -760), (1100, -520), (1620, -330), (2100, 40), (2350, 330)]); road([(420, -760), (260, -300), (230, 20)]); road([(-1250, -700), (-1050, -880)])
    # đảo hải đăng và dải cát
    w = (1 - tide) * 78; side = lambda d, y: [(x - d, y, z) for x, z in BAR] + [(x + d, y, z) for x, z in reversed(BAR)]
    p.poly(side(120, -25), "#7DB5C0", 0)
    if w > 3:
        p.poly(side(w + 14, -24), "#EAF3EF", 0); p.poly(side(w, -22), "#D9C79C", 5 if w > 30 else 0)
    grow = lambda k, y: [(2560 + (x - 2560) * k, y, 1420 + (z - 1420) * k) for x, z in ISLET]
    p.poly(grow(1.16, -25), "#EAF3EF", 0); n = len(ISLET)
    for i in sorted(range(n), key=lambda i: -cam.view((ISLET[i][0], 0, ISLET[i][1]))[2]):
        a, b = ISLET[i], ISLET[(i + 1) % n]; p.poly([(a[0], -24, a[1]), (b[0], -24, b[1]), (2560 + (b[0] - 2560) * .9, 46, 1420 + (b[1] - 1420) * .9), (2560 + (a[0] - 2560) * .9, 46, 1420 + (a[1] - 1420) * .9)], "#857C77", 6, .86 + .05 * (i % 4))
    p.poly(grow(.9, 46), "#A39A93", 6); p.disc(lambda a, b: (a, 47, b), 2570, 1420, 150, "#B3AAA2", 0, 100)
    O = []; add = lambda x, z, fn: O.append((cam.view((x, 60, z))[2], fn))
    lamp = []
    def house(x, z, w, d, h, wall, roof, y=0):
        def fn():
            p.box(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, wall, 5); e = 18; a, b, t = y + h, y + h + w * .42, z - d / 2 - e; k = z + d / 2 + e
            p.poly([(x - w / 2 - e, a, k), (x, b, k), (x, b, t), (x - w / 2 - e, a, t)], roof, 5, .86); p.poly([(x + w / 2 + e, a, k), (x, b, k), (x, b, t), (x + w / 2 + e, a, t)], roof, 5, 1.06); p.poly([(x - w / 2, a, z - d / 2 - 1), (x, b - 8, z - d / 2 - 1), (x + w / 2, a, z - d / 2 - 1)], wall, 4)
            q = lambda u, v: (x + u, y + v, z - d / 2 - 2); p.poly([q(-14, 0), (x + 14, y, z - d / 2 - 2), q(14, h * .62), q(-14, h * .62)], "#6E4A3A", 4)
            for u in (-w * .32, w * .32):
                p.poly([q(u - 13, h * .38), q(u + 13, h * .38), q(u + 13, h * .74), q(u - 13, h * .74)], "#FFD873" if when == "night" else "#BFD7DF", 3)
            lamp.append((x, y + h * .5, z - d / 2))
        add(x, z - d / 2, fn)
    def tree(x, z, k=1.0):
        def fn():
            p.line([(x, 0, z), (x, 60 * k, z)], "#6E4A3A", 12); p.card((x, 45 * k, z), [(a * k, b * k) for a, b in ((-46, 0), (-56, 40), (-30, 84), (10, 98), (46, 70), (52, 26), (34, 0))], "#6F8F5A", 5); p.card((x, 45 * k, z), [(a * k, b * k) for a, b in ((-40, 34), (-26, 76), (8, 88), (0, 46))], "#8CAB6E", 0)
        add(x, z, fn)
    def boat(x, z, col, k=1.0):
        add(x, z, lambda: (p.card((x, -26, z), [(-62 * k, 26 * k), (-44 * k, 0), (44 * k, 0), (70 * k, 30 * k)], col, 5), p.card((x, -26, z), [(-30 * k, 27 * k), (-30 * k, 54 * k), (10 * k, 54 * k), (10 * k, 28 * k)], "#F0EADF", 4)))
    # bến cá: sạp, cầu gỗ, cọc cầu cũ
    for x, col in ((20, "#D9694A"), (150, "#4F7F95"), (330, "#E3B04B"), (460, "#5F8063")):
        def stall(x=x, col=col):
            for u in (-46, 46):
                p.line([(x + u, 0, -60), (x + u, 80, -60)], None, 5)
            p.box(x - 46, x + 46, 0, 34, -60, -10, "#B08B62", 4); p.poly([(x - 60, 78, -82), (x + 60, 78, -82), (x + 52, 112, 14), (x - 52, 112, 14)], col, 5)
        add(x, -60, stall)
    def pier():
        for z in range(80, 520, 80):
            for x in (200, 290):
                p.line([(x, -30, z), (x, 12, z)], "#5C4A3E", 10)
        p.poly([(190, 12, 30), (300, 12, 30), (300, 12, 520), (190, 12, 520)], "#B08B62", 6)
        for z in range(70, 520, 40):
            p.line([(190, 13, z), (300, 13, z)], "#7A5C3E", 3)
    add(245, 60, pier)
    for i in range(5):
        add(560 + (i % 2) * 60, 120 + i * 70, lambda i=i: p.line([(560 + (i % 2) * 60, -30, 120 + i * 70), (566 + (i % 2) * 60, 28 - i * 3, 120 + i * 70)], "#5C4A3E", 14))
    boat(60, 330, "#D9694A"); boat(430, 420, "#4F7F95", .9); boat(-230, 260, "#5F8063", .8)
    # làng
    for x, z, w, wall, roof in ((60, -980, 150, "#EDE0C4", "#B5674E"), (300, -1080, 130, "#DCE4DF", "#5E7F8E"), (640, -1000, 160, "#EDE0C4", "#C98B5E"), (900, -820, 130, "#E6D3C0", "#8F6A57"), (-260, -1020, 140, "#DCE4DF", "#B5674E"), (170, -560, 120, "#EDE0C4", "#5E7F8E"), (680, -560, 130, "#E6D3C0", "#B5674E"), (1050, -900, 120, "#DCE4DF", "#C98B5E")):
        house(x, z, w, w * .8, 84, wall, roof)
    house(1620, -170, 230, 170, 120, "#93A4AB", "#C9553C"); add(1760, -120, lambda: (p.line([(1770, 0, -110), (1770, 330, -110)], None, 7), p.line([(1735, 240, -110), (1805, 240, -110)], None, 5), p.line([(1745, 290, -110), (1795, 290, -110)], None, 5)))
    # bãi đá + mũi đá + thuyền cạn
    def rock(x, z, k, y=0):
        add(x, z, lambda: (p.card((x, y, z), [(a * k, b * k) for a, b in ((-95, 0), (-80, 48), (-28, 86), (40, 74), (86, 36), (98, 0))], "#857C77", 5), p.card((x, y, z), [(a * k, b * k) for a, b in ((-80, 48), (-28, 86), (40, 74), (4, 44))], "#A39A93", 3)))
    for q in ((1010, 60, .7), (1180, 20, .9), (1320, 90, .6), (1100, 180, .5, -26), (1400, 260, .6, -26), (-1200, 470, 1.6), (-1040, 560, 1.5), (-930, 380, 1.3), (-1150, 690, 1.0, -20), (3080, 1500, .8, -26), (2150, 1500, .7, -26), (3010, 1260, .5, -26)):
        rock(*q)
    add(-1620, 250, lambda: (p.card((-1620, 0, 250), [(-100, 44), (-66, -4), (70, 4), (104, 62), (30, 36)], "#7A5C3E", 6), p.card((-1620, 0, 250), [(-30, 22), (-14, 8), (6, 14), (-6, 30)], "#C9B48D", 3)))
    # đồi và đài quan sát
    def hill():
        for k, y, col in ((1.0, 0, "#7F9560"), (.74, 120, "#8CA36B"), (.5, 230, "#9AB078")):
            ring = [(-760 + 620 * k * cos(i * pi / 10), -1000 + 420 * k * sin(i * pi / 10)) for i in range(20)]; up = [(-760 + 620 * (k - .2) * cos(i * pi / 10), -1000 + 420 * (k - .2) * sin(i * pi / 10)) for i in range(20)]
            for i in sorted(range(20), key=lambda i: -cam.view((ring[i][0], y, ring[i][1]))[2]):
                a, b, u, w = ring[i], ring[(i + 1) % 20], up[i], up[(i + 1) % 20]; p.poly([(a[0], y, a[1]), (b[0], y, b[1]), (w[0], y + 120 if k > .5 else 330, w[1]), (u[0], y + 120 if k > .5 else 330, u[1])], col, 0, .88 + .012 * abs(i - 10))
            p.line([(x, y, z) for x, z in ring + ring[:1]], "#5F7548", 4)
        p.disc(lambda a, b: (a, 330, b), -760, -1000, 190, "#A9BE86", 5, 126); o = (-760, 330, -1000)
        p.card(o, [(-84, -4), (-84, 90), (84, 90), (84, -4)], "#E9E2D2", 6); p.card(o, [(84 * cos(i * pi / 10), 90 + 80 * sin(i * pi / 10)) for i in range(11)], "#6E8FA0", 6); p.card(o, [(-12, 108), (-12, 166), (16, 164), (16, 106)], "#26313D", 4); p.card(o, [(-18, -4), (-18, 48), (14, 48), (14, -4)], "#6E4A3A", 4); p.card(o, [(36, 34), (36, 66), (64, 66), (64, 34)], "#FFD873", 4)
    add(-760, -1000, hill)
    for q in ((-1500, -1300), (-300, -1500), (1300, -1250, 1.1), (1480, -700), (-500, -420, .9), (900, -330, .8), (2050, -420, 1.1), (2500, -560), (1950, -820, .9), (-1900, -500, 1.1), (3000, -300), (2900, 330, .0)):
        if len(q) < 3 or q[2]:
            tree(*q)
    def tower():
        o = (2560, 46, 1420); p.box(2670, 2780, 46, 112, 1370, 1460, "#EDE0C4", 5)
        for y0, y1, col in ((0, 130, "#F0EADF"), (130, 260, "#C9553C"), (260, 390, "#F0EADF"), (390, 500, "#C9553C")):
            w0, w1 = 78 - y0 * .055, 78 - y1 * .055; p.card(o, [(-w0, y0), (-w1, y1), (w1, y1), (w0, y0)], col, 6); p.card(o, [(w0 * .35, y0), (w1 * .35, y1), (w1, y1), (w0, y0)], col, 0, .84)
        p.card(o, [(-64, 500), (-64, 514), (64, 514), (64, 500)], "#37434C", 5); p.card(o, [(-36, 514), (-36, 566), (36, 566), (36, 514)], "#FFE27A", 5); p.card(o, [(-48, 566), (0, 612), (48, 566)], "#C9553C", 6); p.card(o, [(-16, 0), (-16, 48), (16, 48), (16, 0)], "#5B4A3E", 5)
    add(2560, 1400, tower)
    add(1500, 1500, lambda: (p.card((1500, -28, 1500), [(-44, 0), (-34, 26), (34, 26), (44, 0)], "#C9553C", 5), p.card((1500, -28, 1500), [(-22, 26), (-8, 92), (8, 92), (22, 26)], "#E3B04B", 5), p.card((1500, -28, 1500), [(-10, 92), (0, 110), (10, 92)], "#C9553C", 4)))
    for _, fn in sorted(O, key=lambda o: -o[0]):
        fn()
    for x, y, z, k in ((-1700, 900, 2500, 1.0), (3600, 1000, 2800, 1.3)):
        p.card((x, y, z), [(a * 420 * k, b * 420 * k) for a, b in ((-.6, 0), (-.5, .16), (-.28, .18), (-.16, .34), (.08, .36), (.2, .2), (.42, .2), (.6, 0))], "#F2EEE2", 5)
    if when != "day":
        c.set_source_rgba(*((.05, .09, .26, .52) if when == "night" else (.95, .50, .30, .15))); c.paint()
        def glow(q, r, a):
            x, y, u = cam.at(q); g = ca.RadialGradient(x, y, 0, x, y, r * u); g.add_color_stop_rgba(0, 1, .84, .42, a); g.add_color_stop_rgba(1, 1, .84, .42, 0); c.set_source(g); c.arc(x, y, r * u, 0, 2 * pi); c.fill()
        if when == "night":
            x, y, u = cam.at((2560, 586, 1420)); c.set_source_rgba(1, .9, .56, .26); c.move_to(x, y); c.line_to(x - 2600 * u, y - 560 * u); c.line_to(x - 2600 * u, y - 60 * u); c.close_path(); c.fill()
            for q in lamp:
                glow(q, 150, .5)
        glow((2560, 586, 1420), 260, .85); glow((-700, 390, -1000), 120, .6)


def camera(target, zoom, fmt):
    W, H = (1920, 1080) if fmt == "long" else (1080, 1920); x, y, z = target; k = zoom
    cam = world.Cam((x - 260 * k, 1650 * k + y, z - 2150 * k), (x, y, z)); cam.F = (1.12 * W if fmt == "long" else 1.5 * W); cam.cx, cam.cy = W / 2, H * (.56 if fmt == "long" else .54); cam.near = 60; return cam, W, H


def plate_text(c, name, note, x, y, k=1.0, small=False):
    """Nhãn nơi chốn: một tấm kem viền mực, vạch vàng bên trái. small = dòng chữ góc dưới."""
    import ink
    s, t = (34, 22) if small else (52, 30); w = max(ink.mask(name, s, "black")[1], ink.mask(note, t, "inter")[1] if note else 0) + 64; h = s * 1.5 + (t * 1.5 if note else 0) + 14
    c.save(); c.translate(x, y); c.push_group()
    E.fill(c, [(3, 3), (w - 3, 3), (w - 3, h - 3), (3, h - 3)], (1, .985, .94), 0 if small else 6); E.fill(c, [(3, 3), (17, 3), (17, h - 3), (3, h - 3)], E.rgb("#FFC400"), 0 if small else 5)
    ink.label(c, name, 36, 10 + s * .72, s, "0B0E16", "black", w, "l")
    if note:
        ink.label(c, note, 36, 10 + s * 1.5 + t * .52, t, "4A5560", "inter", w, "l")
    c.pop_group_to_source(); c.paint_with_alpha(.94 * E.ease(min(1, max(0, k)))); c.restore(); return w, h


def note_of(v):
    return v.get("note") or WHEN.get(v.get("when", "day"), "")


def frame(v, sec, fmt="long", prev=None):
    """Một khung bản đồ. 0–1,2 s: máy hạ từ toàn cảnh xuống nơi đến (chấm đường đi nếu có nơi trước); ghim rơi, tên hiện; giữ yên tới hết."""
    name, q = PLACES[v["place"]]; tall = TALL.get(v["place"], 120); k = E.ease(min(1, max(0, sec / 1.25))); wide = (950, 0, 250); ebb = "triều rút" in str(v.get("note") or ""); goal = (2380, 40, 1000) if ebb else (q[0], q[1] + tall * .55, q[2]); t = tuple(a + (b - a) * k for a, b in zip(wide, goal)); near = 1.5 if ebb else 1.28 if tall > 500 else 1.08; cam, W, H = camera(t, 1.8 + (near - 1.8) * k, fmt)
    s = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(s); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgb(*E.rgb("#BFD3D6")); c.paint(); hy = cam.horizon()
    if hy > 0:
        g = ca.LinearGradient(0, 0, 0, hy); g.add_color_stop_rgb(0, *E.rgb("#8FB6CC")); g.add_color_stop_rgb(1, *E.rgb("#E6E0CF")); c.set_source(g); c.rectangle(0, 0, W, hy + 2); c.fill()
    village(world.Pen(c, cam, W, H), v.get("when", "day"), 1 - E.ease(min(1, max(0, (sec - .35) / 1.3))) if "triều rút" in str(v.get("note") or "") else 1.0)
    if prev in PLACES and PLACES[prev][1] != q:                 # chấm đi từ nơi trước tới nơi này
        a = PLACES[prev][1]; n = 22
        for i in range(1, int(n * min(1, sec / 1.1))):
            f = i / n; x, y, u = cam.at((a[0] + (q[0] - a[0]) * f, max(a[1], q[1]) * f + 12, a[2] + (q[2] - a[2]) * f - 160 * sin(pi * f))); c.arc(x, y, max(4, 15 * u), 0, 2 * pi); c.set_source_rgb(*E.rgb("#FFC400")); c.fill_preserve(); c.set_source_rgb(*world.INK); c.set_line_width(3); c.stroke()
    x, y, u = cam.at((q[0], q[1] + tall, q[2])); d = min(1, max(0, (sec - .95) / .28))
    if d > 0:
        y -= (1 - E.ease(d)) * 160; r = 34; c.new_path(); c.arc(x, y - 74, r, pi * .86, pi * 2.14); c.line_to(x, y - 8); c.close_path(); c.set_source_rgba(*E.rgb("#FFC400"), d); c.fill_preserve(); c.set_source_rgba(*world.INK, d); c.set_line_width(6); c.stroke(); c.arc(x, y - 74, 12, 0, 2 * pi); c.fill()
    if sec > 1.2:
        import ink
        w = ink.mask(name, 52, "black")[1] + 64; right = x + 70 + w < W - 50; plate_text(c, name, note_of(v), x + 62 if right else max(40, min(W - w - 40, x - w / 2)), y - 126 if right else y + 24, (sec - 1.2) / .3)
    return s, (x, y - 40)


SIGHTS = [("lighthouse", 660, -1), ("station", 250, -1), ("pier", 130, -1), ("village", 200, 1), ("observatory", 210, 1)]


def overview(sec, goal=None, fmt="long", when="day", total=6.5):
    """Bản đồ toàn cảnh Cửa Vọng: các địa danh lần lượt hiện tên, rồi máy hạ xuống nơi mở màn (goal). Dùng một lần ở đầu tập."""
    import ink
    q = PLACES[goal][1] if goal else (950, 0, 250); k = E.ease(min(1, max(0, (sec - (total - 2.4)) / 1.5))) if goal else 0; wide = (880, 0, 120); t = tuple(a + (b - a) * k for a, b in zip(wide, (q[0], q[1] + 60, q[2])))
    cam, W, H = camera(t, 2.15 - .05 * sec * (1 - k) + (1.08 - 2.15) * k, fmt); s = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(s); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgb(*E.rgb("#BFD3D6")); c.paint(); hy = cam.horizon()
    if hy > 0:
        g = ca.LinearGradient(0, 0, 0, hy); g.add_color_stop_rgb(0, *E.rgb("#8FB6CC")); g.add_color_stop_rgb(1, *E.rgb("#E6E0CF")); c.set_source(g); c.rectangle(0, 0, W, hy + 2); c.fill()
    village(world.Pen(c, cam, W, H), when)
    if k < 1:
        for i, (pid, tall, side) in enumerate(SIGHTS):
            d = min(1, max(0, (sec - .5 - i * .42) / .3)) * (1 - min(1, k * 2.5))
            if d <= 0:
                continue
            name, p = PLACES[pid]; x, y, u = cam.at((p[0], p[1] + tall, p[2])); s_ = 34; w = ink.mask(name, s_, "black")[1] + 40; x0 = max(30, min(W - w - 30, x - w / 2)); y0 = max(30, y - 74) - (1 - E.ease(d)) * 14
            c.push_group(); E.fill(c, [(x0, y0), (x0 + w, y0), (x0 + w, y0 + 54), (x + 12, y0 + 54), (x, y0 + 70), (x - 12, y0 + 54), (x0, y0 + 54)], (1, .985, .94), 5); ink.label(c, name, x0 + w / 2, y0 + 27, s_, "0B0E16", "black", w, "m"); c.pop_group_to_source(); c.paint_with_alpha(d)
    x, y, u = cam.at((q[0], q[1] + 120, q[2])); d = min(1, max(0, (sec - (total - .95)) / .28)) if goal else 0
    if d > 0:
        y -= (1 - E.ease(d)) * 160; pin(c, x, y, d); name = PLACES[goal][0]; plate_text(c, name, None, x + 62, y - 106, (sec - (total - .72)) / .3) if sec > total - .72 else None
    return s, (x, y - 40)


def pin(c, x, y, d=1):
    c.new_path(); c.arc(x, y - 74, 34, pi * .86, pi * 2.14); c.line_to(x, y - 8); c.close_path(); c.set_source_rgba(*E.rgb("#FFC400"), d); c.fill_preserve(); c.set_source_rgba(*world.INK, d); c.set_line_width(6); c.stroke(); c.arc(x, y - 74, 12, 0, 2 * pi); c.fill()


def into(a, b, at, k):
    """Bản đồ a mở vòng tròn từ chiếc ghim ra cảnh b, k: 0..1 (0,35 giây)."""
    W, H = a.get_width(), a.get_height(); c = ca.Context(a); r = E.ease(k) * (W * W + H * H) ** .5; c.arc(*at, r, 0, 2 * pi); c.save(); c.clip_preserve(); c.set_source_surface(b, 0, 0); c.paint(); c.restore()
    if k < 1:
        c.set_source_rgb(*world.INK); c.set_line_width(10); c.stroke()
    return a


def tag(surface, v, sec, fmt="long"):
    """Dòng chữ nhỏ góc dưới trái trong 2 giây đầu cảnh."""
    if 0 <= sec < 2.2:
        c = ca.Context(surface); k = min(1, sec / .3); c.push_group(); plate_text(c, PLACES[v["place"]][0], note_of(v), 60, surface.get_height() - (140 if fmt == "long" else 470), k, True); c.pop_group_to_source(); c.paint_with_alpha(min(1, (2.2 - sec) / .3))
    return surface


def plan(scenes):
    """["map" | "tag" | None] cho từng cảnh của một tập."""
    out, seen, last, count = [], set(), None, 0
    for i, v in enumerate(scenes):
        E.require(v.get("place") in PLACES, f"cảnh {i + 1}: chưa khai nơi chốn hợp lệ ({v.get('place')})"); now = (v["place"], v.get("when", "day")); kind = None
        if last is None or (v["place"] not in seen and count < MAX_MAPS):
            kind, count = "map", count + 1
        elif now != last:
            kind = "tag"
        out.append(kind); seen.add(v["place"]); last = now
    return out

