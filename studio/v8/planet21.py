"""A ringed giant over the copper terraces of its moon."""

from math import sin, cos, pi, tau
from random import Random
import cairocffi as ca
from ink import dot, line, poly, glow, rgb, src
from sets14 import _wash, _pool, _oval


def _stars(c, t, far):
    c.save()
    c.translate(*far)
    rng = Random(2114)
    _pool(c, 680, 773, 1450, 640, "AC477A", 0.54)
    _pool(c, 126, 431, 692, 409, "4345B5", 0.56)
    for j in range(520):
        x, y = rng.uniform(-1400, 2290), rng.uniform(-400, 960)
        a = 0.64 + 0.30 * sin(1.6 * t + j)
        r = rng.uniform(0.5, 2.5)
        dot(c, x, y, r, "D7F9FF", a)
        if j % 14 == 0:
            q = r * 4
            line(c, [(x - q, y), (x + q, y)], "FEF5F0", 1.7, a)
            line(c, [(x, y - q * 1.5), (x, y + q * 1.5)], "FEF5F0", 1.7, a)
    for x, y, r in [(178, 683, 54), (-489, 448, 91), (1493, 600, 84)]:
        x += 5 * sin(0.24 * t + y)
        glow(c, x, y, r * 1.8, "FE9CAC", 0.34)
        dot(c, x, y, r, "FFD899")
        dot(c, x + r * 0.17, y + r * 0.08, r * 0.94, "453769")
    c.restore()


def _aurora(c, t, v):
    if v <= 0:
        return
    for n in range(2):
        pts = []
        for x in range(-1680, 2300, 24):
            wave = sin(0.006 * x + n * 2 + 0.72 * t)
            y = 736 - 138 * n + 85 * wave + 36 * cos(0.011 * x + t * 0.55)
            pts.append((x, y))
        high = [(x + 114, y - 204 - 60 * sin(0.014 * x + t)) for x, y in pts]
        g = ca.LinearGradient(0, 411 - 138 * n, 0, 766 - 138 * n)
        shade = "89F9FF" if n else "59FFD1"
        for p, col, a in [
            (0, "7E52F8", 0),
            (0.47, "3863E9", 0.21),
            (0.88, shade, 0.42),
            (1, shade, 0.14),
        ]:
            g.add_color_stop_rgba(p, *rgb(col), v * a)
        c.new_path()
        for p in pts + high[::-1]:
            c.line_to(*p)
        c.close_path()
        c.set_source(g)
        c.fill()
        for j, (x, y) in enumerate(pts):
            line(c, [(x, y), high[j]], shade, 6, v * (0.035 + 0.023 * sin(j * 3 + t)))
        line(c, pts, shade, 17, 0.07 * v)
        line(c, pts, shade, 4, 0.40 * v)


def _rings(c, front):
    c.save()
    c.scale(1, 0.23)
    start = 0 if front else pi
    for r, width, col in [
        (209, 22, "935189"),
        (224, 8, "F68B76"),
        (239, 11, "EE8B6B"),
        (249, 8, "FFD6A3"),
        (263, 6, "D86874"),
        (279, 16, "F6AA82"),
        (290, 6, "FFF2AD"),
        (303, 4, "FFCEC7"),
    ]:
        c.new_path()
        c.arc(0, 0, r, start, start + pi)
        src(c, col)
        c.set_line_width(width)
        c.stroke()
    c.restore()


def _giant(c, t, v):
    c.save()
    c.translate(765, 766)
    c.rotate(-0.30)
    _rings(c, False)
    c.save()
    c.arc(0, 0, 174, 0, tau)
    c.clip()
    _wash(c, -182, -182, 364, 364, "FFF3AB", "FFB065", "E06067", "8B345E", "382258")
    for j, (y, w, col) in enumerate(
        [
            (-128, 12, "FFB671"),
            (-94, 24, "FFF2B1"),
            (-68, 7, "F98E4D"),
            (-39, 29, "F67742"),
            (1, 11, "FFDA93"),
            (22, 5, "FFAE62"),
            (62, 16, "DD485D"),
            (104, 23, "FF975E"),
            (142, 9, "F37D61"),
        ]
    ):
        pts = [
            (x, y + 16 - 0.00072 * x * x + 3 * sin(x * 0.028 + t * 0.55 + j))
            for x in range(-192, 201, 12)
        ]
        poly(c, pts + [(x, y0 + w) for x, y0 in pts[::-1]], col, 0.86)
        line(c, pts, "FFDE93", 3, 0.56)
    _oval(c, -56 + 14 * sin(0.5 * t), -34, 42, 12, "D74746")
    _oval(c, -62 + 14 * sin(0.5 * t), -37, 26, 5, "FF995B")
    # Broad night-side terminator, with secondary reflected light at the rim.
    g = ca.RadialGradient(-90, -90, 37, -90, -90, 310)
    for p, col, a in [
        (0, "FFF0A3", 0.14),
        (0.47, "581857", 0.09),
        (0.58, "43184D", 0.43),
        (0.60, "281948", 0.90),
        (0.92, "251846", 0.95),
        (1, "65406C", 0.85),
    ]:
        g.add_color_stop_rgba(p, *rgb(col), a)
    c.set_source(g)
    c.paint()
    c.restore()
    c.arc(0, 0, 173, 2.79, tau - 0.5)
    src(c, "FFF4B9")
    c.set_line_width(5)
    c.stroke()
    c.arc(0, 0, 173, -0.5, 2.79)
    src(c, "FF8E79", 0.77)
    c.set_line_width(3)
    c.stroke()
    _rings(c, True)
    glow(c, -156, -72, 80, "FFF2BB", 0.49)
    c.restore()
    _pool(c, 765, 780, 504, 477, "58EBFF", 0.15 * v)
    # Drifting arcs of fine charged particles on the sunward limb.
    for j in range(29):
        q = (j * 0.618 + t * 0.19) % 1
        angle = 2.93 + q * 2.54
        r = 196 + (j % 6) * 9
        x, y = 765 + r * cos(angle), 766 + r * sin(angle)
        dot(c, x, y, 1 + j % 3, "BDFBFF", v * sin(pi * q))


def _mesa(c, x, y, w, h, shade, lit):
    c.save()
    c.translate(x, y)
    c.scale(w / 210, h / 310)
    shape = [
        (-151, 321),
        (-93, 200),
        (-84, 76),
        (-65, 63),
        (-50, 6),
        (-12, 12),
        (13, 0),
        (74, 6),
        (73, 45),
        (89, 47),
        (91, 103),
        (115, 171),
        (147, 321),
    ]
    poly(c, shape, shade)
    poly(c, [(-50, 6), (-12, 12), (13, 0), (74, 6), (24, 21), (-6, 19), (-47, 54)], lit)
    poly(c, [(24, 21), (74, 6), (73, 45), (48, 84), (42, 203), (20, 246)], lit, 0.59)
    poly(c, [(73, 45), (89, 47), (91, 103), (115, 171), (86, 147)], lit, 0.85)
    poly(c, [(-65, 63), (-50, 6), (-54, 113), (-84, 181), (-84, 76)], lit, 0.42)
    c.restore()


def _surface(c, t, v):
    rng = Random(712)
    for k, (col, lit) in enumerate(
        [("9A4067", "FF9B73"), ("55214F", "CA485A"), ("2A1644", "943654")]
    ):
        y = 1050 + 65 * k
        for x in range(-2100, 2380, 260):
            h = rng.uniform(70, 226) + (95 if abs(x - 750) > 465 else -24)
            _mesa(c, x + 43 * k, y - h, rng.uniform(182, 385), h, col, lit)
        pts = [
            (x, y - 82 + 21 * sin(0.011 * x + k) + rng.uniform(-14, 14))
            for x in range(-2300, 2460, 75)
        ]
        poly(c, pts + [(2520, 1500), (-2400, 1500)], col)
        line(c, pts, lit, 4, 0.8)
    # Layered copper flats with shallow fissures and hard crystal surfaces.
    edge = [(x, 1189 + rng.uniform(-21, 13)) for x in range(-2300, 2401, 129)]
    _wash(c, -2440, 1201, 5100, 1600, "843251", "231337", "100E2C", "090921")
    poly(c, edge + [(2440, 1329), (-2340, 1329)], "843251")
    line(c, edge, "FFAD78", 7)
    _pool(c, 744, 1232, 584, 90, "6FFFEE", 0.51 * v)
    for j in range(93):
        x = rng.uniform(-1460, 2200)
        y = rng.uniform(1206, 1400)
        w = rng.uniform(14, 144)
        poly(
            c,
            [(x, y), (x + w, y - 7), (x + w * 0.6, y + 6), (x - 25, y + 9)],
            "FF8572",
            0.33,
        )
    for j in range(-11, 13):
        x = 210 * j
        y = 1387 + rng.uniform(-41, 38)
        edge = [(x - 89, y + 53), (x - 5, y - 17), (x + 143, y), (x + 197, y + 90)]
        poly(c, edge + [(x + 196, 2210), (x - 81, 2246)], "1E1235")
        poly(c, edge + [(x + 21, y + 52)], "552041")
        poly(c, [edge[0], (x + 21, y + 52), (x - 25, y + 181)], "371744")
        line(c, edge[:3], "FC765E", 5, 0.58)
    for x, y in [(-475, 1292), (53, 1323), (1088, 1314), (1574, 1277)]:
        for j in range(7):
            angle = (j - 3) * 0.39
            h = 133 + 44 * sin(j * 8 + x)
            dx = h * sin(angle)
            tip = (x + dx, y - h * cos(angle))
            mid = (x + 0.52 * dx, y - 0.33 * h)
            poly(
                c, [(x, y), (mid[0] - 18, mid[1]), tip, (mid[0] + 22, mid[1])], "161433"
            )
            poly(c, [(x, y), mid, tip, (mid[0] + 22, mid[1])], "51437B")
            line(c, [mid, tip], "67FFF2", 3, 0.3 + 0.7 * v)
            dot(c, *tip, 4, "7BFFE5", 0.45 + 0.54 * v)
            if v:
                glow(c, *tip, 22, "34FDFC", 0.62 * v)


def back(c, t, level, far):
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    v = max(0, min(1, level))
    _wash(c, -2500, -1380, 5200, 4300, "02041A", "090C25", "181541", "853E79", "190F35")
    _stars(c, t, far)
    _aurora(c, t, v)
    glow(c, 765, 780, 553, "FF9E3B", 0.67)
    _giant(c, t, v)
    _surface(c, t, v)
    c.restore()
