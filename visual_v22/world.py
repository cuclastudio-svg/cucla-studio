"""Bối cảnh 3D nét mực V2.2: dựng MỘT lần, đặt máy quay ở đâu cũng được (cao, thấp, chéo, qua vai, ngược phía).

Đơn vị = đơn vị nhân vật (2,11/cm; người ~330). x phải, y lên, z ra xa. Thêm bối cảnh: viết một hàm nhận Pen và
trả danh sách vật [(độ sâu, hàm vẽ)], rồi ghi vào SETS.
"""
from math import cos, pi, sin
import random
import cairocffi as ca

INK = (11 / 255, 14 / 255, 22 / 255)


def rgb(h, k=1.0):
    v = [int(h[i:i + 2], 16) / 255 * k for i in (1, 3, 5)]
    return tuple(min(1, x) for x in v)


def norm(v):
    l = sum(x * x for x in v) ** .5 or 1
    return tuple(x / l for x in v)


class Cam:
    near = 30

    def __init__(s, pos, look):
        s.pos = pos; s.f = norm(tuple(b - a for a, b in zip(pos, look))); s.r = norm((s.f[2], 0, -s.f[0])); f, r = s.f, s.r
        s.u = (f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]); s.F, s.cx, s.cy = 1, 0, 0

    def view(s, p):
        d = tuple(a - b for a, b in zip(p, s.pos)); return tuple(sum(a * b for a, b in zip(d, e)) for e in (s.r, s.u, s.f))

    def raw(s, p):
        X, Y, Z = s.view(p); Z = max(Z, 1); return X / Z, -Y / Z, Z

    def at(s, p):
        x, y, z = s.raw(p); return s.cx + s.F * x, s.cy + s.F * y, s.F / z      # x, y, px mỗi đơn vị

    def horizon(s):
        g = norm((s.f[0], 0, s.f[2])); return s.at(tuple(a + 1e7 * b for a, b in zip(s.pos, g)))[1]


class Pen:
    def __init__(s, c, cam, W, H):
        s.c, s.cam, s.W, s.H = c, cam, W, H

    def poly(s, pts, col, w=6, k=1.0, close=True):
        """Đa giác 3D, cắt theo mặt gần của máy quay."""
        V = [s.cam.view(p) for p in pts]; n, out = s.cam.near, []
        for i in range(len(V) if close else len(V) - 1):
            a, b = V[i], V[(i + 1) % len(V)]
            if a[2] >= n:
                out.append(a)
            if (a[2] >= n) != (b[2] >= n):
                t = (n - a[2]) / (b[2] - a[2]); out.append(tuple(x + (y - x) * t for x, y in zip(a, b)))
        if not close and V[-1][2] >= n:
            out.append(V[-1])
        if len(out) < 2:
            return None
        P = [(s.cam.cx + s.cam.F * x / z, s.cam.cy - s.cam.F * y / z) for x, y, z in out]; c = s.c
        c.new_path(); [c.line_to(*p) for p in P]
        if close:
            c.close_path()
        if col and close:
            c.set_source_rgb(*rgb(col, k)); c.fill_preserve()
        if w:
            near = s.cam.F / (sum(q[2] for q in out) / len(out)); c.set_source_rgb(*(INK if close or not col else rgb(col, k))); c.set_line_width(max(2, w * min(1.5, max(.45, near)))); c.stroke()
        c.new_path(); return P

    def line(s, pts, col=None, w=4):
        s.poly(pts, col, w, close=False)

    def box(s, x0, x1, y0, y1, z0, z1, col, w=6, shade=(1.12, .80, 1.0)):
        x, y, z = s.cam.pos; T, X, Z = shade
        if y > y1: s.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], col, w, T)
        if y < y0: s.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], col, w, .6)
        if x < x0: s.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], col, w, X)
        if x > x1: s.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], col, w, X)
        if z < z0: s.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], col, w, Z)
        if z > z1: s.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], col, w, Z)

    def disc(s, f, cx, cy, r, col, w=5, ry=None):
        s.poly([f(cx + r * cos(i * pi / 12), cy + (ry or r) * sin(i * pi / 12)) for i in range(24)], col, w)

    def card(s, o, pts, col, w=5, k=1.0):
        """Hình phẳng luôn quay về máy, gốc chân tại o (đá, mây, hải đăng xa)."""
        x, y, u = s.cam.at(o)
        if s.cam.view(o)[2] < s.cam.near:
            return
        c = s.c; c.new_path(); [c.line_to(x + a * u, y - b * u) for a, b in pts]; c.close_path(); c.set_source_rgb(*rgb(col, k)); c.fill_preserve()
        if w:
            c.set_source_rgb(*INK); c.set_line_width(max(2.2, w * min(1.5, max(.45, u)))); c.stroke()
        c.new_path()


def station(p):
    """Trạm của bác Tín: phòng 8×6 m có đủ bốn vách, máy quay ở ngoài vách nào thì vách đó tự mở."""
    W, D, H = 1700, 1300, 640; cx, cy, cz = p.cam.pos; O = []
    p.poly([(-4000, 0, -5000), (W + 4000, 0, -5000), (W + 4000, 0, D), (-4000, 0, D)], '#8B7361', 0)
    for i in range(-30, 48):
        p.line([(i * 100, 0, -5000), (i * 100, 0, D)], '#6B5646', 3)
    rnd = random.Random(3)
    for i in range(-20, 40):
        z = rnd.random() * D * 2 - D; p.line([(i * 100, 0, z), (i * 100 + 100, 0, z)], '#6B5646', 3)
    p.disc(lambda a, b: (a, 1, b), 850, 640, 430, '#9C5B45', 5, 300); p.disc(lambda a, b: (a, 1, b), 850, 640, 350, '#C98B5E', 4, 235)
    back, left, right, front = cz < D, cx > 0, cx < W, cz > 0
    if cy < H:
        p.poly([(0, H, -5000), (W, H, -5000), (W, H, D), (0, H, D)], '#5F6B73', 6)
        for z in range(-840, D, 260):
            p.poly([(0, H - 1, z), (W, H - 1, z), (W, H - 1, z + 50), (0, H - 1, z + 50)], '#7A5C3E', 5)
    def wall(f, L, col, k):
        p.poly([f(0, 0), f(L, 0), f(L, H), f(0, H)], col, 7, k)
        for a in range(130, int(L), 130):
            p.line([f(a, 0), f(a, H)], '#6F8089', 3)
        p.poly([f(0, 0), f(L, 0), f(L, 34), f(0, 34)], '#7A5C3E', 5, k)
    def window(f, a, b, y0, y1):
        q = lambda *r: [f(a + (b - a) * u, y0 + (y1 - y0) * v) for u, v in r]
        p.poly(q((0, 0), (1, 0), (1, 1), (0, 1)), '#C3DAE2', 9); p.poly(q((0, 0), (1, 0), (1, .46), (0, .46)), '#5F92A3', 3)
        p.poly(q((.68, .45), (.73, .53), (.80, .57), (.90, .57), (.95, .52), (.98, .45)), '#7F8A86', 4); p.poly(q((.80, .56), (.82, .90), (.87, .90), (.89, .56)), '#F0EADF', 4); p.poly(q((.82, .80), (.825, .9), (.865, .9), (.87, .80)), '#C9553C', 3)
        p.line(q((.5, 0), (.5, 1)), None, 7); p.line(q((0, .5), (1, .5)), None, 7); p.poly([f(a - 16, y0 - 18), f(b + 16, y0 - 18), f(b + 16, y0), f(a - 16, y0)], '#A5804F', 5)
    if back:
        f = lambda a, b: (a, b, D); wall(f, W, '#93A4AB', 1.0); window(f, 330, 720, 250, 500)
        for x, r in ((1000, 34), (1090, 27), (1180, 36)):
            p.disc(f, x, 505, r, '#EDE6D8', 5); p.line([f(x, 505), f(x, 505 + r * .6)], None, 4); p.line([f(x, 505), f(x + r * .5, 505)], None, 4)
        p.poly([f(1290, 400), f(1500, 400), f(1500, 540), f(1290, 540)], '#E8D8B4', 6); p.line([f(1310, 430), f(1370, 500), f(1420, 450), f(1480, 515)], '#B5674E', 5)
        # đồ đạc thêm (18/12/2026): áo mưa treo móc, lịch tờ, phao cứu sinh, kệ sổ nhỏ
        p.disc(f, 170, 560, 10, '#5B4A3E', 4)
        for r, col in ((78, '#B08A5A'), (60, '#C9A06C'), (42, '#B08A5A')):
            p.disc(f, 170, 470, r, col, 5)
        p.disc(f, 170, 470, 24, '#84959D', 4); p.line([f(170, 560), f(170, 548)], None, 5)
        p.poly([f(775, 380), f(935, 380), f(935, 560), f(775, 560)], '#F6F1E6', 6); p.poly([f(775, 520), f(935, 520), f(935, 560), f(775, 560)], '#C9553C', 5)
        for i in range(4):
            for j in range(4):
                p.poly([f(795 + i * 36, 400 + j * 28), f(815 + i * 36, 400 + j * 28), f(815 + i * 36, 414 + j * 28), f(795 + i * 36, 414 + j * 28)], '#B9B0A0' if (i + j) % 5 else '#C9553C', 0)
        for k_, (r, col) in enumerate(((70, '#E8E2D6'), (44, '#84959D'))):
            p.disc(f, 1600, 470, r, col, 7 - 2 * k_)
        for a in (0, 1.57, 3.14, 4.71):
            p.poly([f(1600 + 46 * cos(a - .28), 470 + 46 * sin(a - .28)), f(1600 + 70 * cos(a - .28), 470 + 70 * sin(a - .28)), f(1600 + 70 * cos(a + .28), 470 + 70 * sin(a + .28)), f(1600 + 46 * cos(a + .28), 470 + 46 * sin(a + .28))], '#C9553C', 3)
        p.poly([f(1530, 250), f(1690, 250), f(1690, 262), f(1530, 262)], '#7A5C3E', 4)
        for i, col in enumerate(('#4F7F95', '#8B5A4A', '#5F8063', '#A5804F', '#6F6A8A', '#B5533C')):
            p.poly([f(1540 + i * 24, 262), f(1560 + i * 24, 262), f(1560 + i * 24, 262 + 70 + (i % 3) * 12), f(1540 + i * 24, 262 + 70 + (i % 3) * 12)], col, 4)
    if left:
        f = lambda a, b: (0, b, a); wall(f, D, '#84959D', 1.0)
        p.poly([f(300, 0), f(540, 0), f(540, 440), f(300, 440)], '#7A5136', 8); p.poly([f(330, 250), f(510, 250), f(510, 400), f(330, 400)], '#B9D4DC', 5); p.disc(f, 512, 205, 10, '#FFC400', 4)
        p.poly([f(760, 220), f(1120, 220), f(1120, 470), f(760, 470)], '#F0E4C6', 7); p.line([f(790, 260), f(880, 330), f(960, 300), f(1090, 420)], '#4C93DB', 6); p.line([f(800, 400), f(900, 430), f(1000, 380)], '#8F9D6A', 5)
    if right:
        f = lambda a, b: (W, b, a); wall(f, D, '#84959D', 1.0); window(f, 150, 430, 250, 480)
        for a, col in ((980, '#C98B5E'), (1120, '#8FA7B0')):
            p.poly([f(a, 340), f(a + 100, 340), f(a + 100, 470), f(a, 470)], '#5B4A3E', 6); p.poly([f(a + 14, 356), f(a + 86, 356), f(a + 86, 454), f(a + 14, 454)], col, 3)
    if front:
        f = lambda a, b: (a, b, 0); wall(f, W, '#8C9DA5', 1.0); window(f, 1080, 1460, 250, 490)
        p.poly([f(250, 230), f(640, 230), f(640, 480), f(250, 480)], '#C7A06C', 8)
        for a, b, col in ((280, 360, '#FFF4E2'), (400, 270, '#BFD7DF'), (410, 390, '#F6D77A'), (530, 320, '#FFF4E2')):
            p.poly([f(a, b), f(a + 84, b), f(a + 84, b + 74), f(a, b + 74)], col, 4)
    def obj(x, z, fn):
        O.append((p.cam.view((x, 60, z))[2], fn))
    def desk():
        for x in (955, 1425):
            p.box(x, x + 24, 0, 150, D - 190, D - 166, '#7A5C3E', 5)
        p.box(940, 1460, 150, 172, D - 210, D - 8, '#A5804F')
        p.box(1010, 1230, 172, 300, D - 130, D - 20, '#5B4A3E'); g = lambda a, b: (a, b, D - 131)
        if cz < D - 130:
            p.poly([g(1026, 226), g(1124, 226), g(1124, 286), g(1026, 286)], '#E8C979', 4); p.line([g(1034, 236), g(1112, 270)], None, 3)
            for x in (1156, 1198):
                p.disc(g, x, 262, 14, '#C9CED6', 4)
            for x in range(1146, 1216, 12):
                p.line([g(x, 190), g(x, 226)], None, 3)
        p.line([(1215, 300, D - 70), (1260, 440, D - 60)], None, 5); p.box(1290, 1350, 172, 226, D - 120, D - 60, '#6F7C86', 5); p.box(1385, 1420, 172, 214, D - 150, D - 115, '#D9694A', 5)
    def shelf():
        x0 = W - 130; p.box(x0, W - 6, 0, 440, 560, 900, '#8A6A4C')
        if cx < x0:
            for y in (30, 165, 300):
                p.poly([(x0 - 1, y, 578), (x0 - 1, y, 882), (x0 - 1, y + 115, 882), (x0 - 1, y + 115, 578)], '#4A382B', 4)
                z = 590; r2 = random.Random(y)
                while z < 850:
                    t = 18 + r2.random() * 16; h = 70 + r2.random() * 34; p.poly([(x0 - 2, y, z), (x0 - 2, y, z + t), (x0 - 2, y + h, z + t), (x0 - 2, y + h, z)], r2.choice(['#B5674E', '#5F8063', '#4F7F95', '#C9B48D', '#7B4FA6']), 3); z += t + (30 if r2.random() < .2 else 1)
    def sofa():
        p.box(380, 900, 0, 70, 30, 220, '#6E4A3A'); p.box(380, 900, 70, 170, 12, 60, '#C2694B'); p.box(392, 888, 70, 96, 60, 224, '#D98560'); p.box(372, 402, 0, 128, 20, 226, '#B05A3F'); p.box(878, 908, 0, 128, 20, 226, '#B05A3F')
    def crate():
        p.box(60, 220, 0, 120, 1080, 1240, '#B08B62'); p.box(84, 196, 120, 200, 1110, 1220, '#8F9D6A', 5)
    obj(1200, D - 100, desk); obj(W - 60, 730, shelf); obj(640, 110, sofa); obj(140, 1160, crate)
    return O


def shore(p, bare=False):
    """Bãi đá Cửa Vọng: một phía là biển và hải đăng, phía sau là vách đá."""
    c, cam = p.c, p.cam; hy = cam.horizon(); g = ca.LinearGradient(0, hy - 900, 0, hy)
    for t, col in ((0, '#6F9CC4'), (.6, '#A9C2D2'), (1, '#EBDCC3')):
        g.add_color_stop_rgb(t, *rgb(col))
    c.set_source(g); c.paint(); far = 60000
    for x, y, z, k in ((-9000, 7600, 26000, 5200), (5200, 9300, 26000, 4200), (15000, 6900, 26000, 5000), (-16000, 8200, -20000, 5200), (9000, 8600, -20000, 4600), (26000, 8000, 2000, 5000), (-26000, 9000, 3000, 5000)):
        p.card((x, y, z), [(a * k, b * k) for a, b in ((-.6, 0), (-.5, .16), (-.28, .18), (-.16, .34), (.08, .36), (.2, .2), (.42, .2), (.6, 0))], '#F2EEE2', 4)
    S = 1500
    p.poly([(-far, 0, S), (far, 0, S), (far, 0, far), (-far, 0, far)], '#5E93A4', 0)
    p.poly([(-far, 0, S), (far, 0, S), (far, 0, S + 900), (-far, 0, S + 900)], '#78A9B3', 0); r = random.Random(5)
    for i in range(70):
        z = S + 160 + r.random() ** 2 * 7000; x = (r.random() - .5) * (4000 + z * 1.6); w = 120 + r.random() * 420; p.line([(x, 1, z), (x + w / 2, 1, z + 40), (x + w, 1, z)], '#E9F2EF' if i % 2 else '#3F7185', 4)
    islet(p, (6200, 0, 16000), 1.0)
    e = [(x, 0, S + 70 * sin(x * .0016) + 40 * sin(x * .004)) for x in range(-9000, 9001, 300)]
    p.poly(e + [(far, 0, S), (far, 0, -6000), (-far, 0, -6000), (-far, 0, S)], '#C4B292', 0); p.line([(a, b, d + 22) for a, b, d in e], '#F2F4EE', 22); p.line(e, None, 5)
    for i in range(150):
        x, z = (r.random() - .5) * 5200, -1500 + r.random() * 2850; w = 40 + r.random() * 130; p.line([(x, 1, z), (x + w / 2, 1, z - 10), (x + w, 1, z)], '#A9987F' if i % 3 else '#E6DABF', 3.4)
    if cam.f[2] < .5:                                        # vách đá phía sau bãi
        q = random.Random(9); X = list(range(-6600, 6601, 440)); T = [620 + q.random() * 420 for _ in X]
        for a, b, t, u in zip(X, X[1:], T, T[1:]):
            p.poly([(a, 0, -1500), (b, 0, -1500), (b, u, -1640), (a, t, -1640)], '#8B8580', 6, .86 + .22 * q.random()); p.poly([(a, 0, -1430), (b, 0, -1430), (b, u * .24, -1500), (a, t * .3, -1500)], '#A19A92', 5, .9 + .14 * q.random())
            p.poly([(a, t, -1640), (b, u, -1640), (b, u + 40, -2100), (a, t + 40, -2100)], '#7C9468', 5)
    O = []
    def rock(x, z, k, flip=1):
        def fn():
            P = lambda q: [(a * k * flip, b * k) for a, b in q]
            u = cam.at((x, 0, z)); c.save(); c.translate(u[0], u[1]); c.scale(1, .16); c.arc(0, 0, 200 * k * u[2], 0, 2 * pi); c.restore(); c.set_source_rgba(.1, .12, .18, .22); c.fill()
            p.card((x, 0, z), P([(-190, -8), (-160, 90), (-60, 170), (70, 150), (170, 70), (200, -8)]), '#857C77', 7); p.card((x, 0, z), P([(-160, 90), (-60, 170), (70, 150), (10, 92), (-80, 70)]), '#A39A93', 3); p.card((x, 0, z), P([(70, 150), (170, 70), (200, -8), (90, -8), (10, 92)]), '#6A625E', 3)
        O.append((cam.view((x, 0, z))[2], fn))
    for a in (() if bare else ((-260, 1290, 1.3), (2080, 1330, 1.15, -1), (2560, 700, 1.7), (-1050, 560, 1.6, -1), (-1750, 1080, 2.0), (3350, 1180, 1.8, -1), (2780, -260, 1.2), (-1250, -420, 1.3))):
        rock(*a)
    return O


def islet(p, o, k=1.0):
    """Hải đăng trên đảo đá thấp nằm riêng ngoài nước (gốc o ở mép nước), k = cỡ."""
    q = lambda P: [(a * k, b * k) for a, b in P]
    p.card(o, q([(-3000, -20), (-2500, 40), (2700, 40), (3200, -20), (2300, -90), (-2200, -90)]), '#EAF3EF', 0)
    p.card(o, q([(-2500, -10), (-2280, 210), (-1750, 330), (-1250, 300), (-900, 470), (900, 500), (1350, 350), (1900, 380), (2350, 200), (2640, -10)]), '#857C77', 7); p.card(o, q([(-2280, 210), (-1750, 330), (-1250, 300), (-900, 470), (900, 500), (1350, 350), (700, 330), (-700, 300), (-1400, 190)]), '#A39A93', 4)
    for a, w, h in ((-3250, 230, 150), (3050, 300, 190), (2750, 160, 110)):
        p.card((o[0] + a * k, o[1], o[2]), q([(-w, -10), (-w * .7, h * .7), (-w * .1, h), (w * .6, h * .7), (w, -10)]), '#857C77', 6)
    for y0, y1, col in ((470, 1010, '#F0EADF'), (1010, 1550, '#C9553C'), (1550, 2090, '#F0EADF'), (2090, 2570, '#C9553C')):
        w0, w1 = 330 - (y0 - 470) * .05, 330 - (y1 - 470) * .05; p.card(o, q([(-w0, y0), (-w1, y1), (w1, y1), (w0, y0)]), col, 7); p.card(o, q([(w0 * .3, y0), (w1 * .3, y1), (w1, y1), (w0, y0)]), col, 0, .84)
    p.card(o, q([(-290, 2570), (-290, 2640), (290, 2640), (290, 2570)]), '#37434C', 6); p.card(o, q([(-165, 2640), (-165, 2880), (165, 2880), (165, 2640)]), '#FFE27A', 6); p.card(o, q([(-220, 2880), (0, 3110), (220, 2880)]), '#C9553C', 7); p.card(o, q([(-66, 470), (-66, 690), (66, 690), (66, 470)]), '#5B4A3E', 6); p.card(o, q([(420, 480), (420, 760), (860, 760), (860, 490)]), '#EDE0C4', 6); p.card(o, q([(380, 750), (640, 930), (900, 750)]), '#B5674E', 6)


def obj_of(cam, O):
    return lambda x, z, fn, y=60: O.append((cam.view((x, y, z))[2], fn))


def basket(p, x, z, k=1.0, fish=True):
    q = lambda a: (x, 0, z); p.card(q(0), [(-70 * k, 70 * k), (-52 * k, 0), (52 * k, 0), (70 * k, 70 * k)], "#B98B4E", 5); p.card(q(0), [(-64 * k, 48 * k), (-58 * k, 24 * k), (58 * k, 24 * k), (64 * k, 48 * k)], "#94692F", 3)
    if fish:
        for i, col in enumerate(("#8FB3C4", "#A9C6D2", "#7FA2B5")):
            p.card((x + (i - 1) * 34 * k, 0, z), [(a * k, (b + 66) * k) for a, b in ((-34, 4), (-8, 20), (20, 10), (34, 22), (32, 0), (20, 4), (-8, -6))], col, 4)


def lookout(p):
    """Lan can gần trạm: bãi đá nhìn từ nền lát, có ống quan sát và hai chiếc ghế xếp."""
    O = shore(p); add = obj_of(p.cam, O)
    p.poly([(-900, 2, -1400), (2600, 2, -1400), (2600, 2, 820), (-900, 2, 820)], "#B9AD98", 7)
    for i in range(-8, 26):
        p.line([(i * 100 + 40, 3, -1400), (i * 100 + 40, 3, 820)], "#9C907C", 3)
    for z in range(-1300, 820, 190):
        p.line([(-900, 3, z), (2600, 3, z)], "#9C907C", 3)
    def rail():
        for x in range(-900, 2601, 250):
            p.box(x - 12, x + 12, 0, 165, 800, 824, "#7A5C3E", 5)
        for y in (80, 150):
            p.box(-900, 2600, y, y + 20, 802, 818, "#A5804F", 5)
    add(850, 812, rail)
    def scope():
        for a, b in ((-60, 30), (60, 30), (0, -60)):
            p.line([(330 + a, 0, 740 + b), (330, 170, 740)], None, 9)
        p.poly([(250, 150, 730), (262, 196, 730), (460, 262, 730), (474, 214, 730)], "#4F7F95", 7); p.poly([(440, 210, 728), (430, 258, 728), (492, 282, 728), (506, 226, 728)], "#37434C", 6); p.box(300, 352, 168, 206, 700, 726, "#6F7C86", 5); p.disc(lambda a, b: (a, b, 699), 326, 187, 10, "#FFC400", 3)
    add(330, 740, scope)
    for x in (560, 690):
        def chair(x=x):
            p.poly([(x - 44, 92, 700), (x + 44, 92, 700), (x + 44, 92, 770), (x - 44, 92, 770)], "#C2694B", 5); p.poly([(x - 44, 112, 772), (x + 44, 112, 772), (x + 44, 190, 790), (x - 44, 190, 790)], "#D98560", 5)
            for a in (-44, 44):
                p.line([(x + a, 0, 700), (x + a, 110, 775)], None, 6); p.line([(x + a, 0, 775), (x + a, 92, 705)], None, 6)
        add(x, 735, chair)
    return O


SHADE = {                                                         # bóng người chợ, đơn vị như nhân vật, chân ở (0, 0)
    "body": [(-46, 0), (-40, 120), (-58, 150), (-52, 236), (-26, 262), (26, 262), (52, 236), (58, 150), (40, 120), (46, 0), (10, 0), (4, 104), (-4, 104), (-10, 0)],
    "dress": [(-56, 0), (-44, 130), (-54, 160), (-48, 236), (-24, 258), (24, 258), (48, 236), (54, 160), (44, 130), (56, 0)]}


def shade(p, x, z, kind, f=1, k=1.0, col="#56707E", step=0.0):
    """Khách chợ dạng bóng: 0 nón lá, 1 gánh cá, 2 mũ tai bèo, 3 xách giỏ, 4 bế con."""
    o = (x, 0, z); q = lambda P: [(a * k * f, b * k) for a, b in P]; leg = 10 * step
    body = [(a + (leg if a < 0 and b < 60 else -leg if b < 60 else 0), b) for a, b in SHADE["dress" if kind in (0, 4) else "body"]]
    p.card(o, q(body), col, 0); p.card(o, q([(34 * cos(i * pi / 8), 296 + 38 * sin(i * pi / 8)) for i in range(16)]), col, 0)
    if kind == 0:
        p.card(o, q([(-76, 306), (0, 366), (76, 306)]), col, 0, 1.12)
    elif kind == 1:
        p.card(o, q([(-170, 250), (0, 268), (170, 250), (170, 240), (0, 256), (-170, 240)]), col, 0, .86); p.card(o, q([(-76, 304), (0, 360), (76, 304)]), col, 0, 1.12)
        for s_ in (-160, 160):
            p.card(o, q([(s_ - 3, 244), (s_ - 50, 110), (s_ - 40, 70), (s_ + 40, 70), (s_ + 50, 110), (s_ + 3, 244)]), col, 0, .92)
    elif kind == 2:
        p.card(o, q([(-58, 308), (-34, 316), (-28, 344), (28, 344), (34, 316), (58, 308)]), col, 0, .86)
    elif kind == 3:
        p.card(o, q([(50, 150), (60, 96), (44, 92), (50, 40), (104, 40), (110, 92), (74, 96)]), col, 0, .88)
    else:
        p.card(o, q([(30 + 34 * cos(i * pi / 8), 196 + 40 * sin(i * pi / 8)) for i in range(16)]), col, 0, 1.10); p.card(o, q([(40 + 20 * cos(i * pi / 8), 246 + 21 * sin(i * pi / 8)) for i in range(16)]), col, 0, 1.10)


def pier(p):
    """Bến cá Cửa Vọng: sạp, rổ cá, cầu gỗ, thuyền; phía sau là nhà làng."""
    O = shore(p, True); add = obj_of(p.cam, O); S = 1180
    p.poly([(-6000, 2, -1450), (6000, 2, -1450), (6000, 2, S), (-6000, 2, S)], "#BFB29B", 8); p.box(-6000, 6000, -60, 1, S, S + 30, "#8B8580", 6)
    for i in range(-30, 50):
        p.line([(i * 150, 3, -1450), (i * 150, 3, S)], "#A39780", 3)
    p.poly([(1250, 6, S - 40), (1560, 6, S - 40), (1560, 6, 3400), (1250, 6, 3400)], "#B08B62", 7)
    for z in range(S - 20, 3400, 90):
        p.line([(1250, 7, z), (1560, 7, z)], "#7A5C3E", 4)
    for z in range(S + 200, 3400, 520):
        for x in (1235, 1575):
            add(x, z, lambda x=x, z=z: p.box(x - 16, x + 16, -60, 90, z - 16, z + 16, "#7A5C3E", 5))
    for x, z, col, k in ((300, 1900, "#D9694A", 1.6), (2150, 2100, "#4F7F95", 1.5), (-700, 2500, "#5F8063", 1.5)):
        add(x, z, lambda x=x, z=z, col=col, k=k: (p.card((x, -40, z), [(a * k, b * k) for a, b in ((-170, 80), (-120, 0), (120, 0), (190, 94), (60, 64))], col, 7), p.card((x, -40, z), [(a * k, b * k) for a, b in ((-70, 70), (-70, 150), (40, 150), (40, 68))], "#F0EADF", 6), p.line([(x - 10, 60, z), (x - 10, 420, z)], None, 7)))
    for x, col in ((120, "#D9694A"), (560, "#4F7F95"), (1980, "#E3B04B")):
        def stall(x=x, col=col):
            for a in (-150, 150):
                p.box(x + a - 9, x + a + 9, 0, 330, 990, 1008, "#7A5C3E", 5)
            p.box(x - 160, x + 160, 0, 120, 1000, 1110, "#B08B62", 6)
            for i, c in enumerate(("#8FB3C4", "#A9C6D2", "#7FA2B5", "#8FB3C4")):
                u = x - 110 + i * 70; p.poly([(u - 30, 122, 1030), (u - 6, 122, 1046), (u + 24, 122, 1036), (u + 36, 122, 1050), (u + 36, 122, 1014), (u + 24, 122, 1024), (u - 6, 122, 1014)], c, 4)
            n = 6
            for i in range(n):
                a, b = x - 190 + 380 * i / n, x - 190 + 380 * (i + 1) / n; p.poly([(a, 318, 940), (b, 318, 940), (b, 392, 1120), (a, 392, 1120)], col if i % 2 == 0 else "#FFF4E2", 4)
        add(x, 1000, stall)
    for x, z, k in ((1130, 930, 1.1), (330, 830, 1.0), (1330, 1000, .9), (1700, 820, 1.1)):
        add(x, z, lambda x=x, z=z, k=k: basket(p, x, z, k))
    r = random.Random(12)
    for i in range(22):                                           # khách chợ: chỉ là bóng, đứng ngoài vùng diễn
        x, z = (-1900 + 5400 * r.random(), 1120 + 40 * r.random()) if i % 2 else ((-420 - 900 * r.random()) if i % 4 else (2120 + 1000 * r.random()), 420 + 560 * r.random()); kind = r.randrange(5); f = r.choice((-1, 1)); k = .92 + .16 * r.random()
        if 1180 < x < 1640 and z > 1100:
            continue
        add(x, z, lambda x=x, z=z, kind=kind, f=f, k=k, i=i: shade(p, x, z, kind, f, k, ("#56707E", "#6B7F86", "#5E6F86", "#74858A")[i % 4]))
    if p.cam.f[2] < .5:
        for i, (x, w, wall, roof) in enumerate(((-1500, 520, "#EDE0C4", "#B5674E"), (-800, 460, "#DCE4DF", "#5E7F8E"), (-160, 520, "#E6D3C0", "#8F6A57"), (560, 480, "#EDE0C4", "#C98B5E"), (1240, 520, "#DCE4DF", "#B5674E"), (1980, 560, "#EDE0C4", "#5E7F8E"))):
            f = lambda a, b: (x + a, b, -1380); p.box(x, x + w, 0, 360, -1700, -1380, wall, 6); p.poly([f(-40, 350), f(w + 40, 350), f(w - 30, 520), f(30, 520)], roof, 7); p.poly([f(w * .4, 0), f(w * .6, 0), f(w * .6, 230), f(w * .4, 230)], "#7A5136", 5); p.poly([f(w * .1, 120), f(w * .3, 120), f(w * .3, 240), f(w * .1, 240)], "#BFD7DF", 5); p.poly([f(w * .7, 120), f(w * .9, 120), f(w * .9, 240), f(w * .7, 240)], "#BFD7DF", 5)
    return O


def sandbar(p, when="day"):
    """Dải cát nối bờ với hải đăng lúc triều rút: hai bên là nước, trước mặt là mũi đá và ngọn tháp."""
    when = getattr(p, "when", when); c, cam = p.c, p.cam; hy = cam.horizon(); g = ca.LinearGradient(0, hy - 900, 0, hy); far = 60000; r = random.Random(8)
    for t, col in ((0, "#6F9CC4"), (.6, "#A9C2D2"), (1, "#EBDCC3")):
        g.add_color_stop_rgb(t, *rgb(col))
    c.set_source(g); c.paint()
    for x, y, z, k in ((-11000, 8200, 26000, 5200), (9000, 9600, 26000, 4600), (-16000, 8200, -20000, 5200), (9000, 8600, -20000, 4600)):
        p.card((x, y, z), [(a * k, b * k) for a, b in ((-.6, 0), (-.5, .16), (-.28, .18), (-.16, .34), (.08, .36), (.2, .2), (.42, .2), (.6, 0))], "#F2EEE2", 4)
    p.poly([(-far, 0, -far), (far, 0, -far), (far, 0, far), (-far, 0, far)], "#6BA0AE", 0)
    for i in range(110):
        x, z, w = (r.random() - .5) * 9000 + 800, -2500 + r.random() * 9000, 100 + r.random() * 340
        if abs(x - 850) > 800:
            p.line([(x, 1, z), (x + w / 2, 1, z + 30), (x + w, 1, z)], "#E9F2EF" if i % 2 else "#3F7185", 4)
    n_ = 210 if when != "day" else 0; L = [(240 + n_ + 90 * sin(z * .0021), z) for z in range(-2600, 4900, 220)]; R = [(1480 - n_ + 110 * sin(z * .0017 + 1), z) for z in range(-2600, 4900, 220)]
    for k, col in ((70, "#EAF3EF"), (34, "#B9A886"), (0, "#CDBB98")):
        p.poly([(x - k, 2, z) for x, z in L] + [(x + k, 2, z) for x, z in reversed(R)], col, 0)
    for i in range(70):
        x, z, w = 420 + r.random() * 900, -2000 + r.random() * 6000, 40 + r.random() * 120; p.line([(x, 3, z), (x + w / 2, 3, z - 10), (x + w, 3, z)], "#AD9C7D" if i % 3 else "#E6DABF", 3.4)
    islet(p, (850, 0, 5200), .86)
    O = []; add = obj_of(cam, O)
    if cam.f[2] < .5:
        p.card((850, 0, -3600), [(-5200, -20), (-4800, 420), (-3000, 560), (-900, 380), (900, 520), (3200, 460), (5200, -20)], "#93A873", 7)
    for x, z, k in ((-330, 1500, 1.2), (2060, 1300, 1.4), (2250, -300, 1.0), (-620, -200, 1.3), (1900, 2300, 1.5), (-160, 2600, 1.6)):
        add(x, z, lambda x=x, z=z, k=k: (p.card((x, 0, z), [(a * k, b * k) for a, b in ((-190, -8), (-160, 90), (-60, 170), (70, 150), (170, 70), (200, -8))], "#857C77", 7), p.card((x, 0, z), [(a * k, b * k) for a, b in ((-160, 90), (-60, 170), (70, 150), (10, 92), (-80, 70))], "#A39A93", 3)))
    return O


def stairs(p):
    """Chiếu nghỉ trong hải đăng: tường đá, cầu thang lên, cửa sắt niêm phong."""
    W, D, H = 1700, 1150, 900; cx, cy, cz = p.cam.pos; r = random.Random(4); O = []; add = obj_of(p.cam, O)
    p.poly([(-4000, 0, -4000), (W + 4000, 0, -4000), (W + 4000, 0, D), (-4000, 0, D)], "#7D7A78", 0)
    for z in range(-3000, D, 230):
        p.line([(-2000, 1, z), (W + 2000, 1, z)], "#64615F", 4)
        for i in range(-12, 22):
            x = i * 180 + (z // 230 % 2) * 90; p.line([(x, 1, z), (x, 1, z + 230)], "#64615F", 4)
    def wall(f, L, k):
        p.poly([f(0, 0), f(L, 0), f(L, H), f(0, H)], "#8E8F90", 7, k)
        for j in range(0, 9):
            p.line([f(0, j * 100), f(L, j * 100)], "#75777A", 4)
            for i in range(0, int(L) // 190 + 1):
                a = i * 190 + (j % 2) * 95
                if a < L:
                    p.line([f(a, j * 100), f(a, j * 100 + 100)], "#75777A", 4)
                if r.random() < .10 and a + 190 < L:
                    p.poly([f(a, j * 100), f(a + 190, j * 100), f(a + 190, j * 100 + 100), f(a, j * 100 + 100)], "#9A9B9B", 3, k)
    if cz < D:
        f = lambda a, b: (a, b, D); wall(f, W, 1.0)
        p.poly([f(150, 0), f(480, 0), f(480, 470), f(150, 470)], "#4A5358", 11); p.poly([f(176, 26), f(454, 26), f(454, 444), f(176, 444)], "#66737A", 6)
        for y in (110, 235, 360):
            p.poly([f(176, y - 14), f(454, y - 14), f(454, y + 14), f(176, y + 14)], "#4A5358", 4)
            for x in (196, 434):
                p.disc(f, x, y, 8, "#2A3238", 3)
        p.disc(f, 412, 172, 17, "#C98B3E", 5); p.poly([f(250, 270), f(380, 270), f(380, 330), f(250, 330)], "#E3B04B", 5); p.line([f(262, 282), f(368, 318)], "#B5412C", 7); p.line([f(262, 318), f(368, 282)], "#B5412C", 7)
        p.poly([f(760, 560), f(900, 560), f(900, 760), f(830, 810), f(760, 760)], "#BFD7DF", 8); p.line([f(830, 560), f(830, 806)], None, 6)
    if cx > 0:
        wall(lambda a, b: (0, b, a), D, .80)
    if cx < W:
        wall(lambda a, b: (W, b, a), D, .80)
    def steps():
        for i in range(8):
            x0 = 720 + i * 122; p.box(x0, W, i * 62, (i + 1) * 62, D - 330, D - 4, "#9A958E", 6, (1.12, .78, .94))
        for i in range(0, 8, 2):
            x = 760 + i * 122; p.line([(x, (i + 1) * 62, D - 322), (x, (i + 1) * 62 + 150, D - 322)], None, 7)
        p.line([(760, 212, D - 322), (760 + 6 * 122, 212 + 6 * 62, D - 322)], None, 10)
    add(1400, D - 180, steps); add(1600, 200, lambda: (p.box(1480, 1680, 0, 180, 110, 300, "#B08B62"), p.box(1510, 1650, 180, 310, 130, 270, "#A07A50")))
    return O


def lamp(p):
    """Phòng đèn: tám mặt kính nhìn ra vịnh, thấu kính lớn ở giữa, tủ điện, mảng tường có vệt muối."""
    cam = p.cam; hy = cam.horizon(); c = p.c; R = 1050; C = (850, 560); V = [(C[0] + R * cos(pi / 8 + i * pi / 4), C[1] + R * .92 * sin(pi / 8 + i * pi / 4)) for i in range(8)]; O = []; add = obj_of(cam, O)
    g = ca.LinearGradient(0, hy - 800, 0, hy)
    for t, col in ((0, "#6F9CC4"), (.6, "#A9C2D2"), (1, "#EBDCC3")):
        g.add_color_stop_rgb(t, *rgb(col))
    c.set_source(g); c.paint(); far = 60000
    p.poly([(-far, -2600, -far), (far, -2600, -far), (far, -2600, far), (-far, -2600, far)], "#5E93A4", 0); r = random.Random(2)
    for i in range(60):
        a, d = r.random() * 2 * pi, 5000 + r.random() * 16000; x, z = 850 + d * cos(a), d * sin(a); p.line([(x, -2590, z), (x + 300, -2590, z + 60), (x + 620, -2590, z)], "#E9F2EF", 4)
    p.poly([(x, 0, z) for x, z in V], "#8B7361", 7)
    for k in (.75, .5, .25):
        p.poly([(C[0] + (x - C[0]) * k, 1, C[1] + (z - C[1]) * k) for x, z in V], None, 4)
    for x, z in V:
        p.line([(C[0], 1, C[1]), (x, 1, z)], "#6B5646", 4)
    for i in sorted(range(8), key=lambda i: -cam.view(((V[i][0] + V[(i + 1) % 8][0]) / 2, 0, (V[i][1] + V[(i + 1) % 8][1]) / 2))[2]):
        a, b = V[i], V[(i + 1) % 8]; nx, nz = b[1] - a[1], a[0] - b[0]
        if (cam.pos[0] - a[0]) * nx + (cam.pos[2] - a[1]) * nz > 0:    # máy ở ngoài vách này
            continue
        f = lambda t, y: (a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t); p.poly([f(0, 0), f(1, 0), f(1, 190), f(0, 190)], "#A9ADA8", 7); p.poly([f(0, 190), f(1, 190), f(1, 214), f(0, 214)], "#7A5C3E", 5); p.poly([f(0, 640), f(1, 640), f(1, 760), f(0, 760)], "#A9ADA8", 7)
        for t in (0, .33, .67, 1):
            p.poly([f(max(0, t - .015), 214), f(min(1, t + .015), 214), f(min(1, t + .015), 640), f(max(0, t - .015), 640)], "#37434C", 4)
        p.line([f(0, 430), f(1, 430)], None, 7)
    def lens():
        p.box(760, 940, 0, 150, 960, 1140, "#6F7C86", 6)
        for y, rx in ((170, 92), (240, 120), (310, 132), (380, 120), (450, 92)):
            p.card((850, y, 1050), [(rx * cos(i * pi / 12), 38 * sin(i * pi / 12)) for i in range(24)], "#CFE6EC" if y != 310 else "#FFE27A", 5)
        for x in (-128, 128):
            p.line([(850 + x, 150, 1050), (850 + x, 500, 1050)], None, 8)
        p.card((850, 500, 1050), [(-150, 0), (-110, 44), (110, 44), (150, 0)], "#37434C", 6)
    add(850, 1000, lens); add(1640, 660, lambda: (p.box(1590, 1750, 0, 330, 560, 780, "#7F8D95"), p.card((1585, 190, 670), [(-30, 0), (-30, 90), (30, 90), (30, 0)], "#E3B04B", 4)))
    return O


def room(p):
    """Phòng kho dọn thành phòng của Cục Lạ: giường, chăn, bàn nhỏ, cửa sổ nhìn ra hải đăng."""
    W, D, H = 1500, 1050, 600; cx, cy, cz = p.cam.pos; O = []; add = obj_of(p.cam, O)
    p.poly([(-4000, 0, -4000), (W + 4000, 0, -4000), (W + 4000, 0, D), (-4000, 0, D)], "#947A63", 0)
    for i in range(-30, 45):
        p.line([(i * 110, 0, -4000), (i * 110, 0, D)], "#735D4A", 3)
    p.disc(lambda a, b: (a, 1, b), 800, 520, 330, "#5E7F8E", 5, 220); p.disc(lambda a, b: (a, 1, b), 800, 520, 260, "#8FB0BC", 4, 170)
    if cy < H:
        p.poly([(0, H, -4000), (W, H, -4000), (W, H, D), (0, H, D)], "#6A5C50", 6)
    def wall(f, L, k):
        p.poly([f(0, 0), f(L, 0), f(L, H), f(0, H)], "#C9B594", 7, k)
        for a in range(120, int(L), 120):
            p.line([f(a, 0), f(a, H)], "#AD9A7B", 3)
        p.poly([f(0, 0), f(L, 0), f(L, 32), f(0, 32)], "#7A5C3E", 5, k)
    if cz < D:
        f = lambda a, b: (a, b, D); wall(f, W, 1.0); q = lambda *r: [f(820 + 380 * u, 230 + 250 * v) for u, v in r]
        p.poly(q((0, 0), (1, 0), (1, 1), (0, 1)), "#C3DAE2", 9); p.poly(q((0, 0), (1, 0), (1, .42), (0, .42)), "#5F92A3", 3); p.poly(q((.62, .41), (.67, .50), (.74, .54), (.86, .54), (.92, .49), (.95, .41)), "#7F8A86", 4); p.poly(q((.74, .53), (.76, .9), (.82, .9), (.84, .53)), "#F0EADF", 4); p.poly(q((.755, .8), (.76, .9), (.82, .9), (.825, .8)), "#FFE27A", 3)
        p.line(q((.5, 0), (.5, 1)), None, 7); p.line(q((0, .5), (1, .5)), None, 7); p.poly([f(800, 212), f(1220, 212), f(1220, 232), f(800, 232)], "#A5804F", 5)
        for a, b in ((790, 60), (1150, 80)):
            p.poly([f(a, 500), f(a + b, 500), f(a + b - 24, 250), f(a + 6, 250)], "#D98560", 5)
    if cx > 0:
        f = lambda a, b: (0, b, a); wall(f, D, .84); p.poly([f(170, 0), f(400, 0), f(400, 430), f(170, 430)], "#7A5136", 8); p.disc(f, 374, 200, 10, "#FFC400", 4)
    if cx < W:
        wall(lambda a, b: (W, b, a), D, .84)
    def bed():
        p.box(60, 560, 0, 90, 690, 1030, "#A5804F"); p.box(70, 550, 90, 140, 700, 1024, "#F3E8D0"); p.box(250, 556, 138, 160, 694, 1026, "#4F7F95"); p.box(84, 220, 138, 190, 740, 990, "#FFF4E2"); p.box(44, 66, 0, 260, 690, 1034, "#8A6A4C")
        p.poly([(250, 161, 694), (330, 161, 694), (330, 161, 1026), (250, 161, 1026)], "#FFF4E2", 4)
    def table():
        for x in (900, 1130):
            p.box(x, x + 20, 0, 150, 880, 900, "#7A5C3E", 5)
        p.box(880, 1170, 150, 170, 860, 1040, "#A5804F"); p.box(1090, 1130, 170, 226, 930, 970, "#E3B04B", 4); p.poly([(940, 171, 900), (1010, 171, 900), (1016, 226, 930), (946, 226, 930)], "#FFF4E2", 4); p.poly([(950, 180, 902), (1002, 180, 902), (1007, 216, 925), (955, 216, 925)], "#6BA0AE", 3)
    add(300, 860, bed); add(1020, 960, table); add(1380, 700, lambda: (p.box(1290, 1490, 0, 170, 600, 800, "#B08B62"), p.box(1310, 1450, 170, 300, 630, 770, "#A07A50")))
    add(1390, 300, lambda: p.box(1310, 1480, 0, 130, 220, 390, "#A07A50"))
    return O


def shoal(p):
    """Bãi cạn sau mũi đá (Tập 3): bãi đá Cửa Vọng lúc nước ròng, mũi đá cao che phía bến, con thuyền cũ nằm nghiêng có miếng vá tròn và chữ K."""
    O = shore(p); cam = p.cam
    def cliff():
        for x, z, k, col in ((-2300, 1500, 3.2, '#6E6964'), (-1500, 1900, 2.6, '#7C7570'), (-3100, 900, 2.4, '#66615C')):
            p.card((x, 0, z), [(a * k, b * k) for a, b in ((-260, 0), (-240, 260), (-150, 420), (-40, 470), (90, 380), (190, 230), (260, 0))], col, 8); p.card((x, 0, z), [(a * k, b * k) for a, b in ((-150, 420), (-40, 470), (20, 400), (-90, 300))], '#9A928C', 4)
            p.card((x, 0, z), [(a * k, b * k) for a, b in ((-240, 260), (-150, 420), (-40, 470), (-60, 488), (-170, 440), (-252, 280))], '#7C9468', 4)
    def boat():
        x, z, k = 1350, 1050, 1.0; u = cam.at((x, 0, z))
        p.c.save(); p.c.translate(u[0], u[1]); p.c.scale(1, .14); p.c.arc(0, 0, 520 * k * u[2], 0, 2 * pi); p.c.restore(); p.c.set_source_rgba(.1, .12, .18, .25); p.c.fill()
        p.card((x, 0, z), [(-560, 10), (-470, 170), (380, 190), (600, 330), (520, 60), (300, -10)], '#4A3A2E', 9)
        p.card((x, 0, z), [(-470, 170), (380, 190), (600, 330), (560, 350), (360, 225), (-490, 205)], '#6B5646', 5)
        for i in range(4):
            p.card((x, 0, z), [(-500 + i * 18, 40 + i * 34), (480 - i * 14, 60 + i * 34), (480 - i * 14, 64 + i * 34), (-500 + i * 18, 44 + i * 34)], '#2E241D', 0)
        p.card((x, 0, z), [(-90, 190), (-80, 520), (-60, 520), (-70, 190)], '#5B4A3E', 5)
        p.card((x, 0, z), [(150 + 52 * cos(a * pi / 8), 105 + 52 * sin(a * pi / 8)) for a in range(16)], '#8A6A4C', 6)
        p.card((x, 0, z), [(-250, 60), (-300, 130), (-260, 135), (-245, 108), (-200, 135), (-185, 130), (-230, 95), (-190, 60), (-205, 55), (-238, 88), (-235, 60)], '#5B4A3E', 0)
        for i in range(14):
            q = random.Random(i); a = -480 + q.random() * 900; b = 20 + q.random() * 60; p.card((x, 0, z), [(a, b), (a + 14, b + 8), (a + 26, b)], '#C9C2B4', 2)
    O.append((cam.view((-2300, 0, 1500))[2], cliff)); O.append((cam.view((1350, 0, 1050))[2], boat)); return O


SETS = {"station": station, "shoal": shoal, "shore": shore, "lookout": lookout, "pier": pier, "sandbar": sandbar, "stairs": stairs, "lamp": lamp, "room": room}
CENTER = {"station": (850, 640), "shore": (850, 520), "shoal": (700, 480), "lookout": (950, 430), "pier": (820, 520), "sandbar": (850, 420), "stairs": (700, 470), "lamp": (850, 500), "room": (820, 500)}
