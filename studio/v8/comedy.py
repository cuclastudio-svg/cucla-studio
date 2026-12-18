"""V8.2: broad reactions built on the V8.1 single-eye rig. Time is in seconds."""

import math
from math import sin, cos, pi
import avatar as a, comic_props
from ink import *
from avatar import (
    path,
    curve,
    arm,
    grip,
    foot,
    ribbon,
    torso,
    INK,
    LIGHT,
    ICE,
    STEEL,
    SHADE,
)


def f(t, a, b):
    return smooth((t - a) / (b - a))


def hit(t, m, w):
    return math.exp(-(((t - m) / w) ** 2))


def jump(t, m, w):
    return sin(pi * min(1, max(0, (t - m) / w)))


def splats(c, x, y, scale=1):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for j in range(3):
        c.rotate(0.55 if j else -0.45)
        poly(c, [(0, -12), (-7, -47), (5, -46)], Y)
    c.restore()


def drop(c, x, y, r):
    c.save()
    c.translate(x, y)
    c.scale(r / 10, r / 10)
    path(
        c,
        C,
        [
            (1, -19),
            (-3, -12, -12, -4, -10, 5),
            (-8, 17, 11, 15, 10, 3),
            (10, -4, 5, -14, 1, -19),
        ],
        2.7,
    )
    dot(c, -4, 3, 3.1, W)
    c.restore()


def dizzy(c, x, y, t):
    for j in range(3):
        ang = 2 * pi * j / 3 + t * 3
        c.save()
        c.translate(x + 84 * cos(ang), y + 13 * sin(ang))
        c.rotate(t * 4)
        poly(
            c,
            [
                (
                    sin(k * pi / 5) * (15 if k % 2 == 0 else 6),
                    cos(k * pi / 5) * (15 if k % 2 == 0 else 6),
                )
                for k in range(10)
            ],
            Y,
        )
        c.restore()


def feet(c, t):
    foot(c, 123, 394, -0.055 + 0.025 * sin(t * 5))
    foot(c, 224, 394, 0.025 - 0.025 * sin(t * 5))


def hand_open(c, x, y):
    c.save()
    c.translate(x, y)
    path(
        c,
        LIGHT,
        [
            (-12, 13),
            (-24, -2),
            (-23, -8),
            (-17, -9),
            (-10, -5),
            (-7, -25),
            (0, -28),
            (4, -24),
            (4, -11),
            (17, -22),
            (24, -19),
            (23, -13),
            (11, 0),
            (26, -2),
            (28, 6),
            (9, 17),
        ],
        5,
    )
    a.poly(c, STEEL, [(-12, 10), (-15, -3), (-2, 5), (17, 4), (8, 13)])
    c.restore()


def action(c, mode, t):
    # Hand at image left never releases the waistband, even when the other hand lets go of the apple.
    c.save()
    c.translate(47, 27)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    c.set_line_join(ca.LINE_JOIN_ROUND)
    wob = sin(t * 3.4)
    blink = 1 - 0.95 * hit(t, 0.31, 0.042) - 0.93 * hit(t, 2.77, 0.05)
    pull = hit(t, 1.48, 0.12) - 0.3 * hit(t, 1.29, 0.11) + 0.7 * hit(t, 3.4, 0.09)
    x = 0
    lean = -0.08
    gaze = 22
    dy = 0
    lid = 0.91
    focus = 0.68
    wrist = (314, 235)
    hand = "prop"
    bend = 0
    lift = 0
    if mode == "apple":
        # At 1.26 s the hand is clear; acceleration continues to the floor.
        u = max(0, t - 1.26)
        flinch = hit(t, 1.99, 0.138)
        wrist = (
            308 + 18 * f(t, 1.21, 1.42),
            209 - 21 * f(t, 0.08, 0.43) + 75 * f(t, 1.23, 1.53) + 4 * wob,
        )
        x = -13 * flinch
        lean = -0.17 + 0.37 * f(t, 1.43, 1.82) - 0.2 * flinch
        gaze = 30 - 51 * f(t, 2.48, 2.62)
        dy = -6 + 23 * f(t, 1.55, 1.85) - 13 * f(t, 2.34, 2.42)
        lid = 1.04 + 0.31 * flinch - 0.48 * f(t, 2.43, 2.67)
        if u > 0:
            hand = "open"
    elif mode == "coffee":
        rush = f(t, 0.91, 1.05) * (1 - f(t, 2.33, 2.61))
        wrist = (
            299 + 6 * cos(t * 44) * rush,
            277 - 33 * jump(t, 0.26, 0.73) + 8 * rush * sin(t * 53),
        )
        x = 5 * rush * sin(t * 46)
        lean = 0.14 - 0.29 * rush + 0.055 * rush * sin(48 * t)
        lid = 0.34 + 1.01 * rush
        gaze = 9 + 15 * rush * sin(17 * t)
        focus = 1 - rush
        lift = -14 * rush + 7 * sin(40 * t) * rush
    elif mode == "fan":
        wind = f(t, 0.38, 0.64) * (1 - f(t, 2.87, 3.03))
        x = -28 * wind
        lean = -0.31 * wind + 0.048 * wind * sin(35 * t)
        dy = 5
        gaze = 29
        lid = 1 - 0.79 * wind + 0.47 * hit(t, 3.15, 0.16)
        lift = 3 * sin(30 * t) * wind
        wrist = (329, 262 + 6 * sin(t * 4.4) - 38 * wind)
    elif mode in ["side", "shock"]:
        hand = "hold"
        if mode == "side":
            look = f(t, 0.70, 0.80) - f(t, 2.56, 2.67)
            lean = 0.19 - 0.42 * f(t, 1.04, 1.36) + 0.34 * f(t, 2.8, 3.18)
            gaze = 25 - 65 * look
            lid = 0.95 - 0.59 * f(t, 1.22, 1.48) + 0.53 * f(t, 3.3, 3.42)
            focus = 0.32
            dy = -1
        else:
            shock = f(t, 0.54, 0.63) - f(t, 2.48, 2.76)
            x = 4 * sin(36 * t) * shock
            lid = 0.63 + 0.74 * shock
            lean = 0.05 - 0.2 * shock
            lift = -11 * shock
            gaze = 7 - 30 * f(t, 1.46, 1.56) + 42 * f(t, 2.12, 2.2)
            focus = 0
            dy = 9 - 14 * shock
            pull = 1.23 * hit(t, 0.79, 0.16) + hit(t, 2.58, 0.15)
    else:
        raise ValueError(mode)
    left = (95 - 6 * pull, 270 + wob * 4 - 25 * pull)
    right = (
        (258 + 5 * pull, 268 - 20 * pull) if hand == "hold" else (248, 291 - 6 * pull)
    )
    if hand == "hold":
        wrist = right
    ribbon(c, t, pull)
    feet(c, t)
    torso(c)
    arm(c, (134, 225), (76, 232 - 13 * pull), left)
    arm(
        c,
        (213, 222),
        (269, 234 - 12 * pull if hand == "hold" else 262 + 5 * wob),
        wrist,
    )
    a.pants(c, left, right, pull, t)
    grip(c, left, 1)
    if hand == "hold":
        grip(c, wrist, -1)
    c.save()
    c.translate(48 + x, 14 + 3 * wob + lift)
    a.head(c, t, t - 0.68, -5 * pull, lean, gaze, dy, lid * blink, focus)
    c.restore()
    if hand == "open":
        hand_open(c, *wrist)
        # Rebound with diminishing flight time and travel.
        if u < 0.60:
            ay = 184 + 221 * (u / 0.60) ** 2
        else:
            ay = (
                405
                - 51 * jump(u, 0.60, 0.31)
                - 15 * jump(u, 0.91, 0.17)
                - 3 * jump(u, 1.08, 0.09)
            )
        ax = 308 + 65 * min(1, u * 0.8)
        c.save()
        c.translate(ax, ay - 36)
        c.rotate(-min(1, u * 0.83) * 0.42)
        c.scale(1 + 0.11 * hit(u, 0.6, 0.04), 1 - 0.15 * hit(u, 0.6, 0.04))
        c.translate(0, 36)
        comic_props.draw(c, "apple", t)
        c.restore()
        if abs(u - 0.63) < 0.11:
            splats(c, ax - 51, 384, 0.65)
    elif hand == "prop":
        c.save()
        c.translate(*wrist)
        comic_props.draw(c, mode, t)
        c.restore()
        grip(c, wrist, -1, mode)
    if mode == "shock" and 0.64 < t < 2.36:
        splats(c, 301, 99, 0.95)
        drop(c, 80, 132 + 50 * f(t, 0.67, 1.34), 11)
    if mode == "side" and 1.3 < t < 2.5:
        for j in range(3):
            dot(c, 309 + j * 26, 125, 7 if t > 1.36 + j * 0.13 else 0, W)
    if mode == "coffee" and 0.97 < t < 2.38:
        splats(c, 70, 115, 0.72)
    c.restore()


def duck(c, x, y, r):
    c.save()
    c.translate(x, y)
    c.scale(r / 40, r / 40)
    path(
        c,
        Y,
        [
            (-36, -3),
            (-24, 4, -14, 3, -6, -2),
            (-18, -24, 8, -36, 20, -22),
            (29, -10, 23, -3, 18, 2),
            (39, 27, -23, 36, -36, -3),
        ],
        3.4,
    )
    dot(c, 13, -14, 3.8, N)
    path(c, "FF7B14", [(22, -13), (36, -9), (22, -4)], 2)
    curve(c, [(-21, 8), (-14, 16, 0, 14, 5, 6)], "F9970D", 4)
    c.restore()


def rear_head(c, t, yaw, lean):
    # The strap buckle replaces the two visible lenses as the head turns away.
    c.save()
    c.translate(176, 137)
    c.rotate(lean)
    path(
        c,
        INK,
        [
            (-110, -13),
            (-87, -76),
            (-40, -103),
            (26, -102),
            (85, -76),
            (108, -11),
            (97, 48),
            (58, 82),
            (0, 96),
            (-60, 81),
            (-99, 44),
        ],
        4,
        "AFD8FD",
    )
    a.poly(
        c,
        "283349",
        [
            (-102, -11),
            (-83, -70),
            (-41, -96),
            (25, -95),
            (80, -69),
            (99, -13),
            (89, 40),
            (49, 70),
            (-57, 64),
            (-93, 37),
        ],
    )
    a.poly(
        c,
        "131B2C",
        [
            (-96, -9),
            (-47, 33),
            (41, 42),
            (100, 3),
            (88, 42),
            (52, 73),
            (-10, 88),
            (-52, 74),
            (-92, 41),
        ],
    )
    a.poly(
        c,
        "45516B",
        [
            (-98, -21),
            (-85, -55),
            (-63, -74),
            (3, -92),
            (-44, -58),
            (-54, -16),
            (-53, 16),
            (-87, 1),
        ],
    )
    a.poly(c, "607995", [(-86, -53), (-58, -77), (-25, -85), (-56, -66), (-86, -22)])
    if yaw > 0.01:
        c.save()
        c.translate(108 - 56 * yaw, 7)
        c.scale(0.65 * yaw, 1)
        c.translate(-142, -137)
        a._eye(c, -14, 1, 1.22 - 0.98 * hit(t, 2.25, 0.045), 0.22)
        c.restore()
    path(
        c,
        "B76909",
        [
            (-102, -43),
            (-31, -24, 48, -22, 100, -47),
            (107, -16),
            (69, 8, -42, 6, -108, -14),
        ],
        6,
    )
    curve(c, [(-98, -40), (-35, -20, 32, -18, 99, -43)], Y, 11)
    c.save()
    c.translate(-58 * yaw, -14)
    path(c, STEEL, [(-22, -19), (21, -19), (21, 17), (-22, 17)], 5)
    rect(c, -14, -10, 26, 19, N)
    rect(c, -10, -5, 18, 9, Y)
    c.restore()
    if yaw > 0.08:
        a._lens(c, 99 - 34 * yaw, -58, 65 * yaw, 63)
    else:
        for sign in [-1, 1]:
            c.save()
            c.scale(sign, 1)
            path(c, Y, [(29, -94), (32, -108), (69, -97), (92, -67), (69, -80)], 5)
            c.restore()
    c.restore()


def safety_shorts(c):
    # Always opaque. No anatomical geometry underneath the patterned outer layer.
    path(
        c,
        "1768D9",
        [
            (106, 258),
            (241, 258),
            (260, 337),
            (252, 373),
            (187, 376),
            (176, 366),
            (163, 376),
            (97, 372),
            (89, 334),
        ],
        7,
    )
    a.poly(
        c,
        "0D408E",
        [
            (103, 284),
            (110, 347),
            (246, 340),
            (245, 367),
            (186, 372),
            (176, 358),
            (162, 372),
            (102, 368),
            (94, 342),
        ],
    )
    line(c, [(107, 278), (241, 278)], C, 8)
    for x, y in [
        (122, 303),
        (142, 330),
        (226, 307),
        (216, 337),
        (249, 329),
        (114, 348),
    ]:
        dot(c, x, y, 5, W)
    duck(c, 176, 318, 39)


def turn(c, t):
    c.save()
    c.translate(55, 28)
    c.set_line_cap(1)
    c.set_line_join(1)
    # Spin, downward acceleration, delayed side-eye, then recover.
    yaw = f(t, 0.32, 0.66) - f(t, 3.14, 3.48)
    glance = f(t, 1.82, 2.04) - f(t, 2.48, 2.73)
    slip = f(t, 1.31, 1.58) - f(t, 2.67, 2.92)
    dip = hit(t, 2.93, 0.105)
    side = sin(yaw * pi)
    sway = 3 * sin(t * 4)
    recoil = hit(t, 1.66, 0.22)
    l = (99 - 9 * slip, 270 + 82 * slip - 21 * dip + sway)
    r = (256 + 3 * slip, 270 + 86 * slip - 19 * dip - sway)
    wr = (
        256 + 59 * jump(t, 0.4, 2.22),
        266 - 138 * jump(t, 0.4, 2.22) + 10 * sin(t * 11) * yaw,
    )
    show = f(t, 0.54, 1.19)
    if t < 0.4 or t >= 2.62:
        wr = r
    c.save()
    c.translate(176, 0)
    c.scale(1 - 0.22 * side, 1)
    c.translate(-176, 0)
    ribbon(c, t, slip)
    feet(c, t)
    torso(c)
    arm(c, (133, 223), (77, 228 + 63 * slip), l)
    arm(
        c,
        (211, 224),
        (278, 227 - 47 * jump(t, 0.4, 2.22) + 68 * slip * f(t, 2.28, 2.62)),
        wr,
    )
    if yaw > 0.80 and slip > 0:
        c.save()
        c.rectangle(70, 298 - 44 * f(slip, 0, 0.49), 210, 142)
        c.clip()
        safety_shorts(c)
        c.restore()
    if slip > 0:
        # Compact the fabric vertically against the boots, both corners stay pinned.
        scale = 1 - 0.74 * slip
        c.save()
        c.translate(0, 270 + 84 * slip)
        c.scale(1, scale)
        c.translate(0, -270)
        a.pants(
            c,
            (l[0], 270 + (l[1] - 270 - 84 * slip) / scale),
            (r[0], 270 + (r[1] - 270 - 84 * slip) / scale),
            dip,
            t,
        )
        c.restore()
    else:
        a.pants(c, l, r, dip, t)
    if yaw > 0.77 and slip < 0.45:
        # Back pocket.
        c.save()
        c.translate(149, 320 + 54 * slip)
        c.scale(1, 1 - slip)
        path(c, "EF9904", [(0, 0), (55, 0), (51, 32), (27, 46), (4, 32)], 4, "AD5E07")
        line(c, [(6, 7), (48, 7)], "FFE369", 4)
        c.restore()
    grip(c, l, 1)
    if yaw < 0.5:
        c.save()
        c.translate(49 + 34 * side, 14 + sway)
        a.head(
            c,
            t,
            t - 3.5,
            -6 * dip,
            -0.08 + 0.21 * side,
            28 * side - 18 * f(t, 3.35, 3.44),
            2,
            0.95 - 0.44 * f(t, 3.41, 3.60),
            0.54,
        )
        c.restore()
    else:
        rear_head(c, t, max(1 - yaw, glance), -0.04 + 0.25 * glance - 0.135 * recoil)
    if 0.4 < t < 2.62:
        if t < 1.37:
            line(c, [(wr[0], wr[1]), (wr[0] + 24, wr[1] - 32)], W, 9)
        grip(c, wr, -1, "prop")
    else:
        grip(c, r, -1)
    c.restore()
    if 0.84 < t < 1.54:
        x = 355
        line(c, [(x, 57), (x, 57 + 80 * show)], C, 12)
        if show > 0.84:
            poly(c, [(x - 24, 122), (x + 24, 122), (x, 158)], C)
    if 1.54 < t < 1.98:
        splats(c, 52, 167, 0.85)
    if 1.99 < t < 2.64:
        drop(c, 250, 106 + 70 * f(t, 2, 2.62), 10)
    if t > 3.54:
        drop(c, 105, 155 + 26 * f(t, 3.56, 4), 10)
    if 0.34 < t < 0.64 or 3.15 < t < 3.45:
        for i in range(3):
            line(c, [(11 + 6 * i, 142 + i * 38), (57 + 8 * i, 142 + i * 38)], W, 5)
    c.restore()


ACTIONS = [
    ("side", "LIẾC NGANG", 1.8),
    ("shock", "ĐỨNG HÌNH", 1.22),
    ("sleep", "NGỦ GẬT", 1.83),
    ("coffee", "CÀ PHÊ NGẤM", 1.46),
    ("idea", "NẢY SỐ", 0.71),
    ("apple", "THẢ TÁO", 0.76),
    ("fail", "THÍ NGHIỆM HỎNG", 1.83),
    ("fan", "GIÓ TẠT MẶT", 1.35),
    ("sneeze", "HẮT HƠI", 1.90),
    ("tiptoe", "RÓN RÉN", 0.45),
    ("panic", "CHẠY CUỐNG", 0.35),
    ("turn", "VỊT ƠI, IM!", 2.10),
]


def draw(c, mode, t):
    import slapstick, lab_gags

    c.save()
    c.new_path()
    if mode in ["idea", "fail", "sleep"]:
        lab_gags.draw(c, mode, t)
    elif mode in ["sneeze", "panic", "tiptoe"]:
        slapstick.draw(c, mode, t)
    elif mode == "turn":
        turn(c, t)
    else:
        action(c, mode, t)
    c.restore()
