"""Apparent-size shots. The middle diagram is deliberately not to scale."""

from ink import *
from math import sin, cos, tau, pi, exp
from random import Random
import earth, world


def sun(c, x, y, r, t):
    glow(c, x, y, r * 2.1, "FF942C", 0.72)
    dot(c, x, y, r + 3, "FF9B24")
    g = ca.RadialGradient(x - r * 0.21, y - r * 0.18, 0, x, y, r)
    for q, col in [(0, "FFFFDD"), (0.55, "FFE275"), (0.94, "FFAE26"), (1, "FF7622")]:
        g.add_color_stop_rgb(q, *rgb(col))
    c.arc(x, y, r, 0, tau)
    c.set_source(g)
    c.fill()
    for j in range(25):
        a = j * tau / 25 + 0.05 * t
        c.save()
        c.translate(x, y)
        c.rotate(a)
        c.arc(r - 4, 0, r * (0.038 + 0.018 * sin(t * 2 + j)), -1.4, 1.5)
        c.set_line_width(3)
        src(c, "FFF6AA", 0.9)
        c.stroke()
        c.restore()
    rng = Random(541)
    for j in range(74):
        a = rng.random() * tau + 0.08 * t
        d = rng.random() ** 0.5 * r * 0.9
        dot(
            c,
            x + cos(a) * d,
            y + sin(a) * d,
            r * rng.uniform(0.012, 0.064),
            "F0780A",
            0.15,
        )


def moon(c, x, y, r, t):
    c.save()
    c.translate(x, y)
    c.scale(r / 100, r / 100)
    dot(c, 0, 0, 101, "BCE6FF")
    dot(c, 0, 0, 100, "3D5079")
    c.arc(0, 0, 100, 0, tau)
    c.clip()
    dot(c, -24, -18, 104, "839FC4")
    dot(c, -45, -37, 102, "BCD0E6")
    c.rotate(0.03 * t)
    for x, y, r in [
        (-41, -44, 24),
        (21, -65, 10),
        (6, 31, 27),
        (48, -16, 15),
        (-70, 15, 13),
        (-44, 61, 7),
        (-24, -6, 6),
        (34, 16, 4),
        (-68, -12, 4),
    ]:
        dot(c, x - 2, y - 2, r, "E5F1FF", 0.52)
        dot(c, x, y, r, "3A5279", 0.52)
        dot(c, x + 3, y + 3, r * 0.75, "879FC1", 0.64)
    c.restore()


@cache(1)
def space():
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1520, 2300)
    c = ca.Context(s)
    rect(c, 0, 0, 1520, 2300, "060D26")
    glow(c, 520, 830, 760, "154168", 0.83)
    glow(c, 1180, 1150, 620, "632B89", 0.66)
    rng = Random(833)
    for j in range(980):
        x = rng.randrange(1520)
        y = rng.randrange(2300)
        dot(c, x, y, rng.uniform(0.4, 2.5), W, rng.uniform(0.23, 0.97))
    return s


def _pair(action, u):
    # Match the apparent-size demonstration to the real sky. Grow both
    # discs together only after the Moon has cleared the presenter's head.
    dx = {
        "crescent": -177 + 135 * smooth(u),
        "apparent": -403 + 361 * smooth((u - 0.19) / 0.78),
        "cover": -42 + 41 * smooth(u / 0.86),
        "corona": -1 + 2 * u,
        "filter": 1 + 62 * smooth(u),
    }[action]
    near = (
        0
        if action in ("crescent", "apparent")
        else (smooth(u / 0.86) if action == "cover" else 1)
    )
    return 688, 710 + near * 61, 109 + near * 46, dx


def _glasses(u):
    return 717, 1109 + 90 * (1 - punch(u / 0.36))


def target(action, u):
    """World-space gaze point, before camera zoom."""
    if action == "size":
        follow = smooth((u - 0.5) / 0.23)
        return (696 - 416 * follow, 784 - 109 * follow)
    if action == "distance":
        return (803 - (220 - 41 * smooth(u)) * smooth((u - 0.33) / 0.32), 686)
    x, y, r, dx = _pair(action, u)
    if action == "apparent":
        return (x + dx, y)
    if action == "filter":
        gx, gy = _glasses(u)
        k = smooth(u / 0.23)
        return (x + (gx - x) * k, y + (gy - y) * k)
    if action == "corona":
        a = pi + 0.96 * pi * smooth(u)
        return x + (r + 5) * cos(a), y + (r + 5) * sin(a)
    return x + r - 9, y


def _reflection(c, t, delta, r):
    # The visible sliver travels to the opposite side of the lake at egress.
    # Ripple phase and stellar texture both use episode time across hard cuts.
    k = smooth((abs(delta) - 2) / (r * 0.69))
    centre = 647 - 47 * max(-1, min(1, delta / 74))
    for j in range(22):
        y = 1134 + j * 5.1
        wave = sin(t * 2.1 + 3.71 * j)
        x = centre + wave * (10 + 0.8 * j) - j * 0.9
        w = (15 + 1.9 * j) * (0.67 + 0.27 * cos(t * 3.1 + j * 6.78))
        for hue, intensity in [("FFCD8A", 0.74 * k), ("AECCFF", 0.13 * (1 - k))]:
            line(
                c,
                [(x - w, y), (x + w, y)],
                hue,
                2 + j % 3,
                intensity * (0.78 + 0.21 * wave),
            )


def _note(c):
    for y, text in [(1170, "Minh họa không"), (1212, "theo tỉ lệ")]:
        label(c, text, 705, y, 34, "C6D6FF", "inter", 348, "m", 3)


def orbit(c, action, t, u, shift):
    c.save()
    c.set_source_surface(space(), -220 + shift * 0.22, -190)
    c.get_source().set_extend(ca.EXTEND_REFLECT)
    c.paint()
    c.restore()
    for j in range(13):
        world.star(
            c,
            ((j * 657 + 27 * t) % 1350) - 115,
            340 + j * 111,
            7 + 5 * sin(t + j),
            C if j % 2 else W,
            0.82,
        )
    if action == "size":
        x, y, r = 696, 784, 161 + 13 * smooth(u)
        sun(c, x, y, r, t)
        moon(c, 280, 675, 42, t)
        for cx, cy, radius, color, width in [(x, y, r - 3, N, 5), (280, 675, 41, N, 3)]:
            line(c, [(cx - radius, cy), (cx + radius, cy)], color, width, 0.8)
            for end in (cx - radius, cx + radius):
                line(c, [(end, cy - 9), (end, cy + 9)], color, width)
        label(c, "MẶT TRĂNG", 280, 777, 36, W, "bold", 315, "m", 4)
        label(c, "MẶT TRỜI", x, 1020, 43, W, "bold", 324, "m", 4)
        _note(c)
        return x, y
    elif action == "distance":
        y = 686
        sun(c, 238, y, 86, t)
        mx = 583 + 41 * smooth(u)
        moon(c, mx, y, 32, t)
        c.save()
        c.translate(803, y)
        c.scale(0.284, 0.284)
        earth._globe(c, t)
        c.restore()
        for j, (xa, col) in enumerate([(238, Y), (mx, C)]):
            yy = 802 + j * 69
            xx = xa + (803 - xa) * smooth(u * 3.6 - 0.47 * j)
            line(c, [(xa, yy - 15), (xa, yy), (xx, yy), (xx, yy - 15)], col, 6)
            dot(c, xx, yy, 7, col)
        label(c, "TRÁI ĐẤT", 745, 950, 36, W, "bold", 240, "m", 4)
        _note(c)
        return 238, y
    elif action == "apparent":
        x, y, r, delta = _pair(action, u)
        sun(c, x, y, r, t)
        for cx, col in [(x, Y), (x + delta, C)]:
            if col == C:
                # Cover the rear guide as well as the Sun.
                moon(c, cx, y, (r + 3) / 1.01, t)
            for j in range(24):
                a = j * pi / 12 + 0.18 * t
                c.arc(cx, y, r + 12, a, a + 0.15)
                src(c, col, 0.96 * (1 - smooth((u - 0.85) / 0.15)))
                c.set_line_width(4)
                c.stroke()
        for yy, text in [(1008, "GÓC NHÌN TỪ"), (1064, "TRÁI ĐẤT")]:
            label(c, text, 705, yy, 38, W, "bold", 346, "m", 4)
        return x, y


def eclipse(c, action, t, u):
    x, y, r, delta = _pair(action, u)
    total = exp(-abs(delta) / (r * 0.115))
    _reflection(c, t, delta, r)
    glow(c, x, y, r * 2.65, "A6EAFF", 0.28 + 0.51 * total)
    for j in range(64):
        a = j * tau / 64 + 0.03 * t
        k = r * (1.34 + 0.16 * sin(j * 13 + t) + 0.20 * cos(2 * a))
        line(
            c,
            [(x + cos(a) * r, y + sin(a) * r), (x + cos(a) * k, y + sin(a) * k)],
            "C8F6FF",
            3 + j % 7,
            0.13 * total,
        )
    for i in [29, 16, 7, 3]:
        c.arc(x, y, r + 6, 0, tau)
        src(c, W, total * (0.17 if i > 8 else 0.91))
        c.set_line_width(i)
        c.stroke()
    sun(c, x, y, r, t)
    for j in range(12):
        a = j * tau / 12 + 0.08 * t
        outer = r * 1.27 + r * 0.36 * sin(7 * a + t * 0.53) ** 2
        poly(
            c,
            [
                (x + (r + 5) * cos(a - 0.14), y + (r + 5) * sin(a - 0.14)),
                (x + outer * cos(a), y + outer * sin(a)),
                (x + (r + 5) * cos(a + 0.14), y + (r + 5) * sin(a + 0.14)),
            ],
            W,
            total * 0.25,
        )
    dot(c, x + delta, y, r + 3, "080F23")
    if 3 < abs(delta) < 42:
        edge = x + r if delta < 0 else x - r
        glint = smooth((abs(delta) - 3) / 6) * exp(-(((abs(delta) - 11) / 8) ** 2))
        glow(c, edge, y, 93, W, 0.9 * glint)
        world.star(c, edge, y, 60 * glint)
    if action == "filter":
        c.save()
        c.translate(*_glasses(u))
        c.rotate(-0.08)
        c.scale(0.59, 0.59)
        for s in [-1, 1]:
            poly(
                c,
                [(s * 185, -65), (s * 303, -92), (s * 310, -62), (s * 206, 10)],
                "F5781C",
            )
        poly(
            c,
            [
                (-224, -70),
                (224, -70),
                (203, 65),
                (58, 65),
                (0, 13),
                (-58, 65),
                (-203, 65),
            ],
            Y,
        )
        for x in [-120, 120]:
            rect(c, x - 73, -44, 146, 78, "0A142B")
            poly(
                c, [(x - 63, 28), (x - 25, -37), (x + 16, -37), (x - 22, 28)], "2B4665"
            )
        c.restore()
    return _pair(action, u)[:2]
