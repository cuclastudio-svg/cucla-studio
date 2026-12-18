"""Object-led cuts on the V12 clock. Only the illustration lives behind the lens."""

from bisect import bisect_right
from math import cos, exp, radians
import cairocffi as ca
import board, world, motion10, pacing9, pacing12, acting12
from motion10 import ramp

# mark, duration, curve, peak relative scale, track in stage units (not screen pixels)
GESTURES = [
    (0, 0.32, "pull", 1.13, 0, 19),
    (3.70, 0.43, "pull", 1.32, 91, -15),
    (4.44, 1.55, "brake", 1.12, -24, -6),
    (6, 0.35, "pull", 1.12, -24, -6),
    (8.60, 0.15, "snap", 1.08, 0, 0),
    (9.02, 0.38, "pull", 1.08, 0, 0),
    (12, 0.42, "pull", 1.19, -50, 70),
    (15, 1.75, "brake", 1.22, 25, 0),
    (16.75, 0.98, "pull", 1.22, 25, 0),
    (18.58, 1.49, "scurve", 1.24, 0, 0),
    (20.07, 0.68, "pull", 1.24, 0, 0),
    (22.4, 0.15, "snap", 1.16, -29, -9),
    (23.95, 0.68, "pull", 1.16, -29, -9),
    (25, 0.48, "pull", 1.28, 0, 84),
    (27.92, 1.38, "accelerate", 1.12, -9, 0),
    (29.30, 0.72, "pull", 1.12, -9, 0),
    (32.85, 2.45, "brake", 1.25, -58, 25),
    (35.30, 0.52, "pull", 1.25, -58, 25),
    (39, 0.72, "pull", 1.34, 55, 0),
    (41.72, 2.46, "brake", 1.23, -53, -20),
    (44.18, 0.82, "pull", 1.23, -53, -20),
    (45, 0.42, "pull", 1.3, 11, 52),
    (48.65, 2.35, "scurve", 1.21, 0, 0),
    (51, 0.59, "pull", 1.21, 0, 0),
    (51.86, 2.36, "scurve", 1.28, 0, 0),
    (54.22, 0.48, "pull", 1.28, 0, 0),
    (58, 0.43, "pull", 1.33, 68, 10),
    (60.48, 1.38, "brake", 1.15, 0, 20),
    (61.86, 0.48, "pull", 1.15, 0, 20),
    (64.16, 0.5, "accelerate", 1.25, 0, 0),
    (64.66, 0.49, "pull", 1.25, 0, 0),
    (67.4, 0.14, "snap", 1.12, 0, 0),
]
# Short, matched tracking through the cut, including object rotation.
WHIPS = [
    (12, 0, -1, 9),
    (15, -1, 0, -6),
    (25, 0, -1, 0),
    (32, -0.42, -0.48, 19),
    (45, 0.18, -1, -5),
]


def lens(fmt, i, t):
    s = t + board.CUTS[i]
    z, x, y, angle = motion10.camera(i, t)
    dx = dy = 0
    power = 1 if fmt == "short" else 0.73
    for at, d, curve, g, a, b in reversed(GESTURES):
        if s < at:
            continue
        u = min(1, (s - at) / d)
        k = {
            "brake": 1 - (1 - u) ** 2,
            "scurve": ramp(u),
            "pull": 1 - ramp(u),
            "accelerate": u**2,
            "snap": 1 - (1 - u) ** 4,
        }[curve]
        z *= 1 + power * (g - 1) * k
        dx, dy = power * k * a, power * k * b
        # Other moves return to the underlying camera.
        if s <= at + d:
            break
        z, x, y, angle = motion10.camera(i, t)
        dx = dy = 0
        break
    if 8.75 < s < 9.02:
        z *= 1 + 0.08 * power
    if 22.55 < s < 23.95:
        z *= 1 + 0.16 * power
        dx = -29 * power
        dy = -9 * power
    if 67.54 < s < 67.934:
        z *= 1 + 0.12 * power
    for at, h, v, deg in WHIPS:
        u = (s - at) / (0.215 if fmt == "short" else 0.27)
        if abs(u) < 1:
            weight = (1 - abs(u)) ** 3 * (1 if u < 0 else -1)
            dx += 370 * h * weight
            dy += 340 * v * weight
            angle += radians(deg) * weight
    if 20.066 <= s < 20.38 or 22.4 <= s < 22.71 or 64.2 <= s < 64.52:
        u = s - max(q for q in (20.066, 22.4, 64.2) if s >= q)
        dy += power * 19 * exp(-11 * u) * cos(41 * u)
    return z, x, y, angle, dx, dy


def shade(c, short):
    g = ca.LinearGradient(0, 0, 0 if short else 1920, 1920 if short else 0)
    stops = (
        [
            (0, 0.68),
            (280, 0.83),
            (480, 0.91),
            (555, 0.73),
            (645, 0.04),
            (815, 0),
            (1080, 0),
            (1220, 0.75),
            (1292, 0.96),
            (1465, 0.89),
            (1730, 0.77),
            (1920, 0.6),
        ]
        if short
        else [(0, 0.78), (510, 0.86), (790, 0.94), (995, 0.04), (1250, 0)]
    )
    for pos, a in stops:
        g.add_color_stop_rgba(pos / 1920, 0.018, 0.036, 0.104, a)
    c.set_source(g)
    c.paint()

    if not short:
        g = ca.LinearGradient(0, 0, 0, 235)
        for pos, a in [(0, 0.59), (0.54, 0.78), (1, 0)]:
            g.add_color_stop_rgba(pos, 0.018, 0.036, 0.104, a)
        c.set_source(g)
        c.paint()


def actor(c, mode, u):
    # Reaction arrives on a fast scale catch, still fully inside its V12 stage.
    p = (
        1
        - 0.28 * (1 - ramp(u / 0.14))
        - 0.053 * ramp((u - 0.19) / 0.24)
        + 0.053 * ramp((u - 0.47) / 0.45)
    )
    c.translate(240, 226)
    c.scale(p, p)
    c.translate(-240, -226)
    return acting12.draw(c, mode, u)


def render(fmt, index):
    w, h = board.FORMATS[fmt]
    s = index / 30
    i = bisect_right(board.CUTS, s) - 1
    t = s - board.CUTS[i]
    surf = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    c = ca.Context(surf)
    short = fmt == "short"
    if pacing12.is_lead(i, t):
        boxes = pacing9.lead(c, fmt, i, t, actor=actor)
    else:
        cx, cy, side = (512, 883, 782) if short else (1380, 585, 937)
        z, x, y, angle, dx, dy = lens(fmt, i, t)
        bg = 1.12 + 0.117 * (z - 1)
        c.save()
        c.translate(cx + dx * 0.12 + (350 - x) * 0.16, cy + dy * 0.1 + (350 - y) * 0.14)
        c.scale(bg, bg)
        c.translate(-cx, -cy)
        world.draw(c, i, t, w, h, cx, cy)
        c.restore()
        # Sub-frame shutter on fast travel only. Render native vector layers.
        travel = any(abs(s - q[0]) < 0.115 for q in WHIPS) or any(
            a < s < b
            for a, b in [
                (0.48, 1.12),
                (3.72, 4.09),
                (6.21, 6.74),
                (9.39, 9.94),
                (31.68, 32),
                (39.53, 39.89),
                (48.06, 48.46),
                (59.77, 60.2),
                (64.84, 65.22),
            ]
        )
        for dt, opacity in (
            [(-0.025, 0.19), (-0.012, 0.38), (0, 0.85)]
            if travel and t >= 0.03 and abs(s - 15) > 0.03
            else [(0, 1)]
        ):
            z, x, y, angle, dx, dy = lens(fmt, i, t + dt)
            if opacity < 1:
                c.push_group()
            c.save()
            c.translate(cx + dx, cy + dy)
            c.rotate(angle)
            c.scale(side * z / 700, side * z / 700)
            c.translate(-x, -y)
            pacing12.subject(c, i, t)
            c.restore()
            if opacity < 1:
                c.pop_group_to_source()
                c.paint_with_alpha(opacity)
        shade(c, short)
        boxes = board.frame(c, fmt, i, t, base={}, edit=pacing12)
    board.check(fmt, boxes)
    return surf, boxes
