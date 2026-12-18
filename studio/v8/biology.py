"""Oxygen — transparent 700-unit scientific illustrations. Local shot time in seconds."""

from math import sin, cos, radians, tau
from functools import lru_cache
import cairocffi as cairo

INK = "08162e"
CYAN = "4cc9ff"
MINT = "46ffe4"
WHITE = "ffffff"
RED = "ff4756"


def ease(x):
    x = min(max(0, x), 1)
    return x * x * (3 - 2 * x)


@lru_cache(None)
def rgb(s):
    return tuple(channel / 255 for channel in bytes.fromhex(s))


def paint(c, color, alpha=1):
    c.set_source_rgba(*rgb(color), alpha)


def finish(c, fill, edge, width, opacity):
    if fill:
        paint(c, fill, opacity)
        c.fill_preserve()
    if edge:
        paint(c, edge, opacity)
        c.set_line_width(width)
        c.stroke()
    else:
        c.new_path()


def path(c, points, fill=None, edge=None, width=4, opacity=1):
    c.new_path()
    c.move_to(*points[0])
    for p in points[1:]:
        if len(p) == 6:
            c.curve_to(*p)
        else:
            c.line_to(*p)
    if fill:
        c.close_path()
    finish(c, fill, edge, width, opacity)


def oval(c, x, y, rx, ry, fill, edge=None, w=4, alpha=1):
    c.new_path()
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, tau)
    c.restore()
    finish(c, fill, edge, w, alpha)


def lungs(c, t, start=0.45):
    # One deep inspiration followed by a slower release. Coordinates for each
    # lung are mirrored about the trachea. Patient's left has a cardiac notch.
    inhale = ease((t - start) / 1.85) - 0.89 * ease((t - 3.28) / 2.65)
    c.translate(350, 0)
    c.scale(0.926 + 0.074 * inhale, 1)
    for side in (-1, 1):
        c.save()
        c.scale(side, 1)
        c.translate(0, 259)
        c.scale(1, 0.87 + 0.13 * inhale)
        c.translate(0, -259)
        rim = [
            (47, 306),
            (48, 183, 95, 112, 151, 135),
            (245, 172, 308, 361, 319, 547),
            (324, 642, 306, 680, 249, 656),
            (164, 619, 74, 635, 46, 563),
        ]
        rim += (
            [(27, 520, 116, 511, 78, 438), (45, 388, 48, 364, 47, 306)]
            if side == 1
            else [(27, 513, 44, 380, 47, 306)]
        )
        path(c, rim, "ac174b", INK, 14)
        path(c, rim, None, "ff8e9c", 4)
        path(
            c,
            [
                (59, 296),
                (66, 120, 157, 82, 229, 245),
                (285, 364, 321, 570, 277, 607),
                (224, 645, 131, 574, 112, 530),
                (83, 470),
                (96, 437),
                (66, 379),
            ],
            RED,
        )
        path(
            c,
            [
                (140, 152),
                (202, 187, 250, 299, 267, 411),
                (217, 307),
                (94, 252),
                (101, 174),
            ],
            "ff7b71",
        )
        path(
            c,
            [
                (102, 166),
                (127, 127, 172, 171, 196, 221),
                (160, 188),
                (122, 181),
                (89, 212),
            ],
            "ffb8a7",
        )
        path(c, [(268, 373), (304, 481), (309, 567), (296, 600), (294, 519)], "ff99a6")
        # Oblique fissure and additional horizontal fissure on the right.
        path(
            c,
            [(304, 408), (248, 478, 220, 533, 93, 595), (202, 523), (266, 444)],
            "b9234e",
        )
        if side == -1:
            path(c, [(303, 403), (211, 432), (133, 418), (215, 417)], "b9234e")
        # Tapering bronchial tree, with small subsegmental branches.
        for branch, size in [
            ([(108, 348), (147, 345, 196, 456, 210, 518)], 23),
            ([(136, 377), (154, 310), (148, 233)], 17),
            ([(171, 420), (215, 408), (244, 366)], 14),
            ([(177, 438), (147, 473), (139, 527)], 14),
            ([(196, 476), (245, 498), (265, 548)], 12),
            ([(152, 307), (187, 284), (189, 261)], 10),
            ([(147, 276), (117, 250)], 8),
            ([(211, 407), (201, 365)], 8),
            ([(205, 506), (193, 559)], 8),
            ([(245, 498), (267, 475)], 7),
            ([(145, 475), (120, 466)], 7),
            ([(217, 406), (254, 419)], 6),
        ]:
            path(c, branch, edge="8f234b", width=size + 7)
            path(c, branch, edge="ffcbcf", width=size)
            path(c, branch, edge=WHITE, width=size * 0.45)
        c.restore()
    # Cartilage and separate airway lumen.
    left = [(0, 245), (-17, 289, -76, 310, -127, 363)]
    right = [(0, 245), (16, 294, 69, 313, 127, 363)]
    trunk = [(0, 65), (0, 255)]
    for color, size in [(INK, 66), ("1886c5", 52), (CYAN, 40)]:
        for p in (trunk, left, right):
            path(c, p, edge=color, width=size + (12 if p is trunk else 0))
    for y in range(77, 249, 27):
        path(c, [(-27, y), (-16, y + 6, 16, y + 6, 27, y)], edge="1368a5", width=8)
        path(
            c,
            [(-26, y - 5), (-12, y + 1, 12, y + 1, 25, y - 5)],
            edge="b9faff",
            width=5,
        )
    for p in (trunk, left, right):
        path(c, p, edge="08568e", width=32)
    # Air traces follow the bifurcation, then reverse on expiration.
    for side in (-1, 1):
        for j in range(5):
            p = ((j + 0.5) * 0.2 + inhale * 1.32) % 1
            a = min(1, p * 12, (1 - p) * 10)

            def airway(u):
                u = max(0, min(1, u))
                bend = max(0, (u - 0.52) / 0.48)
                return side * (6 + 115 * bend**1.4), 55 + 304 * u - 9 * bend

            path(
                c,
                [airway(p + (0.095 if t > 3.25 else -0.095)), airway(p)],
                edge=MINT,
                width=5,
                opacity=0.68 * a,
            )
            oval(c, *airway(p), 5, 5, WHITE, alpha=a)
    for j in range(3):
        phase = (j * 0.33 + inhale * 1.7) % 1
        y = 24 + 64 * phase
        direction = 1 if t < 3.25 else -1
        path(
            c,
            [(-15, y), (0, y + direction * 8), (15, y)],
            edge=WHITE,
            width=6,
            opacity=min(1, phase * 8, (1 - phase) * 8) * (0.45 + 0.55 * inhale),
        )


def corpuscle(c, x, y, size, angle, tilt):
    # Biconcave disc. The depression is darkened but never punched through.
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(size, size)
    oval(c, 4, 13, 98, 96 * tilt + 5, "850e3d", "31092a", 8)
    c.scale(1, tilt)
    oval(c, 0, 0, 99, 98, "ca123c", "ff8891", 4)
    oval(c, -4, -7, 93, 89, RED)
    path(
        c,
        [
            (-92, -21),
            (-77, -90, 12, -123, 78, -50),
            (33, -53),
            (2, -44),
            (-41, -24),
            (-83, 22),
        ],
        "ff776d",
    )
    oval(c, -1, 2, 56, 47, "ff8591")
    oval(c, -3, -4, 55, 45, "d41d43")
    path(
        c,
        [(-53, 6), (-49, -42, 26, -65, 50, -11), (7, -25, -26, -13, -53, 6)],
        "aa0e38",
    )
    path(c, [(-27, 21), (0, 25), (50, 3), (30, 30), (0, 36)], "f42d52")
    path(
        c, [(-77, -41), (-57, -78, -20, -89, 14, -83), (-12, -72), (-48, -62)], "ffb6aa"
    )
    oval(c, -44, -69, 11, 6, WHITE)
    path(c, [(38, 81), (71, 58), (86, 25)], edge="ff92ab", width=5)
    c.restore()


def blood(c, t, highlight=False):
    c.translate(350, 350)
    c.scale(0.94, 0.94)
    c.rotate(-0.48 + 0.024 * sin(t * 1.35))
    # An open section through a curved vessel. Animated plasma and cells
    # disappear under the wall before they wrap back to the inlet.
    outline = [
        (-273, -175),
        (-114, -140, 94, -184, 219, -212),
        (284, -226, 289, -33, 271, 109),
        (265, 157, 258, 166, 225, 173),
        (38, 219, -130, 226, -278, 206),
        (-320, 195, -321, -152, -273, -175),
    ]
    path(c, outline, "ae1d51", INK, 17)
    path(c, outline, None, "ff6470", 6)
    oval(c, 231, -20, 51, 193, "7e1641", "f23857", 8)
    opening = [
        (-263, -146),
        (-112, -106, 95, -151, 222, -182),
        (177, -121, 189, 93, 222, 140),
        (47, 174, -123, 196, -270, 165),
        (-300, 133, -302, -108, -263, -146),
    ]
    path(c, opening, "540d36", "ff8686", 9)
    c.save()
    c.move_to(*opening[0])
    for point in opening[1:]:
        c.curve_to(*point)
    c.clip()
    path(c, [(-298, -95), (-50, -58), (229, -141), (238, 97), (-294, 124)], "81143a")
    flow = t * 63 + 19 * ease((t - 0.8) / 0.38) + 11 * ease((t - 3.8) / 0.41)
    for j in range(30):
        x = ((j * 171 + flow * 1.65) % 710) - 372
        y = (j * 129) % 316 - 140 - x * 0.09
        path(c, [(x - 36, y + 5), (x, y)], edge="ff6889", width=3 + j % 3, opacity=0.4)
    for j in range(8):
        x = (((j // 2) * 230 + (j % 2) * 120 + flow * 0.97) % 920) - 471
        y = (-66 if j % 2 else 114) - 0.11 * x + 11 * sin(t + j)
        corpuscle(
            c,
            x,
            y,
            0.52 + 0.1 * cos(j),
            0.6 * sin(j + t),
            0.44 + 0.2 * cos(j * 0.9 + t),
        )
    for j in range(4):
        x = ((j * 276 + flow + 211) % 1104) - 536
        y = 22 - 0.11 * x + 15 * sin(t * 1.6 + j)
        if highlight and j == 0 and t >= 3.8:
            oval(c, x, y, 102, 91, None, "FFC700", 5, ease((t - 3.8) / 0.2))
        corpuscle(
            c, x, y, 1.13, 0.39 * sin(j + t * 1.2), 0.63 + 0.16 * cos(j + t * 1.56)
        )
    c.restore()
    # Near-facing vessel rim and the thin endothelial lining.
    oval(c, -270, 15, 65, 193, "ce1b4b", INK, 9)
    oval(c, -270, 15, 50, 174, "f45068", "ff9e9a", 6)
    oval(c, -270, 15, 36, 154, "5c133b", "9c1040", 8)
    oval(c, -278, -3, 22, 125, "330b2b")
    path(c, [(-225, 185), (-87, 210, 68, 187, 198, 162)], edge="ff7185", width=8)
    path(c, [(-222, -150), (-105, -134, 71, -161, 186, -189)], edge="ffad9d", width=7)


def atom(c, x, y, radius, is_oxygen=False):
    c.save()
    c.translate(x, y)
    c.scale(radius / 60, radius / 60)
    shade, body, lit = (
        ("af1344", RED, "ff8981") if is_oxygen else ("438be5", "a1e7ff", WHITE)
    )
    oval(c, 0, 0, 60, 60, shade, INK, 7)
    oval(c, -6, -8, 52, 49, body)
    oval(c, -16, -19, 36, 28, lit)
    oval(c, -25, -27, 12, 9, WHITE)
    path(
        c,
        [(11, 51), (38, 44), (48, 25)],
        edge="ff9b9d" if is_oxygen else WHITE,
        width=4,
    )
    c.restore()


def water(c, t, start=0.49, emphasis=False):
    oval(c, 242, 614, 186, 38, INK, alpha=0.6)
    bowl = [
        (56, 129),
        (87, 590),
        (90, 650, 389, 650, 392, 590),
        (430, 129),
        (383, 203, 115, 203, 56, 129),
    ]
    path(c, bowl, "164784", INK, 16, 0.8)
    path(c, bowl, None, "a6f6ff", 8)
    oval(c, 243, 130, 187, 53, "164784", "a6f6ff", 9, 0.92)
    oval(c, 243, 127, 169, 39, "082f60", CYAN, 4)
    # Water surface oscillates around a constant fill level.
    crest = 251 + 4 * sin(3 * t)
    path(
        c,
        [
            (80, crest),
            (108, 567),
            (124, 617, 353, 617, 372, 567),
            (401, crest),
            (323, 283),
            (178, 281),
        ],
        "007cd9",
    )
    path(c, [(80, crest), (127, 559), (201, 590), (319, 284)], CYAN, opacity=0.66)
    path(c, [(374, crest), (195, 594), (313, 582), (366, 561), (397, crest)], "0054c3")
    path(
        c,
        [(108, 567), (164, 613), (324, 610), (372, 567), (327, 588), (175, 584)],
        "35e8ff",
    )
    oval(c, 240, crest, 160, 38, "06bfdf", "6cf9ff", 6)
    path(
        c,
        [
            (89, crest),
            (132, crest - 21, 184, crest - 25, 227, crest - 22),
            (300, crest - 7),
            (360, crest - 12),
            (394, crest - 1),
            (323, crest + 20),
            (176, crest + 10),
        ],
        "47f4eb",
    )
    for j in range(12):
        amount = (j * 0.279 + t * (0.18 + 0.025 * (j % 3))) % 1
        x = 141 + (j * 157) % 196 + 5 * sin(t * 2 + j)
        y = 571 - amount * 268
        r = 4 + (j % 4) * 2
        oval(
            c, x, y, r, r, "048fd6", "a1ffff", 2, min(1, amount * 10, (1 - amount) * 8)
        )
    path(c, [(72, 165), (115, 182), (141, 564), (107, 541)], WHITE, opacity=0.43)
    path(c, [(137, 185), (152, 187), (169, 402)], WHITE, opacity=0.95)
    path(c, [(397, 180), (414, 158), (380, 551), (358, 571)], WHITE, opacity=0.62)
    path(c, [(121, 605), (238, 623), (334, 611), (229, 629)], WHITE)
    path(c, [(100, 103), (146, 82, 223, 79, 286, 85)], edge=WHITE, width=9)
    path(c, [(77, 148), (113, 174, 175, 180, 203, 181)], edge=WHITE, width=7)
    # Magnified molecule. Two equal O–H distances and 104.5° H–O–H.
    show = ease((t - start) / 0.53)
    if show == 0:
        return
    x = 300 + 213 * show
    y = 397 - 38 * show + 9 * sin(t * 2.3)
    r = 24 + 139 * show
    for sign in (-1, 1):
        path(
            c,
            [(266, 411 + sign * 31), (x - 65 * show, y + sign * r * 0.9)],
            edge="acffff",
            width=3,
            opacity=show,
        )
    oval(c, 266, 411, 31, 31, None, WHITE, 4, show)
    c.save()
    c.translate(x, y)
    c.scale(r / 163, r / 163)
    oval(c, 0, 0, 164, 164, "092c54", INK, 12)
    oval(c, 0, 0, 160, 160, "0f4b78", MINT, 7)
    oval(c, 0, 0, 141, 141, "0b305e", "1467a9", 4)
    c.rotate(0.14 * sin(t * 2.15) - 0.1)
    c.translate(0, -34)
    dx, dy = 119 * sin(radians(52.25)), 119 * cos(radians(52.25))
    for sign in (-1, 1):
        for color, width in [(INK, 36), ("91e5ff", 26), (WHITE, 9)]:
            path(c, [(0, 0), (dx * sign, dy)], edge=color, width=width)
    if emphasis and t >= 3.3:
        for sign in (-1, 1):
            path(
                c,
                [(0, 0), (dx * sign, dy)],
                edge="FFC700",
                width=13,
                opacity=ease((t - 3.3) / 0.21),
            )
    atom(c, 0, 0, 54, True)
    for sign in (-1, 1):
        atom(c, dx * sign, dy, 34)
    c.restore()


def draw(c, i, t):
    c.save()
    try:
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        {4: lungs, 5: blood, 7: water}[i](c, t)
    finally:
        c.restore()
