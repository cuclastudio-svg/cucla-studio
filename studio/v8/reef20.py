"""Underwater set. The distant reef follows the lens, the sand stays planted."""

from math import sin, cos, tau
from random import Random

import cairocffi as ca
from ink import rgb, src, line, dot, poly, glow


def _wash(c, top, bottom, stops):
    g = ca.LinearGradient(0, top, 0, bottom)
    for v, col in stops:
        g.add_color_stop_rgb(v, *rgb(col))
    c.set_source(g)
    c.paint()


def _surface(c, t, flow):
    # Bright slivers of sky seen through the moving ripples.
    glow(c, 407, 319, 610, "85FFF1", 0.72)
    rng = Random(835)
    for j in range(94):
        y = rng.uniform(245, 531)
        x = rng.uniform(-1050, 1380) + 21 * sin(t * 1.2 + j) + 35 * flow
        w = rng.uniform(44, 232) * (1.12 + 0.19 * sin(t * 1.7 + j))
        h = rng.uniform(4, 17)
        poly(
            c,
            [
                (x, y),
                (x + w * 0.36, y - h),
                (x + w, y - 4),
                (x + w * 0.72, y),
                (x + w * 0.19, y + h * 0.28),
            ],
            "D3FFF7",
            0.09 + 0.30 * (0.5 + 0.5 * sin(j + t * 1.4)),
        )
    # Each shaft spreads with depth and fades before reaching the platform.
    for n, (x, w) in enumerate(
        [
            (-170, 180),
            (50, 35),
            (218, 86),
            (329, 28),
            (448, 179),
            (652, 50),
            (802, 24),
            (927, 137),
        ]
    ):
        x += 18 * sin(0.66 * t + n * 4)
        d = (x - 524) * 0.67 - 85 + 31 * sin(0.5 * t + n * 0.84)
        g = ca.LinearGradient(x, 384, x, 1239)
        g.add_color_stop_rgba(0, 0.63, 1, 0.99, 0.24 + 0.07 * sin(t + n))
        g.add_color_stop_rgba(0.60, 0.28, 0.98, 1, 0.085)
        g.add_color_stop_rgba(1, 0.25, 0.9, 1, 0)
        c.new_path()
        c.move_to(x, 373)
        c.line_to(x + w, 363)
        c.line_to(x + w * 1.95 + d, 1253)
        c.line_to(x + d - 0.38 * w, 1253)
        c.close_path()
        c.set_source(g)
        c.fill()


def _fan(c, x, y, size, shade, tip=None):
    # Flattened staghorn branches. Rounded ends contrast with the ledges.
    c.save()
    c.translate(x, y)
    c.scale(size, size)
    branches = (
        (17, [(0, 0), (2, -41), (-9, -71), (-5, -110), (-18, -142)]),
        (11, [(-7, -79), (-42, -99), (-51, -129)]),
        (10, [(-5, -108), (17, -129), (21, -165)]),
        (9, [(20, -146), (36, -154), (42, -174)]),
        (10, [(-42, -100), (-71, -115), (-75, -135)]),
        (13, [(0, -35), (44, -65), (47, -94), (69, -109), (75, -133)]),
        (9, [(47, -94), (37, -112)]),
        (10, [(29, -56), (75, -65), (88, -83)]),
        (8, [(67, -64), (71, -84)]),
        (12, [(0, -17), (-42, -56), (-51, -78)]),
        (9, [(-42, -56), (-73, -69), (-82, -90)]),
    )
    for width, path in branches:
        line(c, path, shade, width)
    if tip:
        for width, path in branches:
            line(c, [(a - 1.8, b - 1) for a, b in path[1:]], tip, width * 0.48, 0.87)
            dot(c, *path[-1], width * 0.38, "FFD7A1", 0.94)
    c.restore()


def _depth(c):
    for far, col in ((1, "15508C"), (0, "0B3773")):
        rng = Random(302 + far)
        verts = [(-1500, 1490)]
        for x in range(-1500, 1750, 94):
            y = (
                1140
                - min(1, abs(x - 525) / 502) ** 2 * 224
                - 97 * far
                + rng.uniform(-41, 26)
            )
            verts.extend([(x, y + 26), (x + 19, y), (x + 74, y - 7), (x + 84, y + 25)])
            if rng.random() < 0.68:
                _fan(c, x + 43, y + 11, rng.uniform(0.31, 0.77), col)
        poly(c, verts + [(1800, 1490)], col)


def _shoal(c, t, flow):
    for k, y in enumerate((625, 736, 973, 681)):
        # Avoid multiplying episode time by changing strength. The fish
        # maintain station relative to one another as a surge carries them.
        start = ((73 * t + 796 * k + 1114 + 75 * flow) % 3160) - 1570
        for j in range(8):
            phase = j * 2.64 + 5 * k
            x = start + 57 * j + 7 * sin(phase + 2 * t)
            yy = y + 37 * sin(phase + 1.3 * k) + 10 * sin(t * 1.63 + phase)
            s = 0.58 + 0.27 * cos(j * 1.72 + k)
            c.save()
            c.translate(x, yy)
            c.rotate(0.14 * sin(phase + t * 1.4) - 0.05 * flow)
            c.scale(s, s)
            tail = 12 * sin(phase + 8 * t) * (1 + 0.35 * flow)
            col = "084274" if k == 0 else "092C65"
            poly(
                c,
                [(-15, 0), (-45, -16 + tail), (-41, tail), (-45, 16 + tail)],
                col,
                0.75,
            )
            poly(
                c,
                [
                    (-26, 0),
                    (-12, -10),
                    (0, -19),
                    (8, -13),
                    (25, -7),
                    (35, 0),
                    (17, 10),
                    (-5, 11),
                ],
                col,
                0.83,
            )
            poly(c, [(-13, -8), (3, -13), (24, -6), (8, -6)], "68DFEB", 0.64)
            dot(c, 20, -2, 2.5, "9CEAF9", 0.91)
            c.restore()


def _marine_snow(c, t, flow):
    rng = Random(1337)
    for j in range(105):
        x = rng.uniform(-600, 1280)
        y = rng.uniform(495, 1200)
        age = (j * 0.618034 + t * (0.31 + 0.08 * (j % 4))) % 1
        intensity = sin(age * tau * 0.5) ** 2
        size = 1.5 + j % 4 * 0.6
        x += age * (32 + flow * 308)
        y -= age * (26 + 7 * (j % 5)) + 6 * sin(j + t * 2)
        if flow > 0.03:
            line(
                c,
                [(x - 36 * flow, y + 2), (x, y)],
                "78F4F4",
                size,
                0.41 * intensity * flow,
            )
        dot(c, x, y, size, "CEFFFF", intensity * 0.76)


def _sand(c, t):
    c.save()
    c.move_to(-1560, 1154)
    c.curve_to(-300, 1096, 92, 1168, 352, 1155)
    c.curve_to(686, 1137, 750, 1190, 1090, 1129)
    c.line_to(1700, 1100)
    c.line_to(1700, 2650)
    c.line_to(-1560, 2650)
    c.close_path()
    c.clip()
    _wash(
        c,
        1149,
        1710,
        [
            (0, "418C9F"),
            (0.15, "D2B780"),
            (0.21, "FFE09D"),
            (0.33, "DAA669"),
            (0.55, "876C61"),
            (1, "102D50"),
        ],
    )
    rng = Random(2201)
    for j in range(73):
        x = rng.uniform(-441, 1270)
        y = rng.uniform(1163, 1440)
        w = rng.uniform(24, 176)
        h = rng.uniform(3, 14)
        poly(
            c,
            [(x, y), (x + w * 0.47, y - h), (x + w, y - 6), (x + w * 0.35, y + 1)],
            "855048",
            0.18,
        )
        line(
            c,
            [(x, y + 3), (x + w * 0.35, y + 3), (x + w * 0.77, y - 1)],
            "FFF7BD",
            3,
            0.47 + 0.26 * sin(t * 1.7 + j),
        )
    for i in range(97):
        x = rng.uniform(14, 1042)
        y = rng.uniform(1180, 1352)
        dot(c, x, y, rng.uniform(1, 3.6), "7A6559", 0.48)
    c.restore()


def _kelp(c, x, y, s, t, flow):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for j in range(7):
        phase = j * 1.81 + x * 0.03
        h = (112 + 81 * cos(j * 3.7)) * (1 - 0.14 * flow)
        lean = flow * 86 + sin(phase + 2 * t) * (12 + 7 * flow) + 26 * (j - 3)
        side = 19 * sin(phase + t * 2.2)
        c.new_path()
        c.move_to(0, 0)
        c.curve_to(
            lean * 0.21 - 42, -h * 0.33, lean * 0.56 + side - 22, -h * 0.83, lean, -h
        )
        c.curve_to(
            lean * 0.60 + side + 19, -h * 0.61, lean * 0.51 + 19, -h * 0.33, 0, 0
        )
        src(c, ("008982", "07B596", "127890")[j % 3])
        c.fill()
        line(
            c,
            [(1, -3), (lean * 0.30, -h * 0.43), (lean * 0.53 + side * 0.4, -h * 0.65)],
            "7DEDC6",
            2.3,
            0.68,
        )
    c.restore()


def _ledge(c, x, y, size, flip):
    c.save()
    c.translate(x, y)
    c.scale(size * flip, size)
    poly(
        c,
        [
            (-1660, 837),
            (-1660, -59),
            (-670, 40),
            (-548, -5),
            (-362, 25),
            (-193, -66),
            (-154, -35),
            (-91, -85),
            (10, -121),
            (79, -98),
            (132, -32),
            (111, 5),
            (172, 39),
            (198, 169),
            (313, 247),
            (393, 837),
        ],
        "082147",
    )
    poly(c, [(-102, -78), (9, -124), (80, -101), (42, -69), (-10, -61)], "248597")
    poly(
        c, [(10, -59), (79, -96), (131, -32), (113, -7), (86, -33), (49, -35)], "135183"
    )
    poly(c, [(-45, 26), (108, 1), (175, 39), (47, 58)], "144F7A")
    poly(c, [(108, 1), (174, 38), (148, 35), (104, 18), (16, 25)], "3D8EA5")
    poly(c, [(53, 68), (165, 47), (193, 157), (161, 145)], "0D3261")
    for k in range(12):
        dot(c, 82 + 22 * cos(k * 7.25), 5 * k - 45, 2 + k % 4, "071736", 0.69)
    c.restore()


def _sponges(c, x, y):
    c.save()
    c.translate(x, y)
    for j, (d, h, ang) in enumerate([(-43, 96, -0.23), (1, 140, 0.04), (40, 77, 0.47)]):
        c.save()
        c.translate(d, 0)
        c.rotate(ang)
        poly(c, [(-17, 2), (-25, -h), (24, -h), (16, 0)], "DF6C27")
        poly(c, [(-15, 0), (-24, -h), (-3, -h), (-2, 0)], "FFB139")
        for k in range(5):
            dot(c, -9 + 6 * sin(k * 4), -16 - 12 * k, 3, "A64F34")
        c.translate(0, -h)
        c.scale(1, 0.43)
        dot(c, 0, 0, 25, "FFDD83")
        dot(c, 0, 0, 17, "873245")
        dot(c, -2, 3, 12, "421D42")
        c.restore()
    c.restore()


def back(c, t, level, far):
    """Paint full bleed in stage coordinates. Positive flow travels right."""
    flow = max(0.0, min(1.0, level))
    c.save()
    c.new_path()
    c.set_line_join(1)
    c.set_line_cap(1)
    _wash(
        c,
        130,
        1280,
        [
            (0, "097DA7"),
            (0.24, "16CDCD"),
            (0.44, "078BBE"),
            (0.65, "145CA9"),
            (0.86, "103980"),
            (1, "061D51"),
        ],
    )
    c.save()
    c.translate(*far)
    _surface(c, t, flow)
    _depth(c)
    _shoal(c, t, flow)
    c.restore()
    _marine_snow(c, t, flow)
    _sand(c, t)
    for i in range(9):
        age = (i * 0.379 + t * 0.175) % 1
        x = 35 + 39 * sin(t * 1.4 + i) + 189 * flow * age
        y = 1053 - age * 524
        r = (5 + (i % 4) * 2.5) * sin(age * tau * 0.5)
        c.new_path()
        c.arc(x, y, r, 0, tau)
        src(c, "7EF7FF", 0.65)
        c.set_line_width(1.8)
        c.stroke()
        dot(c, x - r * 0.42, y - r * 0.49, r * 0.23, "D3FFFF", 0.86)
    _fan(c, 2, 996, 1.72, "092554")
    _fan(c, 1091, 1058, 1.83, "0C2354")
    _kelp(c, 78, 1140, 1.25, t, flow)
    _kelp(c, 983, 1117, 1.46, t, flow)
    _fan(c, 1011, 1132, 1.05, "843898", "FD73B0")
    _fan(c, 13, 1105, 1.36, "D83A63", "FF846D")
    _ledge(c, -25, 1138, 1, 1)
    _ledge(c, 1102, 1181, 1.17, -1)
    _sponges(c, 29, 1177)
    _kelp(c, 36, 1243, 0.81, t, flow)
    _fan(c, 967, 1285, 0.89, "EB4256", "FF9B59")
    _kelp(c, 1040, 1332, 0.95, t, flow)
    _ledge(c, -93, 1340, 1.36, 1)
    _ledge(c, 1111, 1477, 1.49, -1)
    c.restore()
