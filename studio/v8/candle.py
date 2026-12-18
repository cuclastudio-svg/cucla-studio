"""Birthday continuity for Oxygen: a single registered cake, wick and flame.
Times are local seconds in the 6 / 6 / 5 / 7 second V7 shots.
"""

from math import sin, cos, pi, exp
import cairocffi as cairo

INK = "0A163C"
MID = "193681"
BLUE = "2450D6"
ICE = "56CFFF"
AQUA = "AAEEFF"
LIGHT = "E4F7FF"
WHITE = "FFFFFF"
RED = "FF2148"
RUBY = "AA0C42"
GOLD = "FFCC00"


def color(c, h, a=1):
    c.set_source_rgba(*[int(h[j : j + 2], 16) / 255 for j in (0, 2, 4)], a)


def fill(c, paint, edge=None, w=4):
    if paint:
        color(c, paint)
        c.fill_preserve()
    if edge:
        color(c, edge)
        c.set_line_width(w)
        c.stroke()
    else:
        c.new_path()


def path(c, *points):
    c.new_path()
    for j, p in enumerate(points):
        if len(p) == 6:
            c.curve_to(*p)
        elif j:
            c.line_to(*p)
        else:
            c.move_to(*p)


def shape(c, h, *points, edge=None, w=4):
    path(c, *points)
    c.close_path()
    fill(c, h, edge, w)


def line(c, h, w, *points):
    path(c, *points)
    fill(c, None, h, w)


def oval(c, x, y, rx, ry, h, edge=None, w=4):
    c.new_path()
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * pi)
    c.restore()
    fill(c, h, edge, w)


def ease(t, a, b):
    v = min(1, max(0, (t - a) / (b - a)))
    return v * v * (3 - 2 * v)


def layer(c, y, d, h, border=None):
    shape(
        c,
        h,
        (111, y),
        (158, y + 89, 542, y + 89, 589, y),
        (589, y + d),
        (542, y + d + 89, 158, y + d + 89, 111, y + d),
        edge=border,
        w=4,
    )


def cake(c):
    # Rolled metal plate. The cobalt undersurface is visible only at front.
    oval(c, 350, 576, 290, 79, INK, INK, 7)
    oval(c, 350, 568, 291, 78, BLUE, INK, 7)
    oval(c, 350, 558, 293, 78, AQUA, INK, 7)
    oval(c, 350, 556, 279, 68, LIGHT, WHITE, 5)
    oval(c, 362, 561, 260, 62, MID)
    line(c, WHITE, 4, (76, 561), (84, 580, 123, 598, 171, 607))
    # Sponge cutaway and two blue filling bands.
    p = ((111, 406), (589, 406), (589, 548), (566, 640, 134, 640, 111, 548))
    shape(c, WHITE, *p, edge=INK, w=8)
    c.save()
    path(c, *p)
    c.close_path()
    c.clip()
    shape(c, AQUA, (106, 416), (547, 434), (505, 620), (90, 630))
    layer(c, 471, 39, BLUE, INK)
    layer(c, 477, 8, ICE)
    layer(c, 532, 32, MID, INK)
    layer(c, 530, 15, BLUE)
    layer(c, 539, 4, ICE)
    shape(c, MID, (111, 410), (589, 406), (589, 498), (456, 580, 224, 478, 111, 479))
    # Flat directional key and rim shadows wrap around the cylinder.
    c.set_source_rgba(0.02, 0.07, 0.34, 0.55)
    path(
        c,
        (486, 420),
        (614, 389),
        (620, 653),
        (386, 637),
        (472, 591, 493, 514, 486, 420),
    )
    c.fill()
    c.set_source_rgba(0.1, 0.67, 1, 0.54)
    c.rectangle(557, 427, 18, 177)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.37)
    path(c, (165, 432), (236, 453), (202, 602), (162, 584))
    c.fill()
    c.restore()
    shape(c, None, *p, edge=INK, w=7)
    # Irregular drips of royal icing follow the upper ellipse.
    drip = (
        (99, 396),
        (599, 396),
        (599, 454),
        (596, 482, 573, 478, 572, 464),
        (569, 448, 552, 454, 552, 470),
        (552, 504),
        (550, 528, 522, 530, 520, 505),
        (519, 485, 502, 485, 499, 497),
        (495, 519, 468, 519, 460, 507),
        (447, 486, 423, 504, 423, 519),
        (423, 545),
        (423, 579, 384, 577, 384, 546),
        (384, 512),
        (384, 496, 350, 498, 345, 514),
        (337, 541, 300, 539, 295, 516),
        (291, 494, 253, 488, 250, 504),
        (245, 522, 219, 510, 216, 492),
        (215, 478, 181, 470, 181, 495),
        (181, 515),
        (180, 547, 147, 542, 147, 517),
        (147, 475),
        (145, 458, 131, 454, 127, 466),
        (117, 483, 99, 469, 99, 452),
    )
    shape(c, BLUE, *drip, edge=INK, w=7)
    c.save()
    path(c, *drip)
    c.close_path()
    c.clip()
    c.translate(-7, -10)
    shape(c, ICE, *drip)
    shape(c, AQUA, (101, 408), (222, 465), (211, 559), (97, 520))
    c.restore()
    for x, y in [(159, 517), (397, 549), (533, 499)]:
        line(c, WHITE, 6, (x, y - 12), (x, y))
    oval(c, 349, 398, 250, 77, WHITE, INK, 7)
    oval(c, 349, 394, 235, 63, LIGHT)
    shape(
        c,
        WHITE,
        (138, 396),
        (228, 316, 470, 338, 540, 373),
        (465, 359, 378, 431, 138, 396),
    )
    line(c, AQUA, 5, (260, 451), (314, 462, 391, 462, 446, 449))
    for x, y, dx, h in [
        (205, 401, 8, BLUE),
        (290, 435, 14, RED),
        (412, 421, -8, BLUE),
        (467, 401, 9, RED),
        (272, 373, -8, GOLD),
        (412, 355, 11, ICE),
        (386, 439, 9, GOLD),
        (294, 412, 8, MID),
        (508, 384, -8, BLUE),
    ]:
        line(c, h, 6, (x, y), (x + dx, y - 7))


def swirl(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    oval(c, 7, -2, 46, 11, BLUE)
    shape(
        c,
        WHITE,
        (-41, -11),
        (-44, -29, -33, -33, -24, -39),
        (-26, -55, 2, -53, -3, -78),
        (13, -74, 22, -61, 22, -49),
        (34, -45, 39, -37, 36, -28),
        (66, -1, 4, 16, -32, 0),
        edge=INK,
        w=5,
    )
    shape(
        c,
        ICE,
        (-37, -13),
        (-8, -9, 21, -32, 19, -52),
        (30, -44, 39, -37, 30, -27),
        (48, -25, 38, -7, 17, -3),
        (-7, 4, -34, 2, -37, -13),
    )
    shape(c, BLUE, (4, -3), (19, -8, 30, -19, 33, -29), (47, -18, 34, -6, 4, -3))
    line(c, ICE, 4, (-23, -38), (-3, -41, 2, -46, 7, -55))
    c.restore()


def cherry(c, x, y, s, side):
    c.save()
    c.translate(x, y)
    c.scale(side * s, s)
    oval(c, 4, 23, 39, 9, MID)
    shape(
        c,
        RUBY,
        (-3, -27),
        (-49, -45, -50, 15, -13, 28),
        (34, 42, 56, -28, 21, -32),
        (10, -34, 2, -26, -3, -27),
        edge=INK,
        w=5,
    )
    shape(
        c,
        RED,
        (-3, -21),
        (-36, -39, -49, 2, -15, 17),
        (8, 26, 23, -3, 21, -24),
        (13, -30, 4, -21, -3, -21),
    )
    line(c, INK, 5, (0, -16), (3, -55, 24, -70, 45, -74))
    shape(
        c,
        "00D9B6",
        (14, -57),
        (17, -82, -7, -85, -20, -80),
        (-9, -62, -5, -52, 14, -57),
        edge=INK,
        w=4,
    )
    oval(c, -19, -12, 7, 5, WHITE)
    line(c, "FF8551", 3, (12, 20), (23, 17, 30, 6, 30, -3))
    c.restore()


def stick(c):
    oval(c, 371, 400, 58, 11, ICE)
    oval(c, 354, 398, 42, 11, BLUE)
    body = ((318, 227), (382, 227), (382, 392), (382, 411, 318, 411, 318, 392))
    shape(c, WHITE, *body, edge=INK, w=7)
    c.save()
    path(c, *body)
    c.close_path()
    c.clip()
    for y in range(220, 475, 53):
        shape(
            c,
            RED,
            (317, y),
            (349, y - 6, 371, y - 29, 383, y - 42),
            (383, y - 14),
            (378, y - 7, 352, y + 20, 317, y + 28),
        )
    c.set_source_rgba(0, 0.05, 0.28, 0.39)
    c.rectangle(361, 200, 21, 220)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.65)
    c.rectangle(326, 200, 7, 220)
    c.fill()
    c.restore()
    oval(c, 350, 227, 32, 10, WHITE, INK, 5)
    oval(c, 350, 227, 17, 5, RED)
    line(c, INK, 8, (350, 226), (356, 210, 343, 205, 350, 190))


def light(c, x, y, r, strength):
    q = cairo.RadialGradient(x, y, 0, x, y, r)
    q.add_color_stop_rgba(0, 1, 0.76, 0, 0.64 * strength)
    q.add_color_stop_rgba(0.52, 1, 0.62, 0, 0.26 * strength)
    q.add_color_stop_rgba(1, 1, 0.57, 0.0, 0)
    c.set_source(q)
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    c.fill()


def flame(c, x, y, t, s, wind=0):
    if s < 0.01:
        return
    f = 1 + 0.036 * sin(8 * t) + 0.022 * sin(13 * t)
    c.save()
    c.translate(x, y)
    c.rotate(0.95 * wind)
    c.scale(s, s * f)
    p = 10 * sin(6 * t) + 5 * sin(13 * t)
    light(c, 0, -54, 91, 0.9)
    shape(
        c,
        "FF6811",
        (0, 2),
        (-58, -5, -54, -63, -25, -85),
        (-26, -69, -16, -62, -16, -62),
        (0, -99, -10, -114, p, -140),
        (6 + p, -105, 44, -89, 33, -54),
        (40, -58, 46, -66, 44, -75),
        (57, -51, 46, -5, 0, 2),
        edge=INK,
        w=5,
    )
    shape(
        c,
        GOLD,
        (0, 0),
        (-43, -8, -44, -45, -26, -62),
        (-23, -51, -14, -48, -14, -48),
        (1, -63, 7, -86, p + 1, -112),
        (30, -72, 15, -74, 27, -47),
        (32, -40, 39, -43, 41, -50),
        (41, -23, 25, -5, 0, 0),
    )
    shape(c, WHITE, (0, -4), (-32, -18, -7, -41, 3, -61), (3, -42, 39, -17, 0, -4))
    c.restore()


def smoke(c, age, wind):
    if not 0 < age < 2.5:
        return
    for j in range(3):
        v = (age - 0.24 * j) / 1.93
        if not 0 < v < 1:
            continue
        x = 350 + 26 * sin(5 * v + j * 0.7) * v + wind * (72 * v + 26 * sin(v * pi))
        y = 193 - 126 * v
        w = 9 + 23 * v
        c.save()
        c.push_group()
        line(
            c,
            "546BA7",
            10 - 5 * v,
            (x, y),
            (x - w, y - 16, x + w, y - 19, x + w * 0.4, y - 36),
        )
        line(
            c,
            "C7F5FF",
            4,
            (x - 2, y),
            (x - w - 2, y - 16, x + w - 2, y - 19, x + w * 0.4 - 2, y - 36),
        )
        c.pop_group_to_source()
        c.paint_with_alpha((1 - v) * ease(v, 0, 0.12))
        c.restore()


def match(c, t):
    reach = ease(t, 0.32, 1.20) * (1 - ease(t, 1.31, 1.92))
    if reach < 0.001:
        return
    c.save()
    c.translate(350 + 176 * (1 - reach), 190 - 51 * (1 - reach) + 14 * sin(reach * pi))
    scale = ease(reach, 0, 0.38)
    c.scale(scale, scale)
    c.rotate(0.27 + 0.22 * reach)
    line(c, INK, 21, (0, 0), (128, 0))
    line(c, "F39B32", 13, (0, 0), (128, 0))
    line(c, "FFF3A1", 4, (9, -3), (125, -3))
    oval(c, 0, 0, 18, 14, RUBY, INK, 4)
    c.rotate(-0.27 - 0.22 * reach)
    flame(c, 0, -7, t, 0.46)
    c.restore()


def draw(c, i, t):
    """Draw the birthday prop into the caller's 700 x 700 user space."""
    c.save()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    clock = {0: 0, 1: 6, 9: 58, 10: 63}[i] + t
    wind = 0
    age = -1
    if i == 0:
        size = 0.91 + 0.08 * ease(t, 0, 0.4) + 0.03 * ease(t, 0.4, 6)
        strength = 1
    elif i == 1:
        size = 1.02 + 0.044 * ease(t, 0.14, 0.69) - 0.084 * ease(t, 2.55, 2.97)
        strength = 1 - ease(t, 1.3, 2.60)
        age = t - 2.53
    elif i == 9:
        size = 0.9 + 0.175 * ease(t, 0.18, 0.67) - 0.075 * ease(t, 3.5, 5)
        strength = 0
    else:
        size = 1 + 0.04 * ease(t, 0.6, 1.4) - 0.067 * ease(t, 4.4, 4.9)
        wind = ease(t, 4.4, 4.73)
        strength = ease(t, 1.2, 1.72) * (1 - wind)
        age = t - 4.68
    c.translate(350, 350)
    c.scale(size, size)
    c.translate(-350, -350)
    cake(c)
    for side in (-1, 1):
        swirl(c, 350 + side * 87, 366, 0.72)
        cherry(c, 350 + side * 136, 343, 0.92, side)
        swirl(c, 350 + side * 196, 405, 1.05)
    stick(c)
    for side in (-1, 1):
        cherry(c, 350 + side * 148, 408, 0.86, side)
        swirl(c, 350 + side * 90, 450, 0.92)
    swirl(c, 350, 467, 0.66)
    if i == 10:
        match(c, t)
        for j in range(3):
            v = (t - 4.4 - 0.042 * j) / 0.54
            if 0 < v < 1:
                x = 87 + 389 * v
                y = 114 + 26 * j
                length = 110 * sin(v * pi)
                line(c, MID, 8, (x, y), (x + length, y - 5))
                line(c, AQUA, 4, (x, y - 2), (x + length, y - 7))
    flame(c, 350, 191, clock, strength, wind)
    smoke(c, age, wind)
    c.restore()
