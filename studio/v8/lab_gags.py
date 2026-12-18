"""Three silent lab gags. Local time, 480 units, common floor at 436."""

from math import sin, cos, tau
import cairocffi as ca
import avatar as a
from ink import dot, line, poly, glow, src, rect

K, Y, W, C = a.INK, a.GOLD, a.ICE, "4CC9FF"
ease, bump = a._step, a._pulse


def zzz(c, t, asleep):
    # Letterforms are vector strokes, not a text/font dependency.
    for i in range(3):
        phase = (i / 3 + 0.36 * t) % 1
        x, y = 271 + phase * 87 + 15 * sin(t * 3 + i), 145 - 122 * phase
        c.save()
        c.translate(x, y)
        c.rotate(-0.27 + 0.25 * sin(phase * 8))
        s = asleep * (0.65 + 0.72 * phase) * min(1, phase * 10, (1 - phase) * 8)
        if s > 0.005:
            c.scale(s, s)
            symbol = [(-13, -14), (13, -14), (-13, 14), (13, 14)]
            line(c, symbol, K, 15)
            line(c, symbol, W if i == 1 else C, 8)
        c.restore()


def bulb(c, t, k):
    if k < 0.01:
        return
    c.save()
    c.translate(325, 76 + 3 * sin(t * 5))
    c.rotate(0.19 + 0.05 * sin(t * 4))
    c.scale(k, k)
    glow(c, 0, 0, 60, Y, 0.53)
    for j in range(9):
        c.save()
        c.rotate((j - 4) * 0.61)
        line(c, [(0, -46), (0, -55 - 5 * sin(t * 10 + j))], Y if j % 2 else W, 6)
        c.restore()
    a.path(
        c,
        Y,
        [
            (-15, 36),
            (-15, 21, -35, 21, -35, -3),
            (-35, -47, 35, -47, 35, -3),
            (35, 20, 15, 22, 15, 36),
        ],
        5,
    )
    dot(c, -4, -6, 25, "FFEF78")
    a.curve(c, [(-24, -6), (-23, -16, -16, -22, -8, -23)], W, 7)
    line(c, [(-6, 34), (-13, 1), (0, 10), (13, 1), (6, 34)], "DE6C03", 4)
    dot(c, 0, 52, 9, K)
    a.path(c, a.STEEL, [(-17, 32), (17, 32), (12, 51), (-13, 51)], 5)
    line(c, [(-11, 41), (9, 38)], W, 4)
    c.restore()


def smoke(c, x, y, t, length):
    for j in range(9):
        frac = (t * 0.87 + j / 9) % 1
        xx = x + frac * (13 * sin(frac * 9 + t * 2) + 5)
        yy = y - frac * length
        r = (6 + frac * 18) * min(1, frac * 15, (1 - frac) * 5)
        dot(c, xx, yy, r, "5C708E", 0.9 - 0.5 * frac)
        dot(c, xx - 3, yy - 3, r * 0.73, "ADD3ED", 0.7 - 0.35 * frac)


def spill(c, t, pos, accident):
    c.save()
    c.translate(*pos)
    c.rotate(-0.14 + 0.22 * accident)
    if accident < 0.1:
        import props

        props.draw(c, "flask", t)
    else:
        smoke(c, 3, -57, t, 106)
        a.path(
            c,
            "7198B3",
            [
                (-33, -65),
                (-11, -50),
                (2, -73),
                (11, -41),
                (36, -60),
                (33, -15, 10, -8, 0, -9),
                (-34, -12, -36, -38, -33, -65),
            ],
            6,
        )
        poly(
            c,
            [
                (-27, -40),
                (-7, -32),
                (2, -45),
                (11, -27),
                (27, -42),
                (19, -22),
                (0, -16),
                (-19, -23),
            ],
            "102039",
        )
        line(c, [(-29, -56), (-25, -36)], W, 4)
        line(c, [(18, -37), (31, -51)], C, 3)
    c.restore()
    a.grip(c, pos, -1)


def expression(c, mode, t, value, angle, height, blink):
    c.save()
    c.translate(48, height)
    if mode == "sleep":
        gaze, look, lid, focus = 1, 13, 0.9 - 0.9 * value, 0.1
    elif mode == "idea":
        gaze, look, lid, focus = 14 + 22 * value, -11 * value, 1.05, 0.88
    else:
        gaze = (
            23 - 44 * value + 52 * ease((t - 1.6) / 0.15) - 32 * ease((t - 3.25) / 0.16)
        )
        look, lid, focus = 10, 1.18 - 0.53 * ease((t - 1.2) / 0.5), 0.05
    a.head(c, t, t - 0.65, 0, angle, gaze, look, lid * (1 - blink), focus)
    c.translate(123, 190)
    c.rotate(angle)
    c.translate(-123, -190)
    if mode == "sleep" and value > 0.87:
        # A soft curved sleeping lid covers the original eye slit.
        poly(
            c,
            [(48, 120), (219, 120), (207, 155), (159, 172), (99, 166), (55, 149)],
            "252E40",
        )
        a.curve(c, [(76, 134), (103, 164, 161, 166, 192, 132)], K, 15)
        a.curve(c, [(76, 131), (103, 161, 161, 163, 192, 129)], "C8DEF4", 6)
        for x, y in ((91, 145), (105, 151), (119, 155)):
            line(c, [(x, y), (x - 6, y + 9)], K, 5)
        r = (16 + 12 * sin(4 * t)) * ease((value - 0.87) / 0.13)
        dot(c, 192 + r * 0.7, 185 + r * 0.45, r + 2, K)
        dot(c, 192 + r * 0.7, 185 + r * 0.45, r, "61D1FF", 0.84)
        dot(c, 192 + r * 0.4, 185 + r * 0.12, r * 0.31, W)
    if mode == "idea":
        # A theatrical toothy grin, just under the eye.
        if value > 0.6:
            a.path(
                c,
                W,
                [
                    (108, 183),
                    (139, 192, 158, 184, 187, 168),
                    (171, 203, 133, 209, 108, 183),
                ],
                4,
            )
            for x, y in ((135, 188), (154, 184), (170, 179)):
                line(c, [(x, y), (x + 2, y + 7)], a.STEEL, 2.5)
            s = 11 + 5 * sin(t * 9)
            poly(
                c,
                [
                    (186, 168 - s),
                    (189, 165),
                    (186 + s, 168),
                    (189, 171),
                    (186, 168 + s),
                    (183, 171),
                    (186 - s, 168),
                    (183, 165),
                ],
                W,
            )
    if mode == "fail" and value > 0.14:
        # Flying ash, a scorched cheek and cracked, still recognisable lenses.
        for x, y in ((74, 169), (194, 173), (88, 65), (119, 190)):
            poly(
                c,
                [
                    (x - 19, y + 5),
                    (x - 12, y - 4),
                    (x - 21, y - 4),
                    (x + 12, y - 15),
                    (x + 2, y - 6),
                    (x + 19, y - 12),
                    (x + 6, y),
                    (x + 17, y - 4),
                    (x - 5, y + 10),
                ],
                "080B12",
                0.91,
            )
            dot(c, x - 16, y - 8, 3, K)
            dot(c, x + 22, y + 3, 4, K)
        line(c, [(176, 40), (189, 53), (182, 60), (196, 67)], W, 2.7)
        line(c, [(189, 53), (202, 48)], W, 2)
        dot(c, 155, 190, 8, K)
        dot(c, 156, 192, 3, "7B96AC")
    c.restore()


def draw(c, mode, t):
    if mode not in ("sleep", "idea", "fail"):
        raise ValueError(mode)
    c.save()
    c.translate(62, 24)
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    if mode == "sleep":
        value = ease((t - 0.12) / 0.82) * (1 - 0.93 * bump(t - 2.16, 0.13))
        angle = -0.49 * value + 0.047 * sin(t * 4)
        height = 18 + value * (27 + 7 * sin(t * 4))
        tug = -0.27 * value
        wrist = (257, 271 + 9 * value)
        blink = 0
    elif mode == "idea":
        value = ease((t - 0.44) / 0.24)
        leap = bump(t - 0.69, 0.117)
        angle = 0.05 - 0.26 * value - 0.09 * leap + 0.026 * sin(4 * t)
        height = 13 + 14 * bump(t - 0.42, 0.14) - 14 * leap + 2 * sin(3 * t)
        tug = 0.88 * value + 0.25 * leap
        wrist = (284 + 23 * value, 274 - 69 * value - 7 * leap + 4 * sin(t * 5))
        blink = bump(t - 0.41, 0.07) + bump(t - 2.39, 0.06)
    else:
        value = ease((t - 0.55) / 0.15)
        recoil = bump(t - 0.71, 0.14)
        angle = 0.09 + 0.38 * value - 0.65 * recoil + 0.046 * sin(t * 6)
        height = 14 - 15 * recoil + value * (12 + 3 * sin(t * 4))
        tug = 0.32 + recoil * 0.55
        wrist = (335 + 11 * recoil, 261 + 46 * value - 40 * recoil + 3 * sin(t * 4))
        blink = bump(t - 0.61, 0.105) + bump(t - 2.68, 0.06)
        if value > 0.9:
            smoke(c, 208, 78, t, 55)
    left = (98 - 6 * tug, 273 - 32 * tug + 3 * sin(4 * t))
    corner = wrist if mode == "sleep" else (248, 292 + 4 * sin(3 * t))
    a.ribbon(c, t, tug)
    a.foot(c, 123, 394, 0)
    a.foot(c, 224, 394, 0)
    a.torso(c)
    a.arm(c, (140, 224), (80 - 16 * tug, 222 - 8 * tug), left)
    a.arm(c, (209, 224), (279 if mode != "sleep" else 272, 268 + 5 * sin(t * 3)), wrist)
    a.pants(c, left, corner, tug, t)
    a.grip(c, left, 1)
    expression(c, mode, t, value, angle, height, blink)
    if mode == "sleep":
        a.grip(c, wrist, -1)
        zzz(c, t, value)
    elif mode == "idea":
        a.point(c, wrist)
        bulb(c, t, value + 0.075 * bump(t - 0.67, 0.1))
    else:
        spill(c, t, wrist, value)
        if value > 0.1:
            # Deliberately blacken only the cloth, not the silver grip points.
            for x, y, r in (
                (246, 330, 10),
                (233, 344, 6),
                (219, 330, 4),
                (254, 343, 4),
            ):
                dot(c, x, y, r, "382C30", 0.84)
            if t < 0.88:
                k = bump(t - 0.66, 0.09)
                for j in range(12):
                    theta = tau * j / 12
                    x, y = 282 + 78 * cos(theta), 182 + 78 * sin(theta)
                    line(
                        c,
                        [(x, y), (x + 30 * k * cos(theta), y + 30 * k * sin(theta))],
                        Y,
                        9 * k,
                    )
                glow(c, 282, 182, 111, "FF8422", k)
    c.restore()
