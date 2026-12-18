"""V8.2 comic actions. Each grip sits at the local origin."""

import math
import cairocffi as ca

if __package__:
    from .ink import N, C, W, Y, src, line, poly, dot, smooth
    from .props import _finish
else:
    from ink import N, C, W, Y, src, line, poly, dot, smooth
    from props import _finish


def _apple(c, t):
    c.move_to(1, -68)
    c.curve_to(-22, -85, -48, -65, -42, -38)
    c.curve_to(-37, -12, -25, 1, -9, -6)
    c.curve_to(1, -12, 9, 1, 24, -9)
    c.curve_to(44, -23, 50, -65, 26, -73)
    c.curve_to(18, -76, 6, -72, 1, -68)
    _finish(c, "F82A44", N, 5)
    c.move_to(-32, -23)
    c.curve_to(0, -5, 38, -40, 30, -68)
    c.curve_to(47, -52, 33, -3, 13, -9)
    c.curve_to(-10, -18, -13, 3, -32, -23)
    src(c, "B60939")
    c.fill()
    line(c, [(-10, -62), (0, -60), (9, -64)], "870F26", 4)
    line(c, [(0, -62), (-3, -80), (-10, -89)], N, 8)
    line(c, [(0, -64), (-3, -80), (-10, -89)], "945320", 3)
    c.save()
    c.translate(-1, -78)
    c.rotate(0.085 * math.sin(t * 6))
    c.move_to(0, 0)
    c.curve_to(4, -21, 17, -19, 37, -22)
    c.curve_to(29, -4, 21, 4, 0, 0)
    _finish(c, "63ED69", N, 3.5)
    line(c, [(3, -2), (22, -13)], "10875A", 3)
    c.restore()
    c.move_to(-31, -45)
    c.curve_to(-30, -55, -24, -62, -17, -62)
    src(c, W)
    c.set_line_width(6)
    c.stroke()
    dot(c, -30, -35, 3, "FFAE9B")
    r = 2 + 7 * math.sin(t * 3) ** 8
    c.translate(20, -57)
    poly(c, [(0, -r), (2, -2), (r, 0), (2, 2), (0, r), (-2, 2), (-r, 0), (-2, -2)], W)


def _oval(c, x, y, w, h, col):
    c.save()
    c.translate(x, y)
    c.scale(w, h)
    dot(c, 0, 0, 1, col)
    c.restore()


def _coffee(c, t):
    for i in range(2):
        v = (t * 0.74 + i * 0.48) % 1
        x = 29 + i * 19 + 7 * math.sin(6 * v)
        y = -63 - 47 * v
        c.move_to(x, y)
        c.curve_to(x + 20, y - 11, x - 17, y - 20, x + 2, y - 33)
        src(c, "DBFEFF", 0.87 * math.sin(math.pi * v))
        c.set_line_width(5)
        c.stroke()
    for color, width in [(N, 18), (C, 10)]:
        c.move_to(25, -33)
        c.curve_to(-11, -46, -10, 10, 25, 8)
        src(c, color)
        c.set_line_width(width)
        c.stroke()
    c.move_to(18, -51)
    c.line_to(21, 8)
    c.curve_to(24, 25, 79, 25, 82, 6)
    c.line_to(85, -51)
    _finish(c, "25D7FE", N, 5)
    c.move_to(27, 11)
    c.curve_to(61, 13, 75, -3, 75, -46)
    c.line_to(82, -47)
    c.line_to(79, 7)
    c.curve_to(75, 20, 38, 20, 27, 11)
    src(c, "087DC8")
    c.fill()
    line(c, [(27, -34), (29, -11)], "E4FFFF", 4)
    _oval(c, 51, -51, 36, 12, N)
    _oval(c, 51, -51, 32, 9, "EDFFFF")
    _oval(c, 51, -49, 29, 6, "672A21")
    # Overlapping, staggered parabolic arcs with a short liquid tongue.
    for i, (x, height) in enumerate([(65, 56), (48, 35), (73, 28)]):
        v = (t * 1.16 + 0.72 - i * 0.115) % 1
        p = 4 * v * (1 - v)
        xx = x + (i - 1) * 12 * math.sin(math.tau * v)
        yy = -50 - height * p
        r = (7 - i) * min(1, p * 3)
        if v < 0.38:
            w = 8 * (1 - smooth(v / 0.38))
            c.move_to(x - w, -49)
            c.curve_to(x, -55, xx - w, yy + 3, xx, yy)
            c.curve_to(xx + w, yy + 5, x, -55, x + w, -49)
            src(c, "672A21")
            c.fill()
        dot(c, xx, yy, r, "642621")
        dot(c, xx - 0.4 * r, yy - 0.35 * r, 0.52 * r, "EB9856")
    bolt = [(49, -33), (66, -33), (55, -19), (65, -19), (43, 5), (48, -11), (38, -11)]
    poly(c, bolt, Y)
    line(c, bolt + [bolt[0]], N, 2.5)


def _fan(c, t):
    line(c, [(3, 1), (8, -47)], N, 24)
    line(c, [(3, 1), (8, -47)], Y, 15)
    line(c, [(0, -10), (3, -39)], W, 3)
    for j in range(3):
        v = (t * 2.5 + j * 0.31) % 1
        x = -30 - 43 * v
        y = -98 + j * 20 + 3 * math.sin(math.tau * v)
        length = (36 - j * 3) * math.sin(math.pi * v)
        line(
            c,
            [(x, y), (x - length, y + 3 - j * 3)],
            "81F8FF",
            4.6,
            math.sin(math.pi * v),
        )
    c.translate(6, -81)
    for r, h in [(50, N), (46, C), (41, N), (37, "154677")]:
        dot(c, 0, 0, r, h)
    c.save()
    c.rotate(-t * 12.3)
    for j in range(3):
        c.rotate(math.tau / 3)
        c.move_to(-5, -6)
        c.curve_to(-8, -16, -4, -32, 6, -33)
        c.curve_to(17, -33, 29, -19, 25, -14)
        c.curve_to(23, -9, 13, -15, 6, -4)
        _finish(c, "F7FFFF", N, 2.5)
        poly(c, [(6, -30), (0, -21), (-1, -12), (5, -22)], C)
        c.arc(0, 0, 38, 0.35, 1.18)
        src(c, W, 0.89)
        c.set_line_width(2.8)
        c.stroke()
    c.restore()
    dot(c, 0, 0, 12, N)
    dot(c, 0, 0, 8, Y)
    dot(c, -2, -2, 3, W)
    c.arc(0, 0, 44, 3.55, 4.63)
    src(c, W)
    c.set_line_width(3)
    c.stroke()


_PROPS = {"apple": _apple, "coffee": _coffee, "fan": _fan}


def draw(c, mode, t):
    c.save()
    try:
        c.new_path()
        c.set_line_cap(ca.LINE_CAP_ROUND)
        c.set_line_join(ca.LINE_JOIN_ROUND)
        _PROPS[mode](c, t)
    finally:
        c.restore()
