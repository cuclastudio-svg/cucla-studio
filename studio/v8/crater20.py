"""Basalt ridge and active vent for the V20 portrait and landscape stage."""

from math import sin, cos, pi, tau
from random import Random
import cairocffi as ca
from ink import dot, line, poly, glow, src, rgb, smooth
from sets14 import _wash, _pool, _oval


def _distance(c, t, level, far):
    c.save()
    c.translate(*far)
    rng = Random(2018)
    for j in range(220):
        dot(
            c,
            rng.uniform(-1620, 2060),
            rng.uniform(-210, 886),
            rng.uniform(0.6, 2.4),
            "CDDCFF",
            0.28 + 0.14 * sin(1.75 * t + j),
        )
    for j in range(27):
        x = rng.uniform(-2380, 1590) + t * (3.5 + j % 4)
        y = rng.uniform(490, 920)
        w = rng.uniform(148, 730)
        poly(
            c,
            [
                (x, y),
                (x + 0.46 * w, y - 11),
                (x + 0.58 * w, y - 23),
                (x + 0.68 * w, y - 10),
                (x + 0.72 * w, y - 14),
                (x + w, y + 7),
                (x + 0.44 * w, y + 11),
            ],
            "CBA3E4",
            0.11 + 0.02 * (j % 5),
        )
    # Atmospheric layers with alternating, angular planes of fractured rock.
    for j, color in enumerate(("66508A", "3F3971", "292858", "191B3F")):
        points = []
        for x in range(-1900, 1960, 66):
            y = 842 + 94 * j + 59 * cos(0.012 * x + 2 * j) + rng.uniform(-48, 48)
            points.append((x, y))
        poly(c, points + [(1980, 1610), (-1900, 1610)], color)
        for k in range(1, len(points) - 1):
            x, y = points[k]
            if points[k - 1][1] > y < points[k + 1][1]:
                side = 1 if x < 750 else -1
                poly(
                    c,
                    [
                        (x, y),
                        points[k + side],
                        (x + 112 * side, y + 155),
                        (x + 41 * side, y + 67),
                        (x + 58 * side, y + 122),
                    ],
                    "BBA7E7",
                    0.17 - 0.022 * j,
                )
                line(c, [(x, y), points[k + side]], "FFAF95", 3, 0.31 * level)
    c.restore()


def _plume(c, t, level):
    # Thin ascending veils widen into cooler rolling billows as they drift.
    if level <= 0:
        return
    amp = smooth(level / 0.65)
    for j in range(32):
        p = (t * (0.18 + 0.018 * (j % 3)) + j * 0.381966) % 1
        x = 760 + 185 * p * p + (16 + 76 * p) * sin(j * 7.5 + 3.2 * p)
        y = 843 - 555 * p
        r = 23 + 83 * p + 11 * cos(5 * p + j)
        a = amp * (1 - smooth((p - 0.46) / 0.54)) * smooth(p / 0.09)
        _oval(c, x, y, r * 1.36, r, "1F1937", 0.62 * a)
        _oval(c, x - 7, y + 12, 1.06 * r, 0.86 * r, "53415C", 0.44 * a)
        if p < 0.56:
            _oval(
                c, x, y + r * 0.55, r * 0.77, r * 0.28, "FF5626", a * (0.56 - p) * 0.62
            )
    # Spark arcs have separate ballistic paths from the wind-borne ash.
    for j in range(84):
        p = (j * 0.618034 + t * (0.43 + 0.071 * (j % 7))) % 1
        x = 760 + (64 + 20 * (j % 8)) * sin(j * 32) * p + 27 * cos(j)
        y = 847 - (126 + 31 * (j % 7)) * 4 * p * (1 - p) * (0.27 + 0.73 * level)
        alpha = min(1, p * 10, (1 - p) * 6) * level
        size = 1.6 + j % 5
        if j % 3:
            line(
                c,
                [(x - 4 * sin(j * 32), y + 17 * (1 - 2 * p)), (x, y)],
                "FF591F",
                size * 0.78,
                alpha,
            )
            dot(c, x, y, size * 0.62, "FFCB47", alpha)
        else:
            poly(
                c,
                [
                    (x - size, y - 2),
                    (x + 2, y - size),
                    (x + size, y + size),
                    (x - 2, y + size),
                ],
                "151429",
                alpha,
            )


def _vent(c, t, level):
    hot = level * (0.91 + 0.055 * sin(6 * t) + 0.035 * sin(13 * t))
    if level > 0:
        _pool(c, 760, 839, 478, 328, "FD321D", 0.57 * hot)
        _plume(c, t, level)
        _pool(c, 761, 829, 228, 156, "FF8D18", 0.91 * hot)
    outline = [
        (-218, 1328),
        (63, 1180),
        (233, 1121),
        (296, 1073),
        (383, 1042),
        (436, 1005),
        (526, 957),
        (587, 893),
        (622, 869),
        (651, 828),
        (686, 826),
        (723, 808),
        (763, 821),
        (807, 807),
        (839, 825),
        (879, 823),
        (900, 868),
        (945, 899),
        (982, 945),
        (1047, 955),
        (1129, 1019),
        (1216, 1058),
        (1311, 1137),
        (1590, 1235),
        (1950, 1361),
    ]
    c.save()
    poly(c, outline, "11132D")
    line(c, outline, "716394", 4, 0.86)
    for x, y, X, Y, a in [
        (651, 828, 49, 1222, 86),
        (680, 847, 256, 1240, 61),
        (728, 854, 448, 1240, 90),
        (789, 858, 682, 1270, 85),
        (809, 845, 970, 1266, 51),
        (870, 838, 1281, 1177, 72),
    ]:
        dx = X - x
        poly(
            c,
            [
                (x, y),
                (x + dx * 0.22 + a * 0.25, y + 79),
                (X + a, Y),
                (X - a, Y),
                (x + dx * 0.52 - a * 0.2, y + 192),
            ],
            "303260",
        )
        poly(
            c,
            [
                (x, y),
                (x + dx * 0.5, y + 136),
                (X, Y),
                (X - a, Y),
                (x + dx * 0.62 - 16, y + 209),
            ],
            "1E2249",
        )
        poly(
            c,
            [(x, y), (x + dx * 0.32, y + 96), (x + dx * 0.18 - 7, y + 74)],
            "AA8FC5",
            0.44,
        )
    # Stepped caldera rim and molten pool, fully cold at level zero.
    poly(c, outline[9:16] + [(850, 859), (808, 868), (710, 861), (668, 853)], "080B23")
    pool = [
        (661, 837),
        (696, 827),
        (739, 835),
        (803, 825),
        (876, 836),
        (825, 859),
        (772, 855),
        (715, 861),
    ]
    poly(c, pool, "332846")
    if level:
        poly(c, pool, "FF411E", level)
        _oval(c, 769, 841, 90, 11, "FFAF15", level)
        _oval(c, 771 + 7 * sin(t * 5), 840, 64, 6, "FFF6A7", hot)
    near = [
        (638, 848),
        (682, 842),
        (711, 853),
        (739, 858),
        (778, 852),
        (808, 866),
        (841, 845),
        (886, 841),
        (864, 873),
        (815, 886),
        (762, 880),
        (716, 877),
        (668, 865),
    ]
    poly(c, near, "161831")
    line(c, near[:8], "9281B7", 4, 0.71)
    line(c, near[:8], "FF8623", 6, hot)
    flow = [
        [
            (711, 853),
            (705, 878),
            (667, 914),
            (662, 946),
            (598, 975),
            (574, 1018),
            (522, 1040),
            (503, 1089),
            (380, 1147),
            (315, 1195),
        ],
        [
            (808, 864),
            (800, 904),
            (826, 936),
            (822, 988),
            (863, 1030),
            (864, 1061),
            (926, 1103),
            (943, 1148),
            (1030, 1198),
        ],
        [(841, 847), (870, 892), (908, 911), (950, 973), (1001, 994), (1044, 1036)],
        [(662, 946), (626, 992), (620, 1031), (592, 1061)],
        [(822, 988), (786, 1028), (790, 1062), (764, 1090)],
        [(682, 844), (639, 867), (595, 928), (527, 974), (451, 1001)],
    ]
    for j, pts in enumerate(flow):
        width = (19, 21, 10, 8, 6, 7)[j]
        line(c, pts, "0A0C20", width + 8)
        if level > 0:
            line(c, pts, "FF3319", width + 14, 0.22 * hot)
            line(c, pts, "FE3914", width, level)
            line(c, pts, "FF9D16", width * 0.56, hot)
            for n in range(4):
                q = (t * 0.17 + j * 0.23 + n * 0.25) % 1
                idx = q * (len(pts) - 1)
                a = int(idx)
                f = idx - a
                x, y = (v + (w - v) * f for v, w in zip(pts[a], pts[a + 1]))
                dot(c, x, y, width * 0.25, "FFF39C", hot * sin(pi * q))
    if level:
        _pool(c, 766, 850, 219, 80, "FF4617", 0.78 * hot)
        _pool(c, 776, 837, 141, 34, "FFC536", 0.84 * hot)
    c.restore()


def _ledge(c, level):
    rng = Random(641)
    # Foreground lip is stationary, including the contact plane at y=1250.
    rim = [(x, rng.uniform(1172, 1213)) for x in range(-1900, 1950, 85)]
    _wash(c, -1910, 1217, 3910, 1234, "25254A", "0A1028", "060B21")
    poly(c, rim + [(1990, 1255), (-1910, 1255)], "25254A")
    line(c, rim, "928BB9", 4, 0.63)
    line(c, rim, "FF6E30", 5, 0.97 * level)
    if level:
        _pool(c, 743, 1238, 496, 63, "F35823", 0.3 * level)
    for j in range(100):
        x = rng.uniform(-1570, 1660)
        y = rng.uniform(1209, 1680)
        w = rng.uniform(14, 105)
        poly(
            c,
            [(x, y), (x - w, y + 10), (x - w * 0.43, y + 13), (x + w * 0.85, y + 6)],
            "585985",
            0.41,
        )
    for j in range(-8, 10):
        x = j * 178
        y = 1323 + rng.uniform(-22, 54)
        pts = [
            (x, y),
            (x + 92, y - 28),
            (x + 150, y - 17),
            (x + 227, y + 57),
            (x + 193, 1774),
            (x + 60, 1850),
            (x - 48, y + 95),
        ]
        poly(c, pts, "0B1026")
        poly(c, [pts[0], pts[1], pts[2], (x + 84, y + 23)], "34365D")
        poly(c, [(x + 84, y + 23), pts[2], pts[3], pts[4]], "171D3D")
        line(c, pts[:3], "ff914d", 4, 0.56 * level)


def back(c, t, level, far):
    """Draw behind the cast. Only distant layers take the parallax offset."""
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    level = max(0, min(1, level))
    _wash(c, -2400, -1200, 5000, 4100, "040A23", "0C1337", "432F67", "121738", "070C1E")
    _distance(c, t, level, far)
    _vent(c, t, level)
    _ledge(c, level)
    c.restore()
