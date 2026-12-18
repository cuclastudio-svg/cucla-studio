"""Saigon bánh mì and a fictional 40K ticket. Local origin at prop centre."""

from math import sin

import cairocffi as ca
import avatar as a
from ink import N, W, dot, label, line, poly


def _start(c, x, y, w, angle):
    c.save()
    c.new_path()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(w / 480, w / 480)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    c.set_line_join(ca.LINE_JOIN_ROUND)


def _cilantro(c, x, y, angle):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    edge = "073E31"
    line(c, [(4, 0), (25, -8), (44, -11)], edge, 8)
    line(c, [(4, 0), (25, -8), (44, -11)], "A5E52D", 3)
    for xx, yy, rot in [
        (15, -2, -0.9),
        (22, -7, 0.96),
        (34, -10, -0.55),
        (46, -12, 0.22),
    ]:
        c.save()
        c.translate(xx, yy)
        c.rotate(rot)
        a.path(
            c,
            "2AC755",
            [
                (0, 0),
                (4, -14, 14, -17, 14, -9),
                (23, -21, 31, -11, 24, -4),
                (39, -6, 36, 7, 25, 6),
                (27, 14, 17, 15, 13, 9),
                (8, 16, 1, 8, 0, 0),
            ],
            3.2,
            edge,
        )
        poly(c, [(1, 0), (13, -7), (8, -1), (25, -3), (12, 2), (18, 7)], "A0F441")
        c.restore()
    c.restore()


def _score(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    # Raised ear, pale opened crumb, caramelised edge.
    poly(c, [(-38, 51), (-19, 20), (6, 5), (39, 0), (22, 22), (-7, 39)], "BF4D0F")
    poly(c, [(-35, 48), (-20, 23), (6, 8), (33, 3), (15, 19), (-7, 34)], "FFDF7A")
    poly(c, [(-28, 39), (-17, 23), (6, 10), (26, 6), (8, 15)], "FFFFBF")
    poly(c, [(-31, 50), (-6, 40), (25, 21), (8, 39)], "FFB736")
    c.restore()


def bread(c, x, y, w, angle, t):
    """Filled, paper-wrapped bánh mì. The bread stays rigid in the grip."""
    _start(c, x, y, w, angle)
    base = [
        (-229, 12),
        (-230, -29, -158, -69, -88, -62),
        (159, -57),
        (235, -57, 249, 36, 193, 69),
        (132, 107, -113, 108, -184, 77),
        (-209, 65, -223, 38, -229, 12),
    ]
    c.save()
    c.translate(0, 8)
    a.path(c, N, base, 6)
    c.restore()
    a.path(c, "BD490C", base, 8)
    a.path(
        c,
        "FA9419",
        [
            (-222, 12),
            (-179, 8),
            (223, 4),
            (210, 81, 140, 75, 67, 84),
            (-133, 93, -200, 75, -222, 12),
        ],
        2,
        "DF650F",
    )
    a.curve(c, [(-175, 64), (-103, 99, 114, 104, 176, 72)], "FCAD46", 4)
    a.path(
        c,
        "FFE387",
        [
            (-223, 14),
            (-158, -30),
            (227, -10),
            (213, 42, 177, 55, 134, 57),
            (54, 64, -184, 78, -223, 14),
        ],
        4,
        "823712",
    )
    # Pâté, cucumber with peel, then slices of chả lụa.
    a.path(
        c,
        "80311A",
        [
            (-204, 9),
            (-151, -34),
            (206, -23),
            (220, 6, 193, 45, 150, 45),
            (96, 51, -164, 69, -204, 9),
        ],
        4,
        "521A14",
    )
    a.path(
        c,
        "97E52A",
        [(-221, 2), (-158, -17), (227, -13), (222, 6), (102, 29), (-213, 28)],
        5,
        "074A31",
    )
    line(c, [(-216, 9), (210, -3)], "E2FF9E", 7)
    for xx, yy, angle_ in [
        (-164, 7, -0.19),
        (-40, 10, 0.13),
        (24, 8, -0.12),
        (93, 8, 0.11),
        (162, 4, -0.22),
    ]:
        c.save()
        c.translate(xx, yy)
        c.rotate(angle_)
        a.path(
            c,
            "D36B4A",
            [(-50, 0), (49, -10), (48, 9), (41, 51, -35, 54, -48, 22)],
            4,
            "5F2516",
        )
        a.path(
            c,
            "FFD1AA",
            [(-49, -6), (46, -14), (47, 7), (39, 39, -33, 43, -49, 14)],
            3,
            "923B25",
        )
        a.curve(c, [(-39, 15), (-17, 31, 20, 30, 35, 12)], "FFF3C6", 4)
        for px, py in [(-22, 11), (-10, 6), (13, 14), (26, 3)]:
            dot(c, px, py, 2, "A76643")
        c.restore()
    for xx, yy, angle_ in [
        (-172, 0, -0.23),
        (-35, 6, 0.2),
        (43, 3, -0.2),
        (113, 7, 0.24),
        (185, -2, -0.17),
    ]:
        c.save()
        c.translate(xx, yy)
        c.rotate(angle_)
        for j, color in enumerate(("FFF7CF", "FF5A13", "FF9822")):
            line(c, [(-37, j * 10 - 8), (36 - j * 4, j * 8 - 16)], "8C3211", 12)
            line(c, [(-37, j * 10 - 8), (36 - j * 4, j * 8 - 16)], color, 8)
        c.restore()
    a.path(
        c,
        "61C733",
        [(-57, 27), (-3, 25), (64, 13), (115, 17), (128, 25), (29, 37), (-44, 40)],
        3,
        "135330",
    )
    line(c, [(-48, 31), (7, 29), (64, 19), (105, 21)], "E1FF99", 5)
    for j in range(5):
        dot(c, 46 + j * 11, 27 - j * 0.95, 1.5, "F6FFD7")
    _cilantro(c, -153, 0, 3.12 + 0.055 * sin(t * 4))
    _cilantro(c, -21, 6, 0.58 + 0.05 * sin(t * 4 + 0.32))
    _cilantro(c, 139, 9, 0.46 + 0.06 * sin(t * 4 + 0.6))
    # Top crust tapers toward the ends, leaving a wide opening for the filling.
    top = [
        (-227, -11),
        (-222, -71, -142, -92, -40, -97),
        (89, -104, 217, -82, 229, -22),
        (234, 0, 214, -6, 190, -9),
        (78, -16, 11, -5, -59, -7),
        (-128, -9, -189, 7, -227, -11),
    ]
    a.path(c, "E4790C", top, 8)
    a.path(
        c,
        "FFB222",
        [
            (-217, -23),
            (-191, -78, -113, -81, -28, -89),
            (83, -99, 191, -75, 218, -31),
            (131, -48, 25, -15, -53, -23),
            (-91, -27, -185, -9, -217, -23),
        ],
        1,
        "FFB222",
    )
    a.curve(c, [(-205, -48), (-155, -100, 98, -116, 190, -60)], "FFE788", 6)
    a.curve(c, [(-190, -53), (-171, -71, -71, -85, -33, -84)], "FFF4BC", 4)
    for details in [
        (-176, -62, 0.65),
        (-40, -82, 0.97),
        (47, -83, 1),
        (130, -73, 0.83),
        (182, -47, 0.49),
    ]:
        _score(c, *details)
    for j in range(31):
        px = -191 + ((j * 89) % 381)
        py = -28 - (j * 17) % int(46 - 0.0009 * px * px)
        dot(c, px, py, 1.5 + (j % 3) * 0.36, "B9520F" if j % 2 else "FFEE93", 0.8)
    # White wax-paper sleeve, folded seam and a cobalt printed wheat motif.
    a.path(
        c,
        "91B4D9",
        [
            (-156, -85),
            (-133, -94),
            (-62, -101),
            (-65, -40),
            (-49, 71),
            (-55, 101),
            (-139, 103),
            (-156, 74),
            (-164, -6),
        ],
        7,
    )
    poly(
        c,
        [
            (-152, -83),
            (-130, -91),
            (-66, -97),
            (-69, -35),
            (-56, 58),
            (-133, 76),
            (-153, 58),
            (-160, -4),
        ],
        W,
    )
    poly(c, [(-154, -69), (-137, -78), (-124, 51), (-151, 52)], "D7F4FF")
    poly(c, [(-144, 77), (-61, 61), (-69, 96), (-135, 98)], "DFF8FF")
    for off in (-63, 50):
        line(c, [(-154, off), (-73, off - 9)], "164B92", 6)
        line(c, [(-154, off + 8), (-73, off - 1)], "28BDE6", 4)
    dot(c, -111, -10, 35, "134989")
    c.save()
    c.translate(-111, -10)
    c.rotate(0.49)
    line(c, [(0, 25), (0, -21)], "FFC535", 3)
    for j in range(3):
        for sign in (1, -1):
            yy = 12 - j * 10
            poly(
                c,
                [
                    (0, yy),
                    (11 * sign, yy - 5),
                    (15 * sign, yy - 14),
                    (5 * sign, yy - 10),
                ],
                "FFDC47",
            )
    poly(c, [(0, -13), (5, -21), (0, -28), (-5, -21)], "FFF381")
    c.restore()
    c.restore()


def cash(c, x, y, w, angle, t):
    """Candy-mint play voucher with die-cut notches and one value label."""
    _start(c, x, y, w, angle)
    ticket = [
        (-233, -75),
        (-215, -94),
        (212, -94),
        (232, -75),
        (232, -22),
        (205, -21, 205, 21, 232, 22),
        (232, 74),
        (214, 93),
        (-214, 93),
        (-233, 74),
        (-233, 22),
        (-205, 21, -205, -21, -233, -22),
    ]
    c.save()
    c.translate(2, 7)
    a.path(c, N, ticket, 7)
    c.restore()
    a.path(c, "4BDCAF", ticket, 8)
    poly(
        c,
        [
            (-228, -72),
            (-212, -89),
            (209, -89),
            (226, -73),
            (225, -58),
            (129, 73),
            (-200, 79),
            (-225, 65),
            (-225, 27),
            (-207, 10),
            (-207, -10),
            (-228, -27),
        ],
        "97FAD3",
    )
    poly(c, [(-220, -77), (-211, -89), (1, -89), (-120, 74), (-195, 72)], "C8FFE0")
    inside = [
        (-213, -64),
        (-203, -75),
        (199, -75),
        (212, -63),
        (212, -33),
        (185, -15, 185, 15, 212, 33),
        (212, 63),
        (199, 75),
        (-201, 75),
        (-213, 64),
        (-213, 32),
        (-187, 16, -187, -16, -213, -32),
        (-213, -64),
    ]
    a.path(c, "9FF7CF", inside, 5, "0D664F")
    for j in range(8):
        line(c, [(-49, -65 + j * 17.5), (-49, -57 + j * 17.5)], "297A65", 4)
    dot(c, -121, 0, 59, "1AB692")
    dot(c, -121, 0, 53, "D8FFE4")
    a.face(c, -178, -57, 116)
    label(c, "40K", 65, 3, 98, "46BE9B", "black", 210, "m")
    label(c, "40K", 65, -3, 98, "093B43", "black", 210, "m")
    for xx, yy in [(-177, -50), (-73, 48), (179, -49)]:
        r = 11 + 2 * sin(4 * t + xx)
        poly(
            c,
            [
                (xx - r, yy),
                (xx - 3, yy - 3),
                (xx, yy - r),
                (xx + 3, yy - 3),
                (xx + r, yy),
                (xx + 3, yy + 3),
                (xx, yy + r),
                (xx - 3, yy + 3),
            ],
            W,
        )
    c.restore()
