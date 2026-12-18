"""Cục Lạ V8.1. Keep V8 portrait geometry. All body parts use a single clock and common grip points."""

import math
from functools import lru_cache

INK = "0B0F19"
GOLD = "FFC700"


@lru_cache(None)
def _rgb(hex_color):
    return tuple(int(hex_color[n : n + 2], 16) / 255 for n in (0, 2, 4))


def _poly(c, fill, *verts):
    c.move_to(*verts[0])
    for vertex in verts[1:]:
        c.line_to(*vertex)
    c.close_path()
    if fill:
        c.set_source_rgb(*_rgb(fill))
        c.fill()
    else:
        c.clip()


def _disc(c, fill, x, y, r):
    c.arc(x, y, r, 0, math.tau)
    c.set_source_rgb(*_rgb(fill))
    c.fill()


def _step(t):
    a = max(0.0, min(t, 1.0))
    return a * a * (3 - 2 * a)


def _pulse(t, width):
    return math.exp(-((t / width) ** 2))


def _lens(c, x, y, w, h, on_glass=None):
    c.save()
    c.translate(x, y)
    c.scale(w / 86, h / 60)
    if on_glass is not None:
        on_glass(c.get_matrix())
    _poly(
        c,
        INK,
        (-48, -18),
        (-30, -35),
        (33, -35),
        (47, -20),
        (47, 13),
        (26, 34),
        (-26, 34),
        (-48, 12),
    )
    _poly(
        c,
        "BC640A",
        (-43, -16),
        (-28, -30),
        (30, -30),
        (42, -18),
        (42, 11),
        (24, 29),
        (-24, 29),
        (-43, 10),
    )
    _poly(
        c,
        GOLD,
        (-43, -16),
        (-28, -30),
        (30, -30),
        (42, -18),
        (42, -5),
        (15, 22),
        (-30, 22),
        (-43, 10),
    )
    _poly(
        c, "FFE976", (-43, -16), (-28, -30), (30, -30), (36, -23), (-26, -23), (-43, -8)
    )
    _poly(
        c,
        INK,
        (-34, -13),
        (-24, -22),
        (25, -22),
        (34, -13),
        (34, 8),
        (20, 21),
        (-19, 21),
        (-34, 8),
    )
    _poly(
        c,
        "11325A",
        (-28, -11),
        (-21, -16),
        (22, -16),
        (28, -10),
        (28, 5),
        (17, 15),
        (-17, 15),
        (-28, 5),
    )
    _poly(c, "245C93", (-28, -11), (-21, -16), (22, -16), (28, -10), (28, -6), (-28, 3))
    _poly(c, "50CBFF", (-21, -16), (-4, -16), (-25, 8), (-28, 5), (-28, -8))
    _poly(c, "C9F5FF", (1, -16), (8, -16), (-18, 14), (-22, 11))
    _poly(c, "488AC6", (16, 14), (28, 1), (28, 5), (17, 15), (8, 15))
    c.restore()


def _eye(c, glance, dy, open_eye, tension, width=1):
    # The upper lid comes down at the bridge when concentrating.
    c.save()
    c.translate(142, 137)
    c.scale(1, max(0.065, open_eye))
    crest = -31 + 17 * tension
    _poly(
        c,
        INK,
        (-84, -45),
        (-8, crest - 6),
        (66, -47),
        (73, -10),
        (60, 16),
        (29, 39),
        (-21, 40),
        (-60, 23),
        (-79, -1),
    )
    _poly(
        c,
        None,
        (-74, -34),
        (-8, crest + 2),
        (61, -37),
        (65, -11),
        (53, 11),
        (26, 32),
        (-20, 32),
        (-54, 16),
        (-69, -4),
    )
    c.set_source_rgb(1, 1, 1)
    c.paint()
    _poly(
        c,
        "C6D6E4",
        (-80, -48),
        (70, -48),
        (68, -13),
        (22, -14),
        (-12, crest + 15),
        (-70, -12),
    )
    # The iris keeps its shape as the eyelid closes.
    c.scale(1, 1 / max(0.065, open_eye))
    c.translate(glance, dy)
    c.scale(1/width, 1)
    _disc(c, INK, 0, 0, 35)
    _disc(c, "CF640A", 0, 0, 30)
    _disc(c, "FFAD00", 0, 3, 27)
    _disc(c, "FFDC33", 0, 8, 21)
    _disc(c, INK, 0, -1, 18)
    _disc(c, "FFFFFF", -8, -10, 6)
    _disc(c, "FFFFFF", 10, 8, 2.8)
    c.restore()


def _portrait(c, t, beat, lift, lean, gaze, look_y, lid, tension, on_glass=None, turn=0.0):
    c.save()
    c.translate(123, 190 + lift)
    c.rotate(lean)
    c.translate(-123, -190)
    # Graphite shell, two broad planes and a single reflected rim.
    _poly(
        c,
        INK,
        (24, 98),
        (54, 50),
        (160, 36),
        (215, 71),
        (232, 122),
        (220, 172),
        (180, 206),
        (128, 222),
        (71, 206),
        (29, 164),
    )
    _poly(
        c,
        "252E40",
        (32, 99),
        (60, 57),
        (158, 43),
        (208, 76),
        (223, 120),
        (209, 165),
        (174, 196),
        (126, 212),
        (76, 198),
        (37, 160),
    )
    _poly(
        c,
        "3D495D",
        (32, 99),
        (53, 71),
        (89, 81),
        (53, 126),
        (55, 159),
        (76, 198),
        (37, 160),
    )
    _poly(c, "72819A", (32, 99), (40, 89), (46, 98), (40, 128), (49, 163), (37, 157))
    _poly(
        c,
        "131926",
        (58, 155),
        (91, 181),
        (148, 189),
        (202, 155),
        (214, 96),
        (224, 121),
        (211, 166),
        (176, 200),
        (127, 214),
        (77, 199),
    )
    _poly(c, "343E50", (101, 193), (135, 199), (170, 191), (151, 201), (125, 205))
    # The eye aperture travels over the shell. The iris stays round.
    depth = abs(turn)
    if turn:
        c.save()
        c.translate(142 + 32*turn, 137 - 3*depth)
        c.scale(1-.29*depth, 1)
        c.translate(-142, -137)
    _eye(c, gaze, look_y, lid, tension, 1-.29*depth)
    if turn:
        c.restore()
    # Ratcheted strap and hinge sit behind both lenses.
    c.save()
    c.translate(133, 67 + 4 * math.sin(beat * 22) * _pulse(beat - 0.1, 0.19))
    c.rotate(-0.102 - lean * 0.18)
    c.translate(-133, -67)
    _poly(
        c,
        INK,
        (23, 74),
        (71, 44),
        (208, 40),
        (227, 73),
        (222, 101),
        (60, 118),
        (23, 110),
    )
    _poly(c, "96501D", (29, 79), (66, 56), (68, 108), (29, 103))
    _poly(c, "F5A20C", (29, 79), (66, 56), (64, 70), (29, 91))
    _poly(c, INK, (42, 70), (59, 61), (64, 108), (43, 106))
    _poly(c, "BCC9DA", (47, 73), (54, 70), (58, 102), (48, 101))
    _poly(c, GOLD, (111, 63), (145, 59), (171, 73), (162, 86), (134, 76), (112, 93))
    if turn:
        _poly(c,"9D5C22",(32,78),(215,60),(219,85),(36,102))
        _poly(c,GOLD,(32,78),(215,60),(217,69),(34,85))
    # The far lens recedes; the near lens retains its rim and thickness.
    _lens(c, 93 + 33*turn + 12*depth, 64 + 3*turn,
          89*(1-.38*max(0,-turn)), 63-5*max(0,-turn), on_glass)
    _lens(c, 185 + 33*turn - 12*depth, 64 - 3*turn,
          74*(1-.38*max(0,turn)), 62-5*max(0,turn), on_glass)
    _disc(c, INK, 35, 94, 5)
    _disc(c, GOLD, 35, 94, 2.5)
    c.restore()
    c.restore()


# (first reaction, resting roll, horizontal target, vertical target, concentration)
_POSES = (
    (0.65, -0.06, 18, -4, 0.42),
    (1.3, 0.04, 21, -6, 0.04),
    (1.3, -0.09, 15, 2, 0.91),
    (1.1, 0.04, 21, -1, 0.55),
    (1.1, -0.04, 10, -6, 0.8),
    (1, 0.09, 18, 1, 0.36),
    (1, -0.085, 16, -8, 0.05),
    (1.1, 0.035, 11, 4, 0.39),
    (1.1, -0.08, 21, -5, 0.05),
    (1.2, 0.075, 18, 4, 0.97),
    (1.2, -0.04, 20, -5, 0.2),
)


from math import sin, cos
from ink import src, line, dot, poly as polygon, rect


def poly(c, col, pts):
    polygon(c, pts, col)


from dataclasses import dataclass
import cairocffi as ca

STEEL = "879FBF"
LIGHT = "DFEBFE"
ICE = "F9FCFF"
SHADE = "405371"
BRASS = "D37309"
W, H = 420, 440
MODES = ("hold", "book", "lens", "flask", "point")
CAST = (
    "hold",
    "hold",
    "lens",
    "point",
    "hold",
    "book",
    "point",
    "flask",
    "lens",
    "hold",
    "hold",
)


def path(c, fill, points, width=6, edge=INK):
    c.new_path()
    for p in points:
        if len(p) == 2:
            c.line_to(*p)
        else:
            c.curve_to(*p)
    c.close_path()
    src(c, fill)
    c.fill_preserve()
    src(c, edge)
    c.set_line_width(width)
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.stroke()


def curve(c, pts, col, width):
    c.new_path()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.curve_to(*p)
    src(c, col)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    c.set_line_width(width)
    c.stroke()


def face(c, x, y, size):
    # The same graphite shell, visor hinge, lenses and iris as the actor.
    c.save()
    c.translate(x, y)
    c.scale(size / 240, size / 240)
    c.translate(-8, -4)
    head(c, 0, 6, 0, -0.045, 12, 0, 0.99, 0.56)
    c.restore()


def head(c, clock, beat, lift, lean, gaze, dy, lid, focus, on_glass=None, turn=0.0):
    # A thin silver contour to separate the black head from the midnight sky.
    c.save()
    c.translate(123, 190 + lift)
    c.rotate(lean)
    c.translate(-123, -190)
    path(
        c,
        INK,
        [
            (23, 76),
            (51, 54),
            (159, 37),
            (216, 71),
            (232, 122),
            (220, 172),
            (180, 206),
            (128, 222),
            (71, 206),
            (29, 164),
            (24, 103),
        ],
        5,
        "AFD8FD",
    )
    c.save()
    c.translate(133, 67 + 4 * sin(beat * 22) * _pulse(beat - 0.1, 0.19))
    c.rotate(-0.102 - lean * 0.18)
    path(
        c,
        INK,
        [
            (-111, 8),
            (-90, -6),
            (-90, -22),
            (-71, -38),
            (-5, -38),
            (6, -24),
            (26, -38),
            (79, -38),
            (94, -21),
            (94, 19),
            (87, 32),
            (77, 34),
            (70, 32),
            (-77, 39),
            (-110, 42),
        ],
        4,
        "B4DAF7",
    )
    c.restore()
    c.restore()
    _portrait(c, clock, beat, lift, lean, gaze, dy, lid, focus, on_glass, turn)


def ribbon(c, time, pull):
    c.save()
    c.translate(134, 306)
    c.rotate(0.14 * sin(3.23 * time) - 0.12 * pull)
    path(
        c,
        "F82446",
        [
            (0, 9),
            (-43, 22),
            (-82, 0),
            (-113, 8),
            (-98, -13),
            (-110, -34),
            (-76, -42),
            (-37, -13),
            (2, -24),
        ],
        7,
    )
    poly(c, "FF9B90", [(-103, -31), (-76, -38), (-38, -8), (-54, -10), (-77, -28)])
    poly(c, "990F36", [(-81, -36), (-65, -4), (-44, 18), (-35, -10)])
    poly(c, "C11435", [(-104, 1), (-94, -12), (-71, -14), (-66, -3)])
    c.restore()


def foot(c, x, y, angle):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    path(
        c,
        STEEL,
        [
            (-20, -24),
            (17, -22),
            (22, -11),
            (42, -5, 46, 12, 29, 15),
            (-20, 15),
            (-32, 13, -30, -5, -20, -24),
        ],
        6,
    )
    poly(c, ICE, [(-21, -8), (16, -10), (35, 0), (2, -2), (-16, 7), (-24, 4)])
    poly(c, SHADE, [(-25, 6), (5, 10), (36, 4), (30, 12), (-20, 12)])
    c.restore()


def torso(c):
    # A separate liquid-metal chest tapering into the waistband.
    path(
        c,
        STEEL,
        [
            (151, 182),
            (123, 211, 117, 235, 133, 253),
            (143, 267, 108, 276, 117, 310),
            (234, 310),
            (244, 278, 211, 270, 221, 246),
            (232, 219, 212, 210, 195, 180),
        ],
        7,
    )
    poly(
        c,
        SHADE,
        [
            (132, 223),
            (139, 237),
            (172, 248),
            (199, 241),
            (185, 259),
            (219, 235),
            (214, 219),
            (170, 204),
        ],
    )
    path(
        c,
        ICE,
        [
            (139, 230),
            (151, 244, 145, 266, 137, 273),
            (129, 288, 138, 300, 165, 299),
            (153, 283, 169, 260, 188, 256),
            (158, 252),
        ],
        1,
        ICE,
    )
    poly(
        c,
        "B3F1FF",
        [(209, 241), (216, 237), (210, 262), (224, 282), (211, 269), (207, 253)],
    )
    poly(c, LIGHT, [(176, 275), (198, 258), (194, 272), (212, 292), (183, 293)])
    poly(c, SHADE, [(120, 286), (165, 298), (220, 279), (231, 311), (127, 311)])
    dot(c, 144, 255, 4, ICE)


def arm(c, shoulder, elbow, hand):
    # Rounded chrome tubes with a hard reflected stripe.
    sx, sy = shoulder
    ex, ey = elbow
    hx, hy = hand

    def stroke(shade, width, shift):
        a = lambda x: x + shift
        curve(
            c,
            [
                (a(sx), sy),
                (a(sx * 0.5 + ex * 0.5), sy - 7, a(ex), ey - 7, a(ex), ey),
                (a(ex), ey + 12, a(hx), hy - 8, a(hx), hy),
            ],
            shade,
            width,
        )

    stroke(INK, 32, 0)
    stroke(STEEL, 21, 0)
    stroke(ICE, 8, -4)


def pants(c, left, right, tug, clock, legs=None):
    """legs: ((dx, dy), (dx, dy)) shoe offsets. Each trouser leg follows its own
    shoe: the hip stays pinned, the cuff moves fully with the shoe (V41)."""
    if legs and any(v for leg in legs for v in leg):
        return _pants_legs(c, left, right, tug, clock, legs)
    l, ly = left
    r, ry = right
    mid = (ly + ry) * 0.5 + 25
    bot = 382 + 3 * sin(clock * 2.8) - 10 * tug
    # Keep the lower side seams below the belt at deep hip rotation.
    seam = max(327, ry + 23)
    right_fold = max(bot - 39, ry + 33)
    left_fold = max(326, ly + 23)
    # Pin both corners to the hands. Loose folds and the hems lag behind the tug.
    path(
        c,
        "E38C0A",
        [
            (l - 10, ly),
            (l + 26, ly + 9, 161, mid + 4, 180, mid),
            (211, mid - 2, r - 14, ry + 3, r + 9, ry),
            (r + 11, ry + 21),
            (279, seam, 296, max(344, seam + 5), 261, bot - 9),
            (255, bot + 5),
            (201, bot + 8),
            (178, bot - 10),
            (154, bot + 7),
            (100, bot + 4),
            (95, bot - 8),
            (70, 356, 65, 337, l - 11, ly + 20),
        ],
        8,
    )
    path(
        c,
        GOLD,
        [
            (l - 4, ly + 14),
            (130, mid + 20, 199, mid + 16, r + 1, ry + 16),
            (r + 10, min(ry + 50, bot - 20)),
            (230, bot - 25),
            (192, bot - 17),
            (183, bot - 31),
            (160, bot - 7),
            (109, bot - 14),
            (83, 349, 80, left_fold, l - 4, ly + 14),
        ],
        1,
        GOLD,
    )
    poly(
        c,
        "FFE959",
        [
            (l - 2, ly + 25),
            (123, mid + 28),
            (108, mid + 31),
            (91, bot - 40),
            (86, bot - 51),
        ],
    )
    poly(
        c,
        "FFAE00",
        [
            (l + 2, ly + 29),
            (150, mid + 26),
            (168, mid + 22),
            (116, bot - 52),
            (132, bot - 33),
            (100, bot - 46),
        ],
    )
    poly(
        c,
        BRASS,
        [
            (r + 4, ry + 22),
            (r - 20, ry + 44),
            (r - 7, ry + 42),
            (231, bot - 26),
            (266, right_fold),
        ],
    )
    poly(
        c,
        "BD5708",
        [
            (178, bot - 16),
            (183, bot - 44),
            (192, bot - 25),
            (216, bot - 17),
            (205, bot - 9),
        ],
    )
    # Top fold is deliberately much thicker than the bottom seams.
    path(
        c,
        "F2A00B",
        [
            (l - 13, ly - 6),
            (124, ly + 2, 150, mid - 6, 179, mid - 7),
            (207, mid - 8, 236, ry, r + 12, ry - 6),
            (r + 15, ry + 12),
            (212, mid + 15, 191, mid + 18, 177, mid + 15),
            (143, mid + 16, 108, ly + 21, l - 15, ly + 12),
        ],
        5,
    )
    curve(
        c,
        [
            (l - 7, ly),
            (134, ly + 12, 161, mid + 5, 183, mid),
            (218, mid - 2, 231, ry + 12, r + 10, ry),
        ],
        "FFF17D",
        6,
    )
    # Two turned hems. A tiny gold bolt is the only hardware.
    for a, b, d in ((98, 151, 4), (202, 257, -6)):
        path(
            c,
            "FFB400",
            [(a - 4, bot - 14), (b + 4, bot - 12 + d), (b, bot + 5 + d), (a, bot + 2)],
            5,
        )
        line(c, [(a, bot - 10), (b, bot - 8 + d)], "FFE455", 3)
    dot(c, 178, mid + 5, 8, INK)
    dot(c, 178, mid + 4, 4, ICE)
    line(c, [(178, mid + 16), (179, mid + 31), (173, mid + 37)], BRASS, 3)


def grip(c, pos, sign, mode="hold"):
    x, y = pos
    c.save()
    c.translate(x, y)
    c.scale(sign, 1)
    # Palm, visible thumb behind and three individual chrome knuckles curling over fabric.
    path(
        c,
        STEEL,
        [(-22, -5), (-22, -23, -3, -31, 11, -18), (26, -14, 24, 2, 13, 10), (-9, 11)],
        5,
    )
    path(c, LIGHT, [(3, -9), (14, -16, 26, -9, 23, 2), (20, 10, 13, 10, 9, 5)], 4)
    for j in [2, 1, 0]:
        xx = -15 + j * 10
        yy = -3 - 3 * (j == 1)
        path(
            c,
            "90A9C7",
            [
                (xx - 6, yy + 2),
                (xx - 6, yy - 9, xx + 7, yy - 10, xx + 7, yy + 1),
                (xx + 6, yy + 13),
                (xx + 5, yy + 21, xx - 6, yy + 21, xx - 6, yy + 11),
            ],
            3.3,
        )
        dot(c, xx, yy + 2, 4.4, ICE)
    c.restore()


@dataclass(frozen=True)
class Pose:
    mode: str
    left: tuple
    left_hand: tuple
    corner: tuple
    wrist: tuple
    lift: float
    kick: float
    beat: float
    clock: float
    focus: float

    @property
    def gripping(self):
        return int(math.dist(self.left_hand, self.left) < 2) + int(
            math.dist(self.corner, self.wrist) < 2
        )


def pose(i, t, mode=None):
    mode = mode or CAST[i]
    if mode not in MODES:
        raise ValueError(mode)
    at, roll, gx, gy, focus = _POSES[i]
    clock = t + i * 4.271
    beat = t - (4.43 if i == 10 and t > 3.25 else at)
    # Little preparatory dip, pull and snap. No hand detaches to make the tug.
    kick = (
        _pulse(beat - 0.11, 0.121)
        - 0.33 * _pulse(beat + 0.14, 0.078)
        - 0.21 * _pulse(beat - 0.31, 0.108)
    )
    second = beat - 2.78
    pull = kick + 0.62 * (_pulse(second, 0.15) - 0.28 * _pulse(second + 0.21, 0.08))
    loose = sin(clock * 2.8)
    l = (96 - 5 * pull, 271 + 3 * loose - 26 * pull)
    if mode == "hold":
        r = (256 + 6 * pull, 267 - 5 * loose - 21 * pull)
        hand = r
    else:
        r = (248 + 3 * loose, 291 + 4 * loose - 5 * pull)
        hand = {
            "book": (331 + 2 * loose, 301 + 5 * loose - 14 * kick),
            "lens": (305 + 8 * cos(3 * t), 247 + 9 * loose - 22 * kick),
            "flask": (314 + 5 * loose, 263 + 6 * loose - 20 * kick),
            "point": (302 + 7 * kick, 222 + 4 * loose - 15 * kick),
        }[mode]
    return Pose(mode, l, l, r, hand, pull, kick, beat, clock, focus)


def point(c, wrist):
    c.save()
    c.translate(*wrist)
    c.rotate(0.49)
    path(
        c,
        STEEL,
        [
            (-15, 13),
            (-26, -9),
            (-19, -21),
            (-13, -22),
            (-11, -58),
            (-10, -71, 7, -71, 8, -58),
            (9, -26),
            (22, -14),
            (23, 6),
            (9, 19),
        ],
        6,
    )
    line(c, [(-5, -57), (-5, -25)], ICE, 6)
    for j in range(3):
        path(
            c,
            LIGHT,
            [
                (0, -23 + 11 * j),
                (16, -21 + 11 * j),
                (23, -17 + 11 * j),
                (19, -10 + 11 * j),
                (0, -10 + 11 * j),
            ],
            3,
        )
    path(c, LIGHT, [(-20, -12), (-10, -22), (4, -15), (3, -6), (-9, -3), (-8, 4)], 4)
    c.restore()


def actor(c, i, t, mode=None):
    from props import draw as object_draw

    p = pose(i, t, mode)
    clock = p.clock
    beat = p.beat
    pull = p.lift
    k = p.kick
    at, roll, gx, gy, focus = _POSES[i]
    c.save()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    ribbon(c, clock, pull)
    foot(c, 123, 394, -0.055 + 0.055 * k)
    foot(c, 224, 394, 0.025 - 0.07 * k)
    torso(c)
    arm(c, (140, 221), (83 - 10 * pull, 231 - 12 * pull), p.left_hand)
    if p.mode == "hold":
        arm(c, (211, 223), (273 + 6 * pull, 229 - 10 * pull), p.wrist)
    else:
        arm(
            c,
            (211, 223),
            (
                (273 if p.mode == "book" else 259) + 6 * k,
                (312 if p.mode == "book" else 277) + 3 * sin(clock * 3),
            ),
            p.wrist,
        )
    pants(c, p.left, p.corner, pull, clock)
    grip(c, p.left_hand, 1)
    if p.mode == "hold":
        grip(c, p.wrist, -1)
    # The deadpan reaction is all in the asymmetrical glance and short blink.
    blink = max(_pulse(beat - off, 0.044) for off in (-0.124, 2.19, 4.23))
    shift = _step((beat - 1.58) / 0.14) - _step((beat - 2.20) / 0.115)
    lean = roll + 0.026 * sin(clock * 2.83) - 0.095 * k
    gx = gx - 14 * (1 - _step((beat + 0.1) / 0.15)) - 17 * shift + 4 * k
    if p.mode == "book":
        gx = 26 + 7 * sin(5 * t)
        gy = 8 + 2 * sin(2 * t)
        lean = 0.115 + 0.021 * sin(t * 3) - 0.07 * k
        focus = 0.78
    if p.mode in ("lens", "flask", "point"):
        gx = 28 - 18 * shift
        gy = 4 if p.mode != "point" else -6
    if p.mode == "hold" and beat > 1.48:
        gy += 15 * shift
    c.save()
    c.translate(48, 13 + 2 * sin(clock * 2.8))
    head(
        c,
        clock,
        beat,
        -6 * k,
        lean,
        gx,
        gy + sin(clock * 2) - 4 * k,
        (1 - 0.22 * focus + 0.14 * k) * (1 - blink),
        focus,
    )
    c.restore()
    if p.mode not in ("hold", "point"):
        c.save()
        c.translate(*p.wrist)
        c.rotate(0.028 * sin(clock * 3) + 0.05 * k)
        object_draw(c, p.mode, t)
        c.restore()
        grip(c, p.wrist, -1, p.mode)
    if p.mode == "point":
        point(c, p.wrist)
    c.restore()
    return p


def draw(c, x, y, height, i, t, mode=None):
    c.save()
    c.new_path()
    c.translate(x, y)
    c.scale(height / H, height / H)
    p = actor(c, i, t, mode)
    c.restore()
    return p


class _Bend:
    """Cairo proxy: maps user points through a per-leg displacement field."""

    def __init__(self, c, field):
        self._c, self._f = c, field

    def __getattr__(self, name):
        return getattr(self._c, name)

    def move_to(self, x, y):
        self._c.move_to(*self._f(x, y))

    def line_to(self, x, y):
        self._c.line_to(*self._f(x, y))

    def curve_to(self, x1, y1, x2, y2, x3, y3):
        self._c.curve_to(*self._f(x1, y1), *self._f(x2, y2), *self._f(x3, y3))

    def arc(self, x, y, r, a0, a1):
        self._c.arc(*self._f(x, y), r, a0, a1)


def leg_field(legs, top=318.0, bot=392.0, mid=178.0):
    """Displacement of a trouser point: 0 at the hip, full shoe offset at the cuff."""
    (lx, ly), (rx, ry) = legs

    def f(x, y):
        w = min(1.0, max(0.0, (y - top) / (bot - top)))
        w = w * w * (3 - 2 * w)
        # Blend sides across the crotch so the seam never tears.
        side = min(1.0, max(0.0, (x - (mid - 18)) / 36))
        dx = lx * (1 - side) + rx * side
        dy = ly * (1 - side) + ry * side
        return x + dx * w, y + dy * w

    return f


def _pants_legs(c, left, right, tug, clock, legs):
    pants(_Bend(c, leg_field(legs)), left, right, tug, clock)

