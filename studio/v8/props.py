"""Cục Lạ, three animated hand props. The local origin is the grip."""

import math
import cairocffi as ca

if __package__:
    from .ink import N, C, W, Y, R, src, line, poly, rect, dot, smooth
else:
    from ink import N, C, W, Y, R, src, line, poly, rect, dot, smooth


def _finish(c, fill, edge=N, width=3.5):
    c.close_path()
    src(c, fill)
    c.fill_preserve()
    c.set_line_width(width)
    src(c, edge)
    c.stroke()


def _leaf(c, x, y, baseline, color):
    """Curved block of pages or a single leaf pivoting on the binding."""
    c.move_to(0, -79)
    c.curve_to(x * 0.29, y - 8, x * 0.74, y - 6, x, y)
    c.line_to(x * 0.97, baseline)
    c.curve_to(x * 0.69, baseline - 4, x * 0.33, baseline - 5, 0, -16)
    _finish(c, color, "15365D", 2.6)


def _book(c, t):
    # Boards, blue cloth spine and cut page edges.
    for sign in (-1, 1):
        c.save()
        c.scale(sign, 1)
        c.move_to(-3, -76)
        c.curve_to(14, -86, 49, -88, 71, -81)
        c.line_to(70, -6)
        c.curve_to(43, -13, 24, -12, -3, 2)
        _finish(c, "126CDF", N, 5)
        _leaf(c, 64, -84, -14, C)
        _leaf(c, 61, -87, -20, "B3C9DE")
        _leaf(c, 57, -91, -25, "F3FAFF" if sign < 0 else W)
        poly(c, [(1, -78), (10, -84), (6, -25), (1, -18)], "D1E4F2")
        c.restore()
    # Printed science sketch, graphic rules and bookmark.
    rect(c, -47, -83, 30, 6, "196FBD")
    c.save()
    c.translate(-32, -55)
    for j in range(3):
        c.save()
        c.rotate(j * math.pi / 3 + 0.25)
        c.scale(1, 0.49)
        c.arc(0, 0, 16, 0, math.tau)
        c.restore()
        src(c, "0D66B4")
        c.set_line_width(2.4)
        c.stroke()
    dot(c, 0, 0, 4, "FF4D4D")
    c.restore()
    for j in range(4):
        line(
            c,
            [(15, -77 + 10 * j), (47 if j != 3 else 36, -79 + 10 * j)],
            "236AAE" if not j else C,
            5 if not j else 3,
        )
    poly(c, [(38, -28), (52, -27), (51, 6), (44, -2), (37, 5)], N)
    poly(c, [(40, -29), (50, -28), (49, 1), (44, -6), (39, 0)], R)
    # Turn from right to left. The reaching leaf stays anchored at the binding.
    phase = (t - 0.42) % 2.75
    if phase < 0.61:
        a = math.pi * smooth(phase / 0.61)
        x = 56 * math.cos(a)
        lift = math.sin(a)
        c.save()
        c.rectangle(-64, -105, 128, 96)
        c.clip()
        c.push_group()
        _leaf(c, x, -90 - 5 * lift, -25 - 13 * lift, "F5FAFF" if x > 0 else "D2E9FC")
        for j in range(3):
            line(
                c,
                [
                    (x * 0.24, -66 + j * 9 - 3 * lift),
                    (x * 0.82, -76 + j * 9 - 5 * lift),
                ],
                "7CAADA",
                2.6,
            )
        c.pop_group_to_source()
        c.paint_with_alpha(min(smooth(phase / 0.09), smooth((0.61 - phase) / 0.09)))
        c.restore()
    line(c, [(0, -78), (0, -15)], "123454", 3)


def _lens(c, t):
    c.rotate(0.255)
    # Handle and collar. The glass centre follows the handle axis.
    line(c, [(0, 6), (0, -49)], N, 23)
    line(c, [(0, 5), (0, -48)], "CE6C08", 15)
    line(c, [(-2, 5), (-2, -48)], Y, 11)
    line(c, [(-5, -8), (-5, -41)], "FFF4A9", 3)
    rect(c, -14, -53, 28, 17, N)
    rect(c, -10, -49, 20, 9, "90AFD3")
    rect(c, -9, -49, 7, 9, W)
    c.translate(0, -87)
    for r, col in [(46, N), (42, "B86B00"), (39, Y), (35, N)]:
        dot(c, 0, 0, r, col)
    c.save()
    c.arc(0, 0, 31, 0, math.tau)
    c.clip()
    g = ca.LinearGradient(0, -31, 0, 31)
    g.add_color_stop_rgba(0, 0.14, 0.68, 1, 0.94)
    g.add_color_stop_rgba(1, 0.025, 0.23, 0.51, 0.89)
    c.set_source(g)
    c.paint()
    q = 3 * math.sin(3.4 * t) + 80 * smooth(((t + 0.3) % 2.4 - 1.4) / 0.81)
    for offset, w, a in [(-14, 13, 0.78), (6, 4, 0.98)]:
        x = q + offset
        poly(c, [(x - 18, 34), (x, -34), (x + w, -34), (x + w - 18, 34)], "CAFBFF", a)
    c.restore()
    c.arc(0, 0, 28, 0.14, 1.55)
    src(c, C)
    c.set_line_width(3.8)
    c.stroke()
    c.arc(0, 0, 39.5, 2.92, 4.38)
    src(c, "FFF2A2")
    c.set_line_width(3.5)
    c.stroke()
    n = 8 + 4 * math.sin(t * 5)
    c.translate(24, -29)
    poly(c, [(0, -n), (2, -2), (n, 0), (2, 2), (0, n), (-2, 2), (-n, 0), (-2, -2)], W)


def _flask(c, t):
    # Round glass shoulder and cylindrical neck, one continuous silhouette.
    c.move_to(-14, -106)
    c.line_to(-14, -82)
    c.curve_to(-60, -65, -44, -4, 0, -4)
    c.curve_to(44, -4, 60, -65, 14, -82)
    c.line_to(14, -106)
    _finish(c, "A6E7FF", N, 5)
    rect(c, -10, -102, 19, 30, "3478AB")
    dot(c, 0, -44, 36, "235286")
    c.save()
    c.arc(0, -44, 35, 0, math.tau)
    c.clip()
    h = 4 * math.sin(t * 4)
    c.move_to(-39, -48 + h)
    c.curve_to(-12, -64 + h, 12, -43 - h, 39, -53 - h)
    c.line_to(39, -2)
    c.line_to(-39, -2)
    _finish(c, "0674C4", "63F5FF", 3)
    c.move_to(-39, -47 + h)
    c.curve_to(-8, -58 + h, 10, -39 - h, 39, -51 - h)
    c.curve_to(35, -31, 16, -14, -10, -17)
    c.line_to(-40, -17)
    c.close_path()
    src(c, "03CFF0")
    c.fill()
    c.restore()
    for j in range(7):
        v = (0.60 * t + j * 0.243) % 1
        x = (-12, 9, 0, 15, -7, -15, 7)[j] * (
            1 - 0.62 * smooth((v - 0.54) / 0.16)
        ) + 2 * math.sin(v * 9 + j)
        y = -22 - 75 * v
        r = (3.7 + j % 3) * min(smooth(v / 0.18), smooth((1 - v) / 0.15))
        dot(c, x, y, r, "CFFFFF")
        if r > 2:
            dot(c, x + 0.6, y + 0.3, r * 0.52, "05A8EE")
    line(c, [(-9, -99), (-9, -81)], W, 4)
    c.arc(0, -44, 32, 3.02, 4.14)
    src(c, W)
    c.set_line_width(5)
    c.stroke()
    dot(c, -28, -34, 3, W)
    for j in range(3):
        line(c, [(16, -60 + 10 * j), (25 - 4 * (j % 2), -60 + 10 * j)], W, 2.8)
    c.move_to(-18, -111)
    c.line_to(18, -111)
    c.line_to(18, -100)
    c.line_to(-18, -100)
    _finish(c, C, N, 4)
    line(c, [(-13, -106), (6, -106)], W, 3)


_PROPS = {"book": _book, "lens": _lens, "flask": _flask}


def draw(c, mode, t):
    c.save()
    try:
        c.new_path()
        c.set_line_join(ca.LINE_JOIN_ROUND)
        c.set_line_cap(ca.LINE_CAP_ROUND)
        _PROPS[mode](c, t)
    finally:
        c.restore()
