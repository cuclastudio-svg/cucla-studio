"""V9 automotive insert. An ignition fault does not empty the fuel tank."""

from math import cos, sin, pi, tau, exp
import cairocffi as ca

if __package__:
    from .ink import N, W, C, Y, R, dot, line, glow, src, rgb, label, rect, poly
else:
    from ink import N, W, C, Y, R, dot, line, glow, src, rgb, label, rect, poly


def _ring(c, r, width, color, start=0, end=tau, opacity=1):
    c.arc(350, 350, r, start, end)
    c.set_line_width(width)
    src(c, color, opacity)
    c.stroke()


def _metal(c, x, y, r):
    g = ca.LinearGradient(x - 0.45 * r, y - r, x + 0.45 * r, y + r)
    for k, h in [
        (0, "D3F4FF"),
        (0.19, "456281"),
        (0.42, "132C4D"),
        (0.54, "8BAFD0"),
        (0.58, "E3FBFF"),
        (0.86, "244467"),
        (1, "0D172B"),
    ]:
        g.add_color_stop_rgb(k, *rgb(h))
    c.arc(x, y, r, 0, tau)
    c.set_source(g)
    c.fill()


def _pump(c):
    c.save()
    c.translate(344, 239)
    glow(c, 0, 0, 94, C, 0.27)
    rect(c, -46, -39, 72, 87, W)
    rect(c, -38, -47, 56, 12, W)
    dot(c, -38, -39, 8, W)
    dot(c, 18, -39, 8, W)
    rect(c, -35, -35, 50, 32, N)
    rect(c, -31, -31, 42, 24, C)
    poly(c, [(-31, -31), (-11, -31), (-26, -7), (-31, -7)], "BCF5FF")
    line(c, [(-51, 46), (31, 46)], W, 11)
    c.move_to(23, 1)
    c.curve_to(55, -3, 27, 31, 49, 31)
    c.curve_to(69, 31, 58, 2, 58, -21)
    c.line_to(42, -39)
    src(c, W)
    c.set_line_width(9)
    c.stroke()
    line(c, [(49, -29), (49, -19), (57, -13)], W, 9)
    c.restore()


def _fault(c, t):
    c.save()
    c.translate(350, 503)
    c.scale(1, 0.57)
    dot(c, 0, 0, 119, "2D435E")
    dot(c, 0, 0, 115, "050E20")
    c.scale(1, 1 / 0.57)
    k = max(0, t - 0.15)
    # A single sharp warning onset, then a soft breathing glow.
    light = 0 if t < 0.15 else 0.82 + 0.18 * cos(k * 6.3)
    glow(c, 0, 0, 122, "FF162E", light * 0.67)
    c.set_line_join(ca.LINE_JOIN_ROUND)
    outline = [
        (-47, -19),
        (-31, -19),
        (-21, -31),
        (23, -31),
        (23, -20),
        (39, -20),
        (39, -4),
        (48, -4),
        (56, -15),
        (64, -15),
        (64, 24),
        (55, 24),
        (47, 15),
        (39, 15),
        (39, 30),
        (-16, 30),
        (-27, 17),
        (-47, 17),
        (-47, -19),
    ]
    for color, wd, alpha in [
        ("5E2336", 10, 1),
        ("FD183E", 14, light),
        ("FF6C58", 8, light),
    ]:
        for pts in (
            outline,
            [(-16, -44), (15, -44)],
            [(0, -44), (0, -31)],
            [(-62, -15), (-62, 14)],
            [(-62, -1), (-47, -1)],
        ):
            line(c, pts, color, wd, alpha)
    c.restore()


def draw(c, t):
    c.save()
    c.new_path()
    c.set_line_cap(ca.LINE_CAP_ROUND)
    dot(c, 350, 358, 329, "020717", 0.76)
    _metal(c, 350, 350, 325)
    dot(c, 350, 350, 309, N)
    _ring(c, 313, 2, W, opacity=0.57)
    _ring(c, 302, 3, "739CBD", opacity=0.64)
    for j in range(96):
        a = tau * j / 96
        _ring(c, 294, 6, "688AA9", a, a + 0.011, 0.68)
    _ring(c, 286, 3, "447BA5")
    g = ca.RadialGradient(350, 418, 45, 350, 350, 284)
    for k, h in [(0, "19345C"), (0.75, "0C1D37"), (1, "050A17")]:
        g.add_color_stop_rgb(k, *rgb(h))
    c.arc(350, 350, 284, 0, tau)
    c.set_source(g)
    c.fill()
    a0, a1 = pi + 0.14, tau - 0.14
    c.set_line_cap(ca.LINE_CAP_BUTT)
    for j in range(32):
        a = a0 + j * (a1 - a0) / 32
        col = R if j < 4 else "40F5B1" if j >= 28 else C
        _ring(c, 243, 25, col, a + 0.005, a + (a1 - a0) / 32 - 0.005)
        _ring(c, 253, 3, W, a + 0.005, a + (a1 - a0) / 32 - 0.005, 0.61)
    for j in range(41):
        a = a0 + j * (a1 - a0) / 40
        r = 177 if j % 10 == 0 else 193 if j % 5 == 0 else 205
        line(
            c,
            [
                (350 + r * cos(a), 350 + r * sin(a)),
                (350 + 221 * cos(a), 350 + 221 * sin(a)),
            ],
            W if j % 5 == 0 else "92B6D6",
            8 if j % 10 == 0 else 3.5,
        )
    glow(c, 581, 373, 71, "34F0B6", 0.38 + 0.09 * sin(4 * t))
    label(c, "E", 120, 375, 69, R, "black", 80, "m")
    label(c, "F", 580, 375, 69, "55FFC1", "black", 80, "m")
    c.set_line_cap(ca.LINE_CAP_ROUND)
    _pump(c)
    _fault(c, t)
    # Locked at the end stop, with a short mechanical shiver on ignition.
    k = max(0, t - 0.15)
    c.save()
    c.translate(350, 350)
    c.rotate(a1 - 0.022 * exp(-5 * k) * sin(32 * k) ** 2)
    poly(c, [(-60, -16), (259, -4), (261, 7), (-60, 21)], N)
    poly(c, [(-54, -12), (255, -2), (255, 2), (-54, 12)], Y)
    poly(c, [(-54, 0), (255, 0), (255, 2), (-54, 12)], "EC8303")
    c.restore()
    dot(c, 350, 350, 47, N)
    _metal(c, 350, 350, 39)
    dot(c, 350, 350, 28, "0D1D34")
    _ring(c, 21, 2, "466687")
    for j in range(2):
        a = -2.68 + j * pi + t * 0.43
        _ring(c, 320, 3, "E4FCFF", a, a + 0.5, 0.88)
    c.restore()
