"""Wind-polished sandstone, shifting dune ridges and suspended dust."""

from math import pi, tau, cos, sin
from random import Random
import cairocffi as ca
from ink import line, dot, glow, src, poly, rgb, rect
from sets14 import _wash, _pool


def _mesa(c, x, y, w, h):
    c.save()
    c.translate(x, y)
    c.scale(w / 180, h / 220)
    pts = [
        (-123, 0),
        (-85, -28),
        (-51, -63),
        (-46, -112),
        (-38, -131),
        (-35, -189),
        (-19, -198),
        (-15, -215),
        (29, -219),
        (39, -201),
        (55, -195),
        (52, -170),
        (46, -158),
        (57, -71),
        (80, -35),
        (129, 0),
    ]
    poly(c, pts, "9A4651")
    poly(
        c,
        [
            (-16, -215),
            (29, -219),
            (39, -201),
            (55, -195),
            (51, -177),
            (28, -178),
            (11, -173),
            (-36, -180),
            (-35, -189),
            (-19, -198),
        ],
        "C3694F",
    )
    poly(
        c,
        [
            (-36, -189),
            (-19, -199),
            (-16, -215),
            (29, -219),
            (33, -212),
            (-7, -207),
            (-12, -192),
        ],
        "FFA658",
    )
    poly(
        c,
        [
            (-30, -165),
            (-1, -172),
            (18, -164),
            (25, -123),
            (20, -97),
            (39, -61),
            (20, -54),
            (-11, -116),
        ],
        "7C3650",
    )
    poly(
        c,
        [
            (53, -184),
            (46, -158),
            (57, -71),
            (80, -35),
            (115, -10),
            (48, -42),
            (34, -93),
            (32, -161),
        ],
        "D87B4C",
    )
    for k in range(5):
        y = -161 + 17 * k
        line(c, [(-30, y), (6, y + 1), (29, y - 3)], "632E48", 3, 0.52)
    c.restore()


def _dune(c, band, y, amplitude, base, shade):
    pts = []
    for x in range(-2200, 2290, 32):
        p = x * 0.0062 + band * 3.4
        v = y + amplitude * (0.78 * sin(p) + 0.24 * cos(p * 2) + 0.15 * sin(2.7 * p))
        pts.append((x, v))
    poly(c, pts + [(2290, 1560), (-2200, 1560)], base)
    for n in range(1, len(pts) - 1):
        x, v = pts[n]
        if pts[n - 1][1] > v < pts[n + 1][1]:
            c.move_to(x, v)
            c.curve_to(x - 47, v + 66, x - 114, v + 51, x - 235, v + 137)
            c.curve_to(x - 63, v + 94, x + 93, v + 153, x + 370, v + 146)
            for pt in reversed(pts[n + 1 : n + 9]):
                c.line_to(*pt)
            c.close_path()
            src(c, shade, 0.9)
            c.fill()
    line(c, pts, "FFDB86", 3, 0.74)


def _dust(c, t, power):
    rng = Random(398)
    rect(c, -2100, -600, 4200, 2920, "BD5622", 0.20 * power)
    for i in range(34):
        x = (rng.uniform(0, 4200) + t * rng.uniform(180, 330)) % 4200 - 2100
        y = rng.uniform(860, 1300) + 35 * sin(i + t * 1.6)
        _pool(c, x, y, 378, 112, "FFCC70", 0.21 * power)
    for j in range(228):
        x = (rng.uniform(0, 3800) + t * rng.uniform(490, 930)) % 3800 - 1900
        y = rng.uniform(430, 1450) + 32 * sin(j + t * 3.2)
        w = rng.uniform(12, 116)
        col = "FFF2AC" if j % 3 else "C46426"
        line(
            c, [(x - w, y + w * 0.14), (x, y)], col, rng.uniform(1.4, 4.8), 0.55 * power
        )
        dot(c, x, y, rng.uniform(2, 5), col, 0.79 * power)
    for i in range(5):
        x = (i * 710 + t * 378) % 3550 - 1660
        y = 1016 + 48 * i + 23 * sin(i + t * 3)
        for k in range(3):
            z = y + 12 * k
            c.move_to(x - 233, z + 18)
            c.curve_to(x - 119, z + 26, x + 77, z - 35, x + 114, z - 10)
            c.curve_to(x + 139, z + 16, x + 74, z + 19, x + 78, z - 7)
            src(c, "FFEB9E", power * (0.6 - 0.1 * k))
            c.set_line_width(4 - k)
            c.stroke()


def back(c, t, level, far):
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    level = max(0, min(1, level))
    _wash(
        c,
        -2400,
        -1200,
        5000,
        4100,
        "071432",
        "19264A",
        "502E64",
        "C8524A",
        "F79540",
        "99504F",
        "48273F",
        "281731",
        "140F26",
    )
    _pool(c, 775, 832, 1100, 379, "FFA63E", 0.84)
    glow(c, 780, 730, 338, "FFAE27", 0.79)
    dot(c, 780, 730, 98, "FFC744")
    dot(c, 780, 730, 93, "FFF6AF")
    c.save()
    c.translate(*far)
    rng = Random(421)
    for j in range(18):
        x = rng.uniform(-2120, 1580) + t * 8
        y = rng.uniform(500, 890)
        poly(
            c,
            [(x, y), (x + 136, y - 11), (x + 295, y - 6), (x + 430, y + 4)],
            "FFCE78",
            0.35,
        )
    _dune(c, 0, 913, 56, "AE5551", "8E414A")
    for j in range(-5, 6):
        _mesa(c, j * 379 + 158, 1055, rng.randint(118, 270), rng.randint(152, 296))
    _dune(c, 1, 1000, 44, "D16835", "A5443A")
    _dune(c, 2, 1100, 72, "F59433", "CD552C")
    c.restore()
    _dune(c, 3, 1210, 57, "FBB149", "C75A35")
    _wash(c, -2120, 1242, 4400, 1700, "FCAC47", "C05C3D", "60283D", "281432")
    for j in range(24):
        y = 1250 + 15 * j
        for k in range(4):
            x = rng.randrange(-1310, 1330)
            w = rng.randrange(93, 440)
            c.move_to(x, y)
            c.curve_to(x + 0.25 * w, y - 17, x + 0.5 * w, y + 19, x + w, y - 5)
            src(c, "8A342B", 0.21)
            c.set_line_width(2 + j * 0.23)
            c.stroke()
    for i in range(68):
        x = rng.uniform(-1370, 1430)
        y = rng.uniform(1256, 1492)
        w = rng.uniform(5, 21)
        poly(c, [(x - w * 2, y + 4), (x, y - w * 0.4), (x + w, y + 1)], "86363C", 0.6)
        poly(c, [(x - w * 0.4, y), (x, y - w * 0.5), (x + w * 0.45, y - 2)], "FFDA7F")
    if level:
        _dust(c, t, level)
    c.restore()
