"""Scene-specific environments painted beyond the safe area."""

from ink import *
from math import sin, cos, pi
import random

PALETTE = [
    ("060D24", "263C98", "090D21", "FF6E48"),
    ("0B1024", "511D55", "0E0D22", "F93B50"),
    ("080F1D", "154563", "070E20", "237ABB"),
    ("041327", "173663", "071122", "4280CF"),
    ("031827", "036264", "031425", "119CAA"),
    ("1A081E", "890F3F", "190B1A", "EE2E3D"),
    ("041944", "088DDA", "081C46", "78DFFC"),
    ("04132F", "07589E", "020F27", "009DCA"),
    ("03071B", "171451", "080B23", "482DCB"),
    ("080F26", "133574", "080D23", "3F6FB7"),
    ("0A0E25", "422266", "090B25", "FF744F"),
]


def star(c, x, y, r, col=W, a=1):
    poly(
        c,
        [
            (x, y - r),
            (x + r * 0.17, y - r * 0.19),
            (x + r * 0.78, y),
            (x + r * 0.17, y + r * 0.19),
            (x, y + r),
            (x - r * 0.17, y + r * 0.19),
            (x - r * 0.78, y),
            (x - r * 0.17, y - r * 0.19),
        ],
        col,
        a,
    )


@cache(24)
def plate(i, w, h, x, y):
    surf = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    c = ca.Context(surf)
    a, b, d, k = PALETTE[i]
    rng = random.Random(867 if i in (0, 1, 9, 10) else 873 + i)
    g = ca.LinearGradient(0, 0, 0, h)
    for f, col in [(0, a), (0.27, a), (0.58, b), (0.86, d), (1, d)]:
        g.add_color_stop_rgb(f, *rgb(col))
    c.set_source(g)
    c.paint()
    glow(c, x, y, h * 0.47, k, 0.52)
    if i in (0, 1, 8, 9, 10):
        for _ in range(380 if i == 8 else 148):
            u, v = rng.randrange(w), rng.randrange(h)
            dot(
                c,
                u,
                v,
                rng.uniform(0.6, 2.4),
                rng.choice([W, C, "B795FF"]),
                rng.uniform(0.18, 0.82),
            )
        if i != 8:
            horizon = y + 220
            for j in range(3):
                u = -48
                while u < w:
                    ww = rng.randrange(42, 133)
                    top = horizon + rng.randint(-176, 155) + j * 110
                    col = ["232657", "13183C", "090F28"][j]
                    rect(c, u, top, ww, h, col, 0.86)
                    if rng.random() < 0.45:
                        rect(c, u + ww * 0.3, top - 14, ww * 0.4, 14, col)
                        line(c, [(u + ww * 0.5, top), (u + ww * 0.5, top - 50)], col, 3)
                        dot(c, u + ww * 0.5, top - 50, 2.5, R)
                    for xx in range(u + 9, u + ww - 11, 18):
                        for yy in range(top + 16, min(h, top + 235), 24):
                            if rng.random() < 0.29:
                                rect(
                                    c,
                                    xx,
                                    yy,
                                    8,
                                    12,
                                    rng.choice([C, Y, "BC87FF"]),
                                    rng.uniform(0.16, 0.52),
                                )
                    u += ww + rng.randint(1, 9)
            # Dim distant windows beneath the caption with a gradual falloff.
            shade = ca.LinearGradient(0, horizon + 12, 0, horizon + 170)
            shade.add_color_stop_rgba(0, *rgb(d), 0)
            shade.add_color_stop_rgba(1, *rgb(d), 0.94)
            c.set_source(shade)
            c.paint()
        else:
            for j in range(4):
                glow(c, x - 660 + j * 405, y + 340 - j * 265, 390, "4366FF", 0.13)
            for _ in range(730):
                u = rng.randrange(w)
                v = y - (u - x) * 0.60 + rng.gauss(0, 110)
                dot(c, u, v, rng.uniform(0.5, 1.55), "DADAFF", rng.uniform(0.2, 0.68))
    elif i in (2, 3):
        for j in range(-7, 12):
            xx = x + j * 200
            poly(
                c,
                [(xx - 600, h), (xx - 548, h), (xx + 416, 0), (xx + 364, 0)],
                C,
                0.032,
            )
            line(c, [(xx - 616, h), (xx + 348, 0)], C, 2, 0.13)
        for r in (410, 428, 685):
            c.arc(x, y, r, 0, math.tau)
            src(c, C, 0.13)
            c.set_line_width(2)
            c.stroke()
        for z in range(96):
            a1 = z * pi / 48
            dx, dy = cos(a1), sin(a1)
            line(
                c,
                [(x + 440 * dx, y + 440 * dy), (x + 458 * dx, y + 458 * dy)],
                C,
                4,
                0.21,
            )
    elif i == 4:
        for j in range(35):
            dot(
                c,
                rng.randrange(w),
                rng.randrange(h),
                rng.randint(5, 72),
                C,
                rng.uniform(0.02, 0.055),
            )
        for j in range(5):
            off = x - 1000 + j * 430
            v = y + 45
            line(
                c,
                [
                    (off, v),
                    (off + 140, v),
                    (off + 164, v - 35),
                    (off + 195, v + 20),
                    (off + 225, v - 112),
                    (off + 238, v + 66),
                    (off + 268, v),
                    (off + 430, v),
                ],
                "40F8E2",
                4,
                0.26,
            )
    elif i == 5:
        for j in range(60):
            c.save()
            c.translate(rng.randrange(w), rng.randrange(h))
            c.rotate(rng.random() * pi)
            c.scale(1, 0.48)
            r = rng.randrange(14, 116)
            dot(c, 0, 0, r, R, 0.08)
            dot(c, 0, 0, r * 0.60, "270A1B", 0.27)
            c.restore()
    elif i == 6:
        for j in range(4):
            u = -260
            v = y + 100 + j * 65
            pts = [(u, h)]
            while u < w + 260:
                u += rng.randrange(38, 180)
                pts.append((u, v + rng.randrange(-92, 103)))
            poly(c, pts + [(w + 230, h)], ["449CD7", "1C71B2", "144B8D", "0A2455"][j])
        for j in range(5):
            q = rng.randrange(w)
            v = y - rng.randint(60, 190)
            poly(
                c,
                [
                    (q - 264, v),
                    (q, v - 14),
                    (q + 82, v - 45),
                    (q + 165, v - 24),
                    (q + 334, v),
                ],
                W,
                0.27,
            )
    elif i == 7:
        for _ in range(13):
            u = rng.randint(-600, w)
            poly(
                c,
                [(u, 0), (u + rng.randint(28, 180), 0), (u + 720, h), (u + 470, h)],
                C,
                0.047,
            )
        for _ in range(80):
            u, v = rng.randrange(w), rng.randrange(h)
            r = rng.uniform(3, 25)
            c.arc(u, v, r, 0, math.tau)
            src(c, "76E7F4", 0.2)
            c.set_line_width(2)
            c.stroke()
            dot(c, u - r * 0.52, v - r * 0.53, r * 0.16, W, 0.35)
    # Restrict background detail directly behind text without masking the illustration.
    g = ca.LinearGradient(0, 0, 0, h) if w < h else ca.LinearGradient(0, 0, w, 0)
    for f, a0 in (
        [(0, 0.14), (0.25, 0.22), (0.44, 0), (0.56, 0), (0.71, 0.69), (1, 0.90)]
        if h > w
        else [(0, 0.94), (0.32, 0.81), (0.58, 0.05), (1, 0)]
    ):
        g.add_color_stop_rgba(f, *rgb(a), a0)
    c.set_source(g)
    c.paint()
    return surf


def draw(c, i, t, w, h, x, y):
    # Match the same skyline across cuts. The sky warms only when the match arrives.
    start = {1: 0.04, 10: 1.06}.get(i)
    fraction = 1 if start is None else smooth((t - start) / 0.46)
    if fraction < 1:
        c.set_source_surface(plate(i - 1, w, h, x, y), 0, 0)
        c.paint()
    c.set_source_surface(plate(i, w, h, x, y), 0, 0)
    c.paint_with_alpha(fraction)
    t += {1: 6, 10: 5}.get(i, 0)
    if i in (0, 1, 8, 9, 10):
        for a, b in [
            (-331, -135),
            (286, -249),
            (-227, -268),
            (339, 123),
            (-328, 183),
            (190, 304),
        ]:
            star(c, x + a, y + b, 10 + 6 * sin(a + t * 3), Y if b % 2 else W, 0.8)
        if i == 8:
            for j in range(9):
                u = w * 1.48 - (t * 0.31 + j * 0.73) % 1.48 * w
                v = h * 0.2 + ((t * 0.24 + j * 0.69) % 0.75) * h
                line(c, [(u, v), (u + 65, v - 45)], "8EDCFF", 2, 0.45)
    elif i in (2, 3):
        for j in range(8):
            v = y - 460 + 130 * j
            u = ((t * 360 + 317 * j) % (w + 420)) - 280
            line(c, [(u, v), (u + 145, v)], C, 3, 0.28)
    elif i in (4, 5, 7):
        for j in range(22):
            u = (j * 1867 % w) + 8 * sin(t + j)
            v = h - (j * 117 + t * (33 + j)) % h
            dot(c, u, v, 1 + j % 6, W, 0.22)
