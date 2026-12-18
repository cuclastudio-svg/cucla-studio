"""Atlantic view, hand-drawn longitude/latitude coastlines for the oxygen beat."""

import math
from functools import lru_cache
import cairocffi as cairo

R = 263
TAU = math.tau
LAND = [
    # North America, Antilles and Greenland
    [
        -157,
        70,
        -129,
        72,
        -119,
        68,
        -103,
        72,
        -89,
        70,
        -84,
        64,
        -94,
        61,
        -94,
        56,
        -82,
        51,
        -78,
        58,
        -78,
        63,
        -70,
        60,
        -65,
        58,
        -61,
        52,
        -56,
        51,
        -61,
        48,
        -68,
        48,
        -63,
        45,
        -65,
        44,
        -70,
        44,
        -71,
        41,
        -74,
        40,
        -76,
        36,
        -79,
        34,
        -81,
        31,
        -80,
        26,
        -81,
        25,
        -84,
        29,
        -89,
        30,
        -91,
        29,
        -94,
        30,
        -97,
        26,
        -96,
        20,
        -91,
        18,
        -90,
        21,
        -87,
        21,
        -88,
        16,
        -84,
        15,
        -83,
        10,
        -79,
        9,
        -77,
        7,
        -80,
        7,
        -85,
        10,
        -90,
        13,
        -93,
        16,
        -100,
        17,
        -105,
        20,
        -109,
        25,
        -115,
        30,
        -120,
        35,
        -127,
        50,
        -136,
        55,
        -153,
        60,
    ],
    [-83, 22, -80, 23, -76, 21, -74, 20, -77, 20, -81, 22],
    [-74, 19, -72, 20, -68, 18, -72, 18],
    [-66, 66, -55, 69, -53, 74, -62, 77, -70, 76, -77, 72, -79, 68, -73, 69],
    [
        -50,
        60,
        -54,
        67,
        -52,
        72,
        -60,
        76,
        -71,
        78,
        -67,
        81,
        -46,
        83,
        -19,
        82,
        -12,
        77,
        -20,
        74,
        -22,
        70,
        -29,
        68,
        -36,
        65,
        -43,
        60,
    ],
    [-25, 65, -22, 67, -15, 66, -13, 64, -20, 63],
    # South America
    [
        -77,
        8,
        -73,
        11,
        -71,
        12,
        -67,
        10,
        -62,
        11,
        -60,
        8,
        -58,
        7,
        -54,
        6,
        -51,
        4,
        -50,
        1,
        -47,
        -1,
        -43,
        -2,
        -40,
        -3,
        -35,
        -5,
        -35,
        -9,
        -38,
        -13,
        -39,
        -18,
        -41,
        -22,
        -46,
        -24,
        -49,
        -26,
        -50,
        -30,
        -54,
        -34,
        -58,
        -35,
        -57,
        -38,
        -62,
        -41,
        -65,
        -41,
        -64,
        -44,
        -66,
        -46,
        -66,
        -50,
        -68,
        -53,
        -65,
        -55,
        -71,
        -55,
        -75,
        -51,
        -73,
        -45,
        -74,
        -42,
        -72,
        -38,
        -71,
        -31,
        -70,
        -24,
        -71,
        -18,
        -76,
        -14,
        -81,
        -6,
        -80,
        -3,
        -81,
        0,
        -78,
        2,
    ],
    # Africa
    [
        -17,
        15,
        -16,
        20,
        -12,
        25,
        -9,
        27,
        -10,
        30,
        -6,
        35,
        -4,
        36,
        0,
        35,
        5,
        37,
        11,
        37,
        10,
        34,
        13,
        33,
        18,
        31,
        22,
        33,
        25,
        31,
        31,
        31,
        33,
        30,
        36,
        23,
        40,
        16,
        43,
        12,
        51,
        12,
        49,
        7,
        43,
        0,
        40,
        -5,
        40,
        -11,
        41,
        -15,
        35,
        -19,
        35,
        -23,
        32,
        -26,
        31,
        -30,
        26,
        -34,
        19,
        -35,
        16,
        -30,
        14,
        -23,
        12,
        -17,
        13,
        -12,
        12,
        -6,
        9,
        -2,
        10,
        4,
        7,
        5,
        5,
        4,
        2,
        6,
        -5,
        5,
        -9,
        4,
        -13,
        8,
        -16,
        12,
    ],
    [49, -12, 50, -16, 47, -25, 44, -25, 43, -20, 45, -16],
    # Europe, western Asia and Arabian peninsula
    [
        -9,
        36,
        -9,
        43,
        -3,
        43,
        -1,
        46,
        -5,
        49,
        0,
        49,
        4,
        51,
        9,
        54,
        10,
        57,
        13,
        54,
        20,
        55,
        24,
        58,
        28,
        60,
        23,
        60,
        24,
        65,
        18,
        63,
        18,
        59,
        14,
        56,
        12,
        60,
        7,
        58,
        5,
        62,
        11,
        65,
        15,
        69,
        25,
        71,
        32,
        70,
        33,
        67,
        41,
        66,
        42,
        68,
        65,
        69,
        85,
        72,
        88,
        30,
        71,
        24,
        68,
        24,
        58,
        26,
        56,
        27,
        57,
        23,
        54,
        24,
        50,
        27,
        48,
        30,
        47,
        29,
        51,
        25,
        56,
        24,
        58,
        20,
        52,
        16,
        47,
        15,
        44,
        12,
        40,
        15,
        35,
        28,
        36,
        34,
        31,
        36,
        27,
        36,
        27,
        40,
        33,
        42,
        40,
        41,
        41,
        44,
        36,
        45,
        30,
        46,
        28,
        43,
        28,
        41,
        23,
        40,
        24,
        36,
        21,
        37,
        18,
        42,
        14,
        45,
        12,
        45,
        15,
        42,
        18,
        40,
        16,
        40,
        16,
        38,
        13,
        41,
        9,
        44,
        4,
        43,
        1,
        41,
        -1,
        38,
    ],
    [-6, 50, -4, 53, -6, 57, -5, 59, -2, 58, -3, 56, 0, 53, 2, 52, 0, 51],
    [-11, 52, -10, 54, -7, 55, -6, 52],
    [8, 42, 10, 42, 9, 39, 8, 39],
    [13, 38, 15, 38, 15, 36],
    [
        -121,
        -75,
        -94,
        -72,
        -71,
        -69,
        -64,
        -64,
        -61,
        -69,
        -51,
        -76,
        -24,
        -74,
        -14,
        -71,
        12,
        -70,
        55,
        -67,
        90,
        -70,
        90,
        -90,
        -121,
        -90,
    ],
]
RELIEF = [
    [
        -8,
        31,
        2,
        33,
        13,
        31,
        20,
        29,
        25,
        30,
        32,
        28,
        36,
        19,
        26,
        16,
        15,
        17,
        8,
        14,
        -3,
        16,
        -14,
        20,
        -11,
        24,
        -8,
        27,
    ],
    [12, -12, 19, -16, 28, -18, 31, -24, 25, -31, 19, -30, 16, -22],
    [34, 30, 41, 22, 49, 24, 52, 18, 44, 14, 40, 17],
]
RIDGES = [
    [
        -77,
        6,
        -75,
        -4,
        -69,
        -14,
        -66,
        -21,
        -68,
        -33,
        -70,
        -42,
        -71,
        -52,
        -73,
        -45,
        -70,
        -29,
        -70,
        -18,
        -79,
        -6,
    ],
    [-62, 2, -55, 2, -51, -2, -43, -5, -46, -13, -57, -15, -65, -11, -72, -6],
    [11, 3, 24, 5, 30, 0, 24, -7, 17, -6],
    [30, 8, 38, 14, 40, 10, 36, 2, 37, -8, 34, -13],
    [-106, 56, -99, 48, -93, 41, -86, 39, -92, 34, -99, 35],
]


@lru_cache(None)
def _rgb(h):
    return tuple(int(h[j : j + 2], 16) / 255 for j in (0, 2, 4))


def _paint(c, h, a=1):
    c.set_source_rgba(*_rgb(h), a)


def _disc(c, x, y, r, h, a=1):
    c.arc(x, y, r, 0, TAU)
    _paint(c, h, a)
    c.fill()


def _rim(c, r, h, w, a):
    c.arc(0, 0, r, 0, TAU)
    _paint(c, h, a)
    c.set_line_width(w)
    c.stroke()


def _globe(c, t):
    mid = -33 + 2.9 * t

    def xy(lon, lat):
        lat = math.radians(lat)
        lon = math.radians(max(-90, min(90, lon - mid)))
        return R * math.cos(lat) * math.sin(lon), -R * math.sin(lat)

    def shape(points):
        for j in range(0, len(points), 2):
            x, y = xy(points[j], points[j + 1])
            if j:
                c.line_to(x, y)
            else:
                c.move_to(x, y)
        c.close_path()

    c.save()
    c.arc(0, 0, R, 0, TAU)
    c.clip()
    ocean = cairo.RadialGradient(-115, -111, 4, 0, 0, R)
    for pos, h in [(0, "1B99DE"), (0.53, "1165B9"), (0.94, "123D92"), (1, "107FC0")]:
        ocean.add_color_stop_rgb(pos, *_rgb(h))
    c.set_source(ocean)
    c.paint()
    c.save()
    c.rotate(0.19)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for j, p in enumerate(LAND):
        shape(p)
        _paint(c, "47DCD9", 0.7)
        c.set_line_width(7)
        c.stroke_preserve()
        _paint(c, "91E0BA" if j in (3, 4, 5, len(LAND) - 1) else "55C795")
        c.fill()
    for parts, h in ((RIDGES, "2EA885"), (RELIEF, "DCCE82")):
        for p in parts:
            shape(p)
            _paint(c, h, 0.92)
            c.fill()
    # Broad jet streams and thin broken cirrus follow the planet.
    for j, (lon, lat, length, tilt, width) in enumerate(
        [
            (-81, 49, 72, 10, 3),
            (-57, 44, 43, 8, 1),
            (-13, 55, 60, 3, 2),
            (-35, 28, 28, -8, 2),
            (-102, 9, 32, -2, 2),
            (-49, -6, 65, -2, 2.2),
            (22, -2, 40, 6, 1.6),
            (-26, 9, 26, 5, 1),
            (-72, -28, 47, -15, 2),
            (-27, -45, 75, 9, 3),
            (-5, -54, 78, 5, 1.6),
            (40, -26, 38, -4, 3),
            (-101, -53, 47, 10, 3),
            (-20, 72, 82, -4, 1.8),
            (-80, 37, 20, 4, 1),
            (-8, -20, 34, 11, 1.5),
        ]
    ):
        for band in (0, 1):
            pts = []
            for n in range(19):
                u = n / 18
                x = lon + (u - 0.5) * length - t * 1.65 + band * 6
                y = lat + tilt * (u - 0.5) + 2.8 * math.sin(u * 5 + j) + band * 3.5
                w = (
                    width
                    * math.sin(math.pi * u)
                    * (0.8 + 0.22 * math.sin(17 * u + j))
                    * (1 - 0.65 * band)
                )
                pts.append(xy(x, y + w))
                pts.insert(0, xy(x, y - w))
            c.move_to(*pts[0])
            for q in pts[1:]:
                c.line_to(*q)
            c.close_path()
            _paint(c, "F2FCFF", 0.86 if not band else 0.63)
            c.fill()
    c.translate(*xy(-47 - t * 0.64, 20))
    c.scale(1, 0.72)
    c.rotate(-t * 0.62)
    for j in range(3):
        for k in range(34):
            a = k * 0.125 + j * TAU / 3
            r = 4 + 0.92 * k
            c.line_to(r * math.cos(a), r * math.sin(a))
        for k in range(33, -1, -1):
            a = k * 0.125 + j * TAU / 3
            r = 4 + 0.92 * k + 6 * math.sin(k * math.pi / 33)
            c.line_to(r * math.cos(a), r * math.sin(a))
        _paint(c, "FFFFFF", 0.91)
        c.fill()
    c.restore()
    # Two hard terminator bands, an atmospheric arc and a narrow solar edge.
    c.rotate(0.58)
    for x, a in ((158, 0.22), (198, 0.53)):
        c.move_to(0, -R)
        c.curve_to(x, -R * 0.77, x, R * 0.77, 0, R)
        c.arc_negative(0, 0, R + 1, math.pi / 2, -math.pi / 2)
        _paint(c, "030D37", a)
        c.fill()
    c.arc(0, 0, R - 3, 2.45, 4.02)
    _paint(c, "CAFAFF", 0.9)
    c.set_line_width(5)
    c.stroke()
    c.restore()


def draw(c, i, t, staged=False):
    """700-square, transparent outside the atmospheric halo and O₂ orbit."""
    c.save()
    c.new_path()
    c.translate(350, 350)
    v = min(1, max(0, (t - 1.10) / 0.52))
    v = v * v * (3 - 2 * v)
    halo = cairo.RadialGradient(0, 0, R - 2, 0, 0, R + 45)
    for pos, a in ((0, 0.8), (0.22, 0.32), (0.64, 0.08), (1, 0)):
        halo.add_color_stop_rgba(pos, 0.05, 0.78, 1, a * (0.55 + 0.45 * v))
    c.set_source(halo)
    c.arc(0, 0, R + 45, 0, TAU)
    c.fill()
    _globe(c, t)
    _rim(c, R, "59E6FF", 3, 0.78)
    _rim(c, R + 9 + 6 * v, "56E1FF", 2, 0.18 + v * 0.38)
    _rim(c, 304, "50CFFF", 1.5, 0.15 + v * 0.3)
    if staged:
        c.push_group()
    for n in range(9):
        a = TAU * n / 9 + t * 0.2
        c.save()
        r = 304 + 5 * math.sin(2 * t + n)
        c.translate(r * math.cos(a), r * math.sin(a))
        c.rotate(a + 0.8 + t * 0.67)
        if v:
            _disc(c, 0, 0, 29, "14CDFE", 0.12 * v)
        for side in (-1, 1):
            x = side * 8
            _disc(c, x, 0, 11, "042747")
            _disc(c, x, 0, 9, "446A8E")
            _disc(c, x, 0, 9, "16C8FF", v)
            _disc(c, x - 1, -2, 6, "63ECFF", v)
            _disc(c, x - 3, -4, 2.6, "FFFFFF", 0.36 + 0.64 * v)
        c.restore()
    if staged:
        c.pop_group_to_source()
        c.paint_with_alpha(v)
    c.restore()
