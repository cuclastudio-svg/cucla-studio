"""Cục Lạ. Four acted inserts against the locked V10 edit, local seconds at 30 fps."""

from math import sin, cos, pi
import avatar as a
import comedy as fx
import lab_gags, world
from ink import line, dot, poly, smooth, glow, W, Y, C

CUES = [
    (1.6, "wish", "Nhắm mắt ước, hé mắt nhìn sao rồi nhắm lại."),
    (10.1, "shock", "Giật nảy, quần trễ một nhịp, mắt đảo tìm thủ phạm."),
    (54.7, "idea", "Giơ ngón tay, bóng đèn chập chờn, gõ cho sáng lại."),
    (2038 / 30, "side", "Đếm hai rồi một. Liếc xuống, chụp lại cạp quần."),
]


def ramp(t, lo, hi):
    return smooth((t - lo) / (hi - lo))


def parabola(t, lo, hi):
    u = max(0.0, min(1.0, (t - lo) / (hi - lo)))
    return 4 * u * (1 - u)


def fingers(c, wrist, tilt, second, fold=0):
    # Two raised digits, then the outer finger folds into the palm.
    c.save()
    c.translate(*wrist)
    c.rotate(tilt)
    for x, angle, length in [(-8, -0.14, 74 * (1 - fold)), (7, 0.34, 68 * second)]:
        if length < 7:
            continue
        c.save()
        c.translate(x, -4)
        c.rotate(angle)
        for col, width in [(a.INK, 24), (a.STEEL, 15), (a.LIGHT, 10)]:
            line(c, [(0, 0), (0, -length)], col, width)
        if length > 35:
            line(c, [(-6, -length + 22), (6, -length + 22)], a.SHADE, 3)
        c.restore()
    a.path(
        c,
        a.LIGHT,
        [(-23, -12), (-11, -24), (14, -16), (29, -8), (22, 13), (3, 26), (-17, 18)],
        5,
    )
    for j in range(2):
        y = -10 + 14 * j
        a.path(c, a.STEEL, [(3, y), (31, y - 5), (33, y + 7), (8, y + 11)], 4)
        line(c, [(11, y + 2), (24, y)], a.ICE, 4)
    a.path(
        c,
        a.LIGHT,
        [(-23, 12), (-30, -3), (-21, -16), (0, -4), (3, 5), (-8, 7), (-14, 3)],
        4,
    )
    c.restore()


def wish_stars(c, t, shut):
    # One bright star sails past the eye just as the mascot peeks.
    for j in range(3):
        p = ramp(t, 0.21 + 0.17 * j, 1.18 + 0.21 * j)
        scale = sin(pi * p)
        if scale < 0.01:
            continue
        x, y = 36 + 315 * p, 130 - 98 * scale + 24 * j
        col = (Y, W, C)[j]
        glow(c, x, y, 26 * scale, col, 0.38)
        world.star(c, x, y, (21 - 3 * j) * scale, col)
    for j in range(2):
        world.star(c, 315 + 40 * j, 91 + 63 * j, shut * (10 + 7 * sin(8 * t + j)), Y)


def draw(c, mode, t):
    c.save()
    c.translate(47, 27)
    c.set_line_cap(1)
    c.set_line_join(1)
    b = fx.hit
    sway = sin(5 * t)
    eye = 1.0
    focus = 0.5
    look = 0.0
    up = 0.0
    right_hand = "hold"
    air = 0.0
    slide = 0.0
    heel = 0.0
    reach = 0.0
    tug = 0.0
    roll = 0.0
    turn = 0.0
    extra = 0.0
    if mode == "wish":
        shut = ramp(t, 0.16, 0.34) - ramp(t, 1.87, 2.08)
        peek = ramp(t, 1.04, 1.13) - ramp(t, 1.32, 1.40)
        eye = 1 - 0.966 * shut + 0.53 * peek
        focus = 0.33
        look = -20 + 55 * ramp(t, 0.55, 1.19)
        up = -8
        roll = 0.07 + 0.18 * shut - 0.25 * peek
        turn = 7 * shut - 12 * peek
        extra = 13 * shut - 16 * peek + 3 * sway
        tug = 0.68 * shut + 0.52 * b(t, 0.41, 0.12) - 0.48 * peek
        heel = 8 * shut
    elif mode == "shock":
        # One ballistic hop and one short recovery. Feet lift, head and cloth follow.
        air = 34 * parabola(t, 0.08, 0.53) + 6 * parabola(t, 0.58, 0.74)
        land = b(t, 0.55, 0.059) + 0.32 * b(t, 0.77, 0.047)
        alarm = ramp(t, 0.045, 0.15)
        second = ramp(t, 0.78, 0.88) - ramp(t, 1.34, 1.44)
        eye = (
            0.31 + 1.04 * alarm - 0.86 * b(t, 0.56, 0.046) - 0.62 * ramp(t, 1.46, 1.73)
        )
        focus = 0.78 - 0.76 * alarm + 0.94 * ramp(t, 1.35, 1.55)
        look = 19 - 58 * second + 12 * ramp(t, 1.45, 1.57)
        up = -6 + 16 * ramp(t, 1.42, 1.66)
        roll = -0.105 * alarm + 0.29 * second - 0.13 * ramp(t, 1.45, 1.65)
        turn = -8 * alarm + 22 * second - 9 * b(t, 0.6, 0.09)
        extra = 12 * b(t, 0.055, 0.04) + 19 * land + 6 * b(t, 0.34, 0.16)
        tug = (
            -0.86 * b(t, 0.23, 0.104)
            + 1.06 * b(t, 0.5, 0.103)
            + 0.64 * b(t, 1.42, 0.11)
        )
        slide = 11 * alarm
        heel = air * 0.42
    elif mode == "idea":
        right_hand = "point"
        reach = ramp(t, 0.34, 0.61)
        tap = b(t, 1.67, 0.08)
        dim = ramp(t, 0.98, 1.115) - ramp(t, 1.64, 1.75)
        eye = (
            0.61
            + 0.58 * reach
            - 0.63 * dim
            - 0.84 * b(t, 0.34, 0.052)
            - 0.98 * b(t, 1.72, 0.049)
            - 0.71 * ramp(t, 2.52, 2.79)
        )
        focus = 0.86 - 0.79 * reach + 0.70 * dim
        look = 9 + 25 * reach - 69 * ramp(t, 2.40, 2.51)
        up = 5 - 20 * reach + 16 * ramp(t, 2.40, 2.64)
        roll = 0.11 - 0.31 * reach + 0.24 * dim + 0.18 * ramp(t, 2.54, 2.79)
        turn = 6 - 15 * reach + 10 * dim
        extra = 12 * b(t, 0.33, 0.09) - 11 * b(t, 0.63, 0.12) + 9 * dim - 9 * tap
        tug = 0.55 * reach + 0.6 * b(t, 0.62, 0.11) - 0.5 * dim + 0.7 * tap
        wrist = (
            293 + 20 * reach - 12 * tap,
            269 - 51 * reach - 25 * tap + 10 * dim + 3 * sway,
        )
    elif mode == "side":
        right_hand = "count"
        one = ramp(t, 0.65, 0.81)
        catch = ramp(t, 1.24, 1.43)
        down = ramp(t, 0.94, 1.05) - ramp(t, 1.52, 1.62)
        eye = (
            1
            - 0.12 * one
            - 0.82 * b(t, 0.65, 0.046)
            + 0.4 * down
            - 0.58 * ramp(t, 1.5, 1.72)
        )
        look = -11 + 47 * ramp(t, 0.2, 0.28) - 30 * down - 71 * ramp(t, 1.50, 1.63)
        up = -4 + 24 * down + 6 * catch
        roll = -0.18 + 0.2 * one + 0.21 * down - 0.15 * catch
        extra = -6 + 20 * down - 8 * b(t, 1.47, 0.10)
        focus = 0.42 - 0.38 * down + 0.56 * catch
        turn = 12 * down - 7 * catch
        tug = 0.22 + 0.42 * b(t, 0.81, 0.11) + 0.96 * b(t, 1.49, 0.09) - 0.65 * down
        slide = 13 * ramp(t, 0.77, 1.23) * (1 - catch)
        wrist = (330 - 9 * one, 222 - 19 * b(t, 0.79, 0.13) + 3 * sway)
    else:
        raise ValueError(mode)
    c.translate(0, -air)
    left = (95 - 7 * tug, 270 + 3 * sway - 25 * tug)
    corner = (258 + 5 * tug, 268 - 20 * tug + slide - 2 * sway)
    if right_hand == "hold":
        wrist = corner
    else:
        corner = (251, 285 - 9 * tug + slide)
        if right_hand == "count":
            wrist = tuple(x + (y - x) * catch for x, y in zip(wrist, corner))
            if catch >= 1:
                right_hand = "hold"
    a.ribbon(c, t, tug)
    a.foot(c, 123 - 0.36 * air, 394 - heel, -0.06 - 0.014 * air)
    a.foot(c, 224 + 0.36 * air, 394 - heel * 0.65, 0.035 + 0.012 * air)
    a.torso(c)
    a.arm(c, (135, 224), (71 - 7 * tug, 234 - 11 * tug), left)
    a.arm(
        c,
        (211, 224),
        (276 + 6 * cos(5 * t), 240 if right_hand == "hold" else 262),
        wrist,
    )
    a.pants(c, left, corner, tug, t)
    # Same wrist coordinates drive fabric and chrome knuckles in every frame.
    c.save()
    c.translate(48 + turn, 14 + extra + 2 * sway)
    a.head(c, t, t - 0.48, -3 * tug, roll, look, up, max(0.04, eye), focus)
    c.restore()
    a.grip(c, left, 1)
    if right_hand == "hold":
        a.grip(c, wrist, -1)
    elif right_hand == "point":
        fingers(c, wrist, 0.12 + 0.21 * (1 - reach), 0)
    elif right_hand == "count":
        fingers(c, wrist, 0.06 + 0.7 * catch, 1 - one, catch)
    if mode == "wish":
        wish_stars(c, t, shut)
    if mode == "shock":
        if 0.10 < t < 0.67:
            fx.splats(c, 303, 109, 0.96 * sin(pi * (t - 0.10) / 0.57))
        drop = ramp(t, 0.56, 0.74) - ramp(t, 1.52, 1.83)
        if drop > 0.01:
            fx.drop(c, 60, 115 + 77 * ramp(t, 0.68, 1.76), 12 * drop)
    if mode == "idea":
        strength = (
            reach * (1 - 0.64 * dim)
            + 0.065 * b(t, 0.65, 0.12)
            + 0.095 * b(t, 1.8, 0.10)
        )
        lab_gags.bulb(c, t, strength)
        if 1.82 < t < 2.26:
            world.star(c, 380, 121, 16 * sin(pi * (t - 1.82) / 0.44), W)
    if mode == "side":
        if 0.71 < t < 0.99:
            fx.splats(c, 367, 152, 0.71 * sin(pi * (t - 0.71) / 0.28))
        if 1.41 < t < 1.67:
            fx.splats(c, 301, 237, 0.75 * sin(pi * (t - 1.41) / 0.26))
        for j in range(3):
            dot(
                c, 304 + 27 * j, 119, 7 * ramp(t, 1.61 + 0.116 * j, 1.72 + 0.116 * j), W
            )
    c.restore()
    return 2 if right_hand == "hold" else 1
