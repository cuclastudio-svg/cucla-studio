"""Four-second physical comedy beats on the V8.1 actor, in a 480 px square."""

from math import sin, cos, pi, exp
import cairocffi as ca
import avatar as a
from ink import line, dot, poly

MODES = ("sneeze", "tiptoe", "panic")
B = a._pulse
S = a._step


def tube(c, points, width=31):
    for color, w, dx in ((a.INK, width, 0), (a.STEEL, width - 10, 0), (a.ICE, 7, -4)):
        line(c, [(x + dx, y) for x, y in points], color, w)


def drop(c, x, y, r, tilt):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(r, r)
    a.path(
        c,
        "33CAFF",
        [
            (0, -2.1),
            (-0.1, -1.5, -1, -0.6, -1, 0),
            (-1, 1.4, 1, 1.4, 1, 0),
            (0.95, -0.8, 0.21, -1.35, 0, -2.1),
        ],
        0.25,
    )
    dot(c, -0.35, -0.06, 0.28, a.ICE)
    c.restore()


def palm(c, x, y, angle):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    points = [
        (-18, -13, -33, -40),
        (-7, -20, -14, -58),
        (7, -19, 9, -61),
        (18, -11, 31, -47),
        (24, 2, 46, -12),
    ]
    for color, radius in [(a.INK, 11), (a.LIGHT, 6)]:
        dot(c, 0, -2, 29 if color == a.INK else 24, color)
        for sx, sy, ex, ey in points:
            line(c, [(sx, sy), (ex, ey)], color, 2 * radius)
    line(c, [(-13, -8), (2, -12), (15, -6)], a.STEEL, 5)
    line(c, [(11, -2), (4, 8), (6, 14)], a.STEEL, 4)
    c.restore()


def cloth(c, x, y, t, f):
    c.save()
    c.translate(x, y)
    c.rotate(0.13 * sin(t * 5) - 0.48 * f)
    a.path(
        c,
        "9FDDFF",
        [(-10, -66), (46, -37), (22, -1), (43, 49), (-12, 39), (-32, 14)],
        6,
    )
    a.path(
        c,
        a.ICE,
        [(-55, -34), (-18, -76), (25, -41), (9, -6), (18, 54), (-38, 36), (-23, 2)],
        5,
    )
    poly(c, [(-49, -34), (-17, -42), (-4, -6), (-14, -23)], "9FDDFF")
    poly(c, [(-31, 32), (-9, 8), (12, 48)], "B5E7FF")
    c.restore()


def legs(c, mode, phase, base, impact):
    # Feet are drawn outside the torso transform. The planted toe skims y=436.
    for sign in (-1, 1):
        x = 210 + sign * 42
        y = base + 54
        if mode == "sneeze":
            ankle = (210 + sign * (64 + 14 * impact), 418)
            knee = (x + sign * (20 + 16 * impact), 388)
            angle = -0.07 * sign
        else:
            u = phase + (pi if sign < 0 else 0)
            swing = max(0, sin(u))
            if mode == "tiptoe":
                ankle = (x + sign * (46 - 42 * cos(phase)), 403 - 46 * swing)
                knee = (
                    x + sign * (22 - 20 * cos(phase)) + 23 * swing,
                    373 - 34 * swing,
                )
                angle = 0.64 - 1.06 * swing
            else:
                ankle = (x + sign * (68 + 44 * cos(phase)), 416 - 75 * swing)
                knee = (
                    x + sign * (33 + 23 * cos(phase)) + 34 * swing,
                    373 - 42 * swing,
                )
                angle = 0.06 + 1.05 * cos(u) - 0.32 * swing
                ankle = (
                    ankle[0],
                    min(ankle[1], 432 - 31 * abs(sin(angle)) - 15 * cos(angle)),
                )
        tube(c, [(x, y), knee, ankle], 35)
        a.foot(c, *ankle, angle)


def draw(c, mode, t):
    if mode not in MODES:
        raise ValueError(mode)
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    if mode == "sneeze":
        # A false start, full intake, snap and a smaller delayed rebound.
        beat = t - 1.8
        draw_in = 0.53 * B(t - 0.64, 0.22) + 0.99 * B(t - 1.44, 0.36)
        hit = B(beat, 0.148) + 0.42 * B(beat - 0.41, 0.11)
        base = 289 - 16 * draw_in + 24 * hit + 3 * sin(t * 5)
        lean = -0.51 * draw_in + 0.67 * hit + 0.065 * sin(t * 4)
        gx, gy = 8 - 24 * draw_in + 24 * hit, -14 * draw_in + 12 * hit
        focus = 0.45 + 0.43 * hit
        lid = (0.90 - 0.58 * draw_in) * (
            1
            - 0.98 * B(beat, 0.23)
            - 0.89 * B(beat - 0.42, 0.14)
            - 0.8 * B(t - 3.2, 0.05)
        )
        pull = 0.72 * draw_in + 0.9 * hit
        wrist = (307 - 35 * draw_in + 23 * hit, 258 - 51 * draw_in - 37 * hit)
        elbow = (267, 300 - 29 * draw_in)
        phase = 0
    elif mode == "tiptoe":
        # A long, high step, a sudden suspicious glance and a second creep.
        phase = pi * (1.42 * t - 0.89 * S((t - 1.24) / 0.99))
        beat = t - 1.75
        stop = B(beat, 0.35)
        hit = 0
        base = 274 + 10 * cos(2 * phase) - 15 * stop
        lean = 0.25 + 0.11 * sin(phase) - 0.48 * stop
        gx = 36 - 64 * stop
        gy = 5 - 13 * stop
        focus = 1
        lid = (0.51 + 0.47 * stop) * (1 - B(t - 1.48, 0.054) - B(t - 2.93, 0.05))
        pull = 0.54 + 0.34 * sin(phase)
        wrist = (273 - 21 * stop, 264 - 5 * cos(phase))
        elbow = (300 - 19 * stop, 291 - 6 * sin(phase))
    else:
        phase = pi * (3.85 * t + 0.67 * t * t)
        beat = t - 0.15
        hit = 0
        base = 271 + 13 * cos(2 * phase)
        lean = 0.155 + 0.12 * sin(phase)
        gx = 30 - 57 * (S((t - 0.9) / 0.17) - S((t - 1.53) / 0.13))
        gy = -5 + 3 * cos(phase)
        focus = -0.48
        lid = (1.39 + 0.06 * cos(phase)) * (
            1 - 0.94 * B(t - 1.02, 0.04) - 0.88 * B(t - 2.68, 0.042)
        )
        pull = 0.58 + 0.49 * sin(phase)
        wrist = (377 + 18 * sin(phase), 160 + 50 * cos(phase))
        elbow = (326 + 12 * sin(phase), 247 + 18 * cos(phase))
        for j in range(4):
            v = (t * 2.65 + j * 0.28) % 1
            x = 30 + 50 * (1 - v)
            length = (32 + 11 * j) * sin(pi * v)
            line(
                c,
                [(x, 313 + j * 24), (x + length, 310 + j * 24)],
                "88ECFF",
                5,
                sin(pi * v),
            )
    legs(c, mode, phase, base, hit)
    c.save()
    c.translate(210, base)
    c.scale(0.86, 0.86)
    c.translate(-176, -290)
    left = (96 - 8 * pull, 272 - 29 * pull)
    right = (249, 284 + 5 * sin(5 * t))
    a.ribbon(c, t, 0.62 * pull)
    a.torso(c)
    a.arm(c, (140, 221), (78 - 10 * pull, 220 - 14 * pull), left)
    tube(c, [(211, 224), elbow, wrist])
    a.pants(c, left, right, pull, 5 * t if mode == "panic" else t)
    a.grip(c, left, 1)
    c.save()
    c.translate(48, 12 + 8 * hit)
    a.head(c, t, beat, 0, lean, gx, gy, lid, focus)
    c.restore()
    if mode == "sneeze":
        cloth(c, *wrist, t, hit)
        a.grip(c, wrist, -1)
    elif mode == "tiptoe":
        c.save()
        c.translate(*wrist)
        c.rotate(-0.75)
        a.point(c, (0, 0))
        c.restore()
    else:
        palm(c, *wrist, 0.34 * sin(phase))
    c.restore()
    if mode == "panic":
        for j in range(3):
            v = (t * 1.64 + j / 3) % 1
            drop(
                c,
                119 - 88 * v,
                145 - 68 * sin(pi * v) + 41 * v,
                14 * sin(pi * v) + 0.01,
                1.08 + v,
            )
    if mode == "sneeze":
        for start in (1.71, 2.13):
            v = (t - start) / 0.47
            if 0 < v < 1:
                for j in range(3):
                    x = 342 + 87 * v
                    y = 184 + (j - 1) * (16 + 52 * v) + 26 * v
                    line(
                        c,
                        [
                            (x, y),
                            (x + 32 * sin(pi * v), y + 15 * (j - 1) * sin(pi * v)),
                        ],
                        a.ICE,
                        8 * sin(pi * v),
                    )
                    drop(c, x + 14, y + 14, 8 * sin(pi * v), -1.32 + 0.34 * j)
    c.restore()
