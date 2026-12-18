"""Crossing action staged beside Cục Lạ. Camera and all holds use the parent clock."""

from math import sin, cos, pi
from ink import line, dot, smooth, N, W, Y, rect, label, poly
from dino33 import dinosaur, head, oval, shape, sprig


def body(c, b, u, t, x, y, size, mode, flip=False, bite=1, travel=None):
    c.save()
    c.translate(x, y)
    c.scale(-size if flip else size, size)
    c.translate(-887, -1241)
    dinosaur(c, mode, u, t, b["seconds"], bite=bite, travel=travel)
    c.restore()


def second(c, x, y, t, k, scale):
    c.save()
    c.translate(x + 580 * (1 - k), y + 8 * sin(3 * t) + 45 * (1 - k))
    c.scale(scale, scale)
    shape(
        c,
        "FF993F",
        (-24, 14),
        (15, 225, 290, 210, 820, 213),
        (820, 140),
        (185, 125, 143, 149, 36, -18),
    )
    shape(
        c,
        "FFDA7B",
        (-21, 23),
        (11, 182, 241, 223, 808, 208),
        (170, 182, 88, 142, 5, 17),
        width=0,
    )
    for i in range(4):
        oval(c, 121 + 45 * i, 117 + 10 * i, 10, 16, "CD5432")
    c.rotate(-0.14 + 0.04 * sin(t * 2))
    head(c, 0, 0, "walk", t)
    c.restore()


def tails(c, b, u, t):
    for i in range(3):
        size = 0.62 + 0.19 * i
        body(
            c,
            b,
            u,
            t + i * 1.5,
            938 + 102 * size,
            943 + 147 * i,
            size,
            "cross",
            True,
            travel=99,
        )


def phone(c, u, t):
    c.save()
    k = smooth(u / 0.10)
    c.translate(743 + 7 * sin(t * 67) * (1 - smooth(u / 0.21)), 973 + 350 * (1 - k))
    c.rotate(-0.09 + 0.06 * (1 - smooth(u / 0.23)) * sin(48 * t))
    c.scale(0.68 + 0.32 * k, 0.68 + 0.32 * k)
    rect(c, -139, -231, 278, 462, N)
    rect(c, -129, -221, 258, 442, Y)
    rect(c, -118, -207, 236, 414, "162B52")
    rect(c, -42, -194, 84, 10, N)
    label(c, "08:00", 0, -146, 29, W, "inter", 188, "m")
    dot(c, 0, -56, 57, "3578A1")
    dot(c, 0, -69, 20, W)
    oval(c, 0, -28, 35, 17, W)
    label(c, "SẾP", 0, 43, 49, Y, "black", 180, "m")
    if u < 0.2:
        for s in (1, -1):
            for j in (0, 1):
                a = 165 + j * 23 + 7 * sin(t * 21)
                line(c, [(s * a, -100), (s * (a + 13), -55), (s * a, -10)], N, 15)
                line(c, [(s * a, -100), (s * (a + 13), -55), (s * a, -10)], Y, 8)
    for i in range(13):
        y = 4 + 26 * abs(sin(2.8 * i + 12 * t) * cos(0.7 * i + 3 * t))
        line(c, [(-90 + i * 15, 131 - y), (-90 + i * 15, 131 + y)], "62E7BB", 8)
    c.restore()


def draw(c, b, u, t):
    n = int(b["beat_id"][1:])
    c.save()
    c.set_line_join(1)
    c.set_line_cap(1)
    if b.get("wide34"):
        avenue(c, b, u, t, n)
    elif n == 1:
        body(c, b, u, t, 1002, 1274, 1.18, "peek")
    elif n in (2, 3):
        if n == 2:
            rect(c, 487, 626, 216, 64, N)
            label(c, "CÔNG TY", 595, 658, 34, W, "black", 194, "m")
            rect(c, 573, 690, 14, 440, N)
        size = 0.82 + 0.18 * (smooth(u) if n == 3 else 1 - smooth(u))
        body(
            c,
            b,
            u,
            t,
            904,
            1240,
            size,
            "eat",
            bite=1 - 0.55 * smooth(u) if n == 3 else 1,
        )
    elif n == 4:
        body(c, b, u, t, 903 + 480 * 0.76, 1240, 1, "walk", travel=-480)
    elif n == 5:
        second(c, 700, 727, t, smooth((u - 0.17) / 0.14), 0.91)
        second(c, 610, 953, t + 0.84, smooth(u / 0.18), 1)
    elif n == 6:
        body(c, b, u, t, 830, 1210, 0.72, "cross", travel=117)
        body(c, b, u, t + 1, 1050, 1255, 0.89, "walk", travel=190)
    elif n == 7:
        tails(c, b, u, t)
    elif n == 8:
        body(c, b, u, t, 864, 1235, 0.86, "eat")
        for i in range(9):
            s = smooth((u - 0.23 - 0.044 * i) / 0.115)
            if s:
                c.save()
                c.translate(595 + 139 * (i % 3), 1038 + 81 * (i // 3) + 52 * (1 - s))
                c.scale(s * 0.69, s * 0.69)
                c.rotate(0.2 * sin(t + i))
                sprig(c, t * 0.27 + i)
                c.restore()
    elif n == 13:
        tails(c, b, u, t)
        phone(c, u, t)
    c.restore()


def avenue(c, b, u, t, n):
    if n in (1, 2, 3, 4, 6, 8):
        # Feet at the midline of the crossing. The snout stays above the office.
        mode = {1: "walk", 2: "eat", 3: "eat", 4: "walk", 6: "cross", 8: "eat"}[n]
        travel = {1: 94, 4: 925, 6: 285}.get(n, 0)
        k = 1.04 if n != 3 else 1.06
        x = {1: 696, 2: 602, 3: 658, 4: 602, 6: 925, 8: 754}[n]
        c.save()
        c.translate(x - k * travel * 0.76, 1168 + (32 if n in (3, 6) else 0))
        c.scale(k, k)
        c.translate(-887, -1241)
        dinosaur(
            c,
            mode,
            u,
            t,
            b["seconds"],
            travel=travel,
            bite=1 - 0.85 * smooth(u) if n == 3 else 1,
            adult=True,
        )
        c.restore()
        if n == 8:
            for i in range(9):
                k = smooth((u - 0.18 - i * 0.047) / 0.12)
                if k:
                    c.save()
                    c.translate(463 + 148 * (i % 3), 1103 + 76 * (i // 3))
                    c.scale(0.74 * k, 0.74 * k)
                    sprig(c, t * 0.3 + i)
                    c.restore()
    elif n == 5:
        second(c, 720, 608, t, smooth((u - 0.16) / 0.15), 1.28)
        second(c, 465, 842, t + 0.86, smooth(u / 0.17), 1.6)
    elif n in (7, 13):
        for i in range(3):
            body(
                c,
                b,
                u,
                t + i,
                890 + 128 * i,
                1012 + i * 85,
                1.04 + 0.23 * i,
                "cross",
                True,
                travel=115,
            )
        if n == 13:
            phone(c, u, t)
