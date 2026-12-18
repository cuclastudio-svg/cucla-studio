"""An underground lake, folded basalt and a luminous cluster of quartz."""

from math import sin, cos, pi
from random import Random
import cairocffi as ca
from ink import dot, line, poly, glow, src
from sets14 import _wash, _pool


def _cavern(c, t, v, far):
    rng = Random(371)
    c.save()
    c.translate(*far)
    _pool(c, 593, 861, 1012, 789, "3F62D5", 0.74)
    _pool(c, 700, 850, 576, 508, "0DD5D9", 0.42 + 0.26 * v)
    # Narrow gaps in the rock frame the lake. Opposing facets catch the light.
    for j, col in enumerate(("374993", "233470", "17245A", "0B1237")):
        r = 175 + j * 141
        for side in (-1, 1):
            c.save()
            c.translate(577, 845)
            c.scale(side, 1)
            pts = [
                (r - 134, -1360),
                (r - 58, -696),
                (r - 83, -506),
                (r + 95, -351),
                (r + 117, -167),
                (r, -62),
                (r - 145, 176),
                (1737, 298),
                (1828, -1450),
            ]
            poly(c, pts, col)
            for k in range(1, 6):
                x, y = pts[k]
                p = pts[k + 1]
                poly(
                    c,
                    [
                        (x, y),
                        p,
                        (p[0] + rng.uniform(13, 110), p[1] + 71),
                        (x + rng.uniform(54, 121), y + 17),
                    ],
                    "6DA6E2",
                    0.10,
                )
                line(c, [(x, y), p], "6FB3F9", 3, 0.33)
            c.restore()
        for n in range(12):
            x = 577 + (n - 5.5) * 130 + 25 * sin(j + n)
            y = 390 - 98 * j + abs(x - 577) * 0.27 + rng.uniform(-70, 30)
            w = rng.uniform(53, 103)
            poly(
                c,
                [
                    (x - w, -1140),
                    (x + w, -1140),
                    (x + w, y - 146),
                    (x + w * 0.33, y - 103),
                    (x + 8, y),
                    (x - 17, y - 73),
                    (x - w, y - 105),
                ],
                col,
            )
            poly(
                c,
                [(x + 8, y), (x - 17, y - 73), (x - 28, y - 162), (x + 7, y - 119)],
                "94CEFF",
                0.10,
            )
    # Cascades in the rear opening. The spray follows the falling water.
    for x, y, w in [(407, 661, 42), (457, 681, 24), (991, 638, 50), (1055, 613, 26)]:
        poly(
            c,
            [(x, y), (x + w, y + 12), (x + w + 22, 1025), (x - 12, 1025)],
            "6798FC",
            0.36,
        )
        for n in range(7):
            yy = y + ((n * 61 + t * (180 + 12 * n)) % (1007 - y))
            xx = x + (0.5 + 0.46 * sin(n * 7)) * w
            line(c, [(xx, yy), (xx - 1, min(1025, yy + 33))], "A7FDFF", 2 + n % 3, 0.6)
        _pool(c, x, 1008, w * 3, 78, "86EAFC", 0.52)
    # Mineral beads hanging on long strands in the near vault.
    for x, y in [
        (14, 690),
        (82, 534),
        (121, 593),
        (235, 404),
        (920, 295),
        (1120, 496),
        (1180, 601),
        (-490, 508),
        (-352, 605),
        (1440, 770),
        (1550, 719),
    ]:
        line(c, [(x - 22, -304), (x + 6, y - 137), (x, y)], "132B4C", 8)
        for k in range(6):
            dx = 11 * (-1) ** k
            yy = y - 38 * k
            poly(
                c,
                [(x, yy - 37), (x + dx * 2, yy - 20), (x + dx, yy + 4), (x, yy - 10)],
                "185978",
            )
            dot(c, x + dx, yy, 4, "38FFF1", 0.4 + 0.34 * sin(t * 1.9 + x + k))
    c.restore()


def _shard(c, x, y, h, angle, v):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(h / 400, h / 400)
    shape = [(-60, 0), (-78, -291), (-12, -400), (66, -311), (57, -11), (21, 9)]
    poly(c, shape, "153674")
    poly(c, shape, "047FC1", 0.65 * v)
    for pts, color, brightness in [
        ([shape[1], shape[2], (-5, -267)], "96FBFF", 0.96),
        ([shape[2], shape[3], (-5, -267)], "28B4EC", 0.95),
        ([shape[0], shape[1], (-5, -267), (14, -36)], "18E6E7", 0.83),
        ([(-5, -267), shape[3], (43, -138), (12, -59)], "1F7FEA", 1),
        ([(31, -289), shape[3], (48, -100)], "74FFFB", 0.68),
        ([shape[1], (-42, -275), (-51, -155)], "DBFFFF", 0.93),
        ([(15, -192), (-47, -92), (-39, -49)], "8AFFF4", 0.55),
        ([(0, -8), (-24, -131), (36, -41), (55, -119), shape[4]], "263490", 0.84),
    ]:
        poly(c, pts, color, brightness * (0.33 + 0.67 * v))
    line(c, shape + shape[:1], "040F36", 8)
    line(c, shape[1:4], "C2FFFF", 5, 0.45 + 0.55 * v)
    line(c, [shape[1], (-5, -267), shape[3]], "C7FFFF", 3, 0.36 + 0.61 * v)
    line(c, [(-5, -267), (8, -55)], "A1FFFA", 4, 0.16 + 0.64 * v)
    c.restore()


def _quartz(c, t, v):
    _wash(c, -2400, 990, 5000, 390, "294E98", "173266", "110D32")
    rng = Random(263)
    _pool(c, 761, 1052, 521, 164, "2FCFEB", 0.66 * v)
    for j in range(130):
        x = rng.uniform(-1370, 1980) + 12 * sin(0.94 * t + j)
        y = rng.uniform(998, 1193)
        line(
            c,
            [(x, y), (x + rng.uniform(24, 120), y)],
            "76F4FF",
            2 + j % 4,
            0.19 + 0.11 * sin(j + 2 * t),
        )
    for k in range(16):
        y = 1059 + k * 8
        x = 766 + 24 * sin(k * 2.78 + t * 2.5)
        line(
            c,
            [(x - 113 + 62 * sin(k), y), (x + 32 + 64 * cos(k * 5), y)],
            "51FFEC",
            4,
            0.6 * v,
        )
    v = v * (0.96 + 0.04 * sin(t * 3.2))
    _pool(c, 765, 782, 498, 464, "00E8F2", 0.81 * v)
    for j in range(13):
        a = (j - 6) * 0.274 + 0.071 * sin(t * 1.32)
        poly(
            c,
            [
                (765, 833),
                (765 + 550 * sin(a), 833 - 550 * cos(a)),
                (765 + 450 * sin(a + 0.10), 833 - 450 * cos(a + 0.10)),
            ],
            "7CFFE7",
            0.08 * v,
        )
    poly(
        c,
        [
            (420, 1042),
            (527, 993),
            (752, 963),
            (940, 987),
            (1116, 1042),
            (1011, 1059),
            (695, 1069),
        ],
        "0A1234",
    )
    for x, y, h, r in [
        (712, 1003, 324, -0.52),
        (786, 1002, 339, 0.63),
        (728, 1029, 286, 0.23),
        (777, 1010, 448, -0.035),
        (661, 1028, 158, -0.77),
        (834, 1036, 202, 0.48),
        (732, 1040, 166, -0.25),
        (882, 1038, 126, 1.09),
    ]:
        _shard(c, x, y, h, r, v)
    _pool(c, 764, 779, 179, 242, "46FFED", 0.47 * v)
    for j in range(30):
        f = (t * 0.28 + j * 0.61803) % 1
        x = 765 + (142 + 96 * f) * sin(j * 16 + f * 0.79)
        y = 988 - f * 490
        s = (4 + j % 6) * sin(f * pi)
        poly(
            c,
            [
                (x - s, y),
                (x - 2, y - 2),
                (x, y - s * 1.6),
                (x + 2, y - 2),
                (x + s, y),
                (x + 2, y + 2),
                (x, y + s * 1.6),
                (x - 2, y + 2),
            ],
            "DEFFFF",
            v * sin(f * pi),
        )


def _ledge(c, t, v):
    rng = Random(452)
    _wash(c, -2420, 1200, 5100, 1410, "1D2861", "080F2F", "03081C")
    edge = [(x, 1178 + rng.random() * 24) for x in range(-2380, 2460, 97)]
    poly(c, edge + [(2500, 1290), (-2400, 1290)], "1D2861")
    line(c, edge, "7779B7", 5)
    line(c, edge, "34FFF5", 4, v * 0.8)
    _pool(c, 745, 1221, 385, 93, "31DDE6", 0.33 * v)
    for j in range(-13, 16):
        x = j * 167
        y = 1338 + rng.uniform(-11, 52)
        left, mid, right = (x - 32, y + 8), (x + 40, y - 34), (x + 166, y + 16)
        poly(c, [left, mid, right, (x + 200, 1800), (x - 28, 1780)], "080C2F")
        poly(c, [left, mid, right, (x + 55, y + 41)], "37468A")
        poly(c, [left, (x + 55, y + 41), (x + 24, y + 185)], "1C2456")
        line(c, [left, mid, right], "68CCFF", 4, 0.2 + 0.55 * v)
    for x, y in [(-250, 1220), (27, 1300), (1100, 1256), (1516, 1324), (1878, 1276)]:
        for h, r in [(154, -0.37), (253, 0.18), (126, 0.52)]:
            _shard(c, x, y, h, r, 0.12 + 0.34 * v)
        _pool(c, x, y - 90, 145, 155, "058CFF", 0.39 * v)


def back(c, t, level, far):
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    v = min(1, max(0, level))
    _wash(c, -2500, -1320, 5200, 4400, "040825", "10133C", "35397C", "0C1946", "050624")
    _cavern(c, t, v, far)
    _quartz(c, t, v)
    _ledge(c, t, v)
    c.restore()
