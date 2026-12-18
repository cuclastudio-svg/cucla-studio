"""Relative atmospheric pressure and a simplified visible-light scattering diagram."""

from ink import *
from math import sin, cos, pi


def dial(c, i, t):
    x0 = y0 = 350
    dot(c, 355, 362, 318, N, 0.65)
    dot(c, 350, 350, 316, "617697")
    dot(c, 350, 350, 310, "182D4C")
    dot(c, 350, 350, 298, N)
    dot(c, 350, 350, 272, "0F1C36")
    for a in range(4):
        z = a * pi / 2 + pi / 4
        x, y = 350 + 284 * cos(z), 350 + 284 * sin(z)
        dot(c, x, y, 8, "809EB4")
        line(c, [(x - 4, y + 3), (x + 4, y - 3)], N, 3)
    val = 100 - 21 * smooth((t - 1.1) / 0.94)
    a = pi * 0.88
    sweep = pi * 1.24
    for r, end, k, wd in [
        (229, 100, "37465E", 24),
        (229, val, C, 24),
        (229, 23, R, 24),
    ]:
        c.arc(x0, y0, r, a, a + end / 100 * sweep)
        src(c, k)
        c.set_line_width(wd)
        c.stroke()
    for j in range(51):
        z = a + sweep * j / 50
        u, v = cos(z), sin(z)
        r = 181 if j % 5 == 0 else 197
        line(
            c,
            [(350 + u * r, 350 + v * r), (350 + u * 208, 350 + v * 208)],
            W if j % 5 == 0 else "96AEC4",
            5 if j % 5 == 0 else 3,
        )
    z = a + sweep * val / 100
    c.save()
    c.translate(350, 350)
    c.rotate(z)
    poly(c, [(-38, 10), (246, 0), (-38, -11)], Y)
    poly(c, [(-38, 11), (246, 0), (-38, 0)], "ED8904")
    c.restore()
    dot(c, 350, 350, 35, "0C1322")
    dot(c, 350, 350, 27, "839AB9")
    dot(c, 350, 350, 18, "26385C")
    label(c, f"{round(val)}%", 350, 462, 82, Y, "black", 282, "m")
    label(c, "SO VỚI BAN ĐẦU", 350, 542, 25, W, "inter", 284, "m")
    for j in range(2):
        a1 = t * 0.3 + j * pi
        c.arc(350, 350, 330, a1, a1 + 1.1)
        src(c, C, 0.72)
        c.set_line_width(4)
        c.stroke()


def scatter(c, i, t, staged=False):
    glow(c, 135, 159, 135, Y, 0.86)
    for j in range(12):
        a = pi * j / 6 + t * 0.17
        line(
            c,
            [
                (135 + 94 * cos(a), 159 + 94 * sin(a)),
                (135 + 117 * cos(a), 159 + 117 * sin(a)),
            ],
            Y,
            8,
        )
    dot(c, 135, 159, 78, "FFA21A")
    dot(c, 131, 155, 72, Y)
    dot(c, 120, 144, 53, "FFEA83")

    def ray(p, q, col, width, phase):
        u, v = p
        dx, dy = q[0] - u, q[1] - v
        l = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        c.save()
        c.translate(u, v)
        c.rotate(a)
        line(c, [(0, 0), (l - 10, 0)], "044783", width + 6, 0.43)
        line(c, [(0, 0), (l - 10, 0)], col, width, 0.96)
        poly(c, [(l - 24, -13), (l + 2, 0), (l - 24, 13)], col)
        f = (t * 1.54 + phase) % 1
        line(c, [(f * (l - 61), 0), (f * (l - 61) + 34, 0)], W, 5)
        c.restore()

    m = (386 + 7 * cos(t * 2), 325 + 4 * sin(t * 3))
    if not staged or t >= 1:
        ray((239, 224), m, Y, 10, 0)
    for j, (x, y) in enumerate([(614, 91), (657, 400), (149, 523), (445, 642)]):
        if not staged or t >= 2.2 + j * 0.09:
            ray(m, (x, y), "68EEFF", 11, j * 0.31)

    def pair(x, y, r, a):
        c.save()
        c.translate(x, y)
        c.rotate(a)
        for d in (-r * 0.8, r * 0.8):
            dot(c, d, 0, r + 4, "0A2554")
            dot(c, d, 0, r, "2165E7")
            dot(c, d - r * 0.13, -r * 0.19, r * 0.72, "539EFF")
            dot(c, d - r * 0.29, -r * 0.29, r * 0.25, W)
        c.restore()

    pair(*m, 38, t * 0.48)
    pair(294, 588 + 5 * sin(t * 3), 24, -t * 0.47)
    pair(533, 207 + 6 * cos(t * 3), 22, t * 0.67)
    pair(123, 371 + 7 * sin(t), 22, t * 0.32)
    rect(c, 315, 211, 109, 52, N)
    label(c, "N₂", 369, 237, 41, W, "bold", 92, "m")
