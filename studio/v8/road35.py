"""The road and the trail. Original screen-printed vector sets for the portrait shot."""

from math import sin, cos, pi
from ink import N, W, Y, poly, line, rect, label, dot, smooth, mask
from morning34 import gradient
from dino33 import shape, oval
import wordmark

D = "102639"
R = "D05D34"
M = "466A73"
P = "D7E9EA"
T = "20766C"


def facet(c, pts, col, w=5):
    poly(c, pts, col)
    if w:
        line(c, pts + [pts[0]], D, w)


def tree(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    facet(c, [(-10, 0), (-6, -168), (6, -178), (12, 0)], "725844")
    for j in range(3):
        a = j * 44
        facet(
            c,
            [
                (-93 + a, -112 - a),
                (-48 + a, -167 - a),
                (-63 + a, -172 - a),
                (-23 + a, -211 - a),
                (5 + a, -163 - a),
                (1 + a, -150 - a),
                (36 + a, -125 - a),
                (-2 + a, -108 - a),
            ],
            ["305A56", "346F63", "498373"][j],
        )
        poly(
            c, [(-90 + a, -117 - a), (-25 + a, -205 - a), (-34 + a, -156 - a)], "86AF7B"
        )
    c.restore()


def travel(n, u):
    if n < 6:
        return 0
    if n > 6:
        return 1
    return smooth((u - 0.03) / 0.94)


def pan(n, u):
    return 864 * travel(n, u)


def shoes(u):
    phase = travel(6, u) * 14
    steps = []
    for offset in (0, 0.5):
        q = (phase + offset) % 1
        # At the end of each stride the foot returns to the same local position.
        dx = (786 * 380 / 184 / 14) * (smooth((q - 0.5) * 2) - q + 0.25)
        dy = -28 * sin(pi * max(0, 2 * q - 1)) ** 2
        steps.append((dx, dy))
    return dict(move="run", air=0, shoes=steps)


def back(c, b, t, u):
    n = int(b["beat_id"][1:])
    c.save()
    shift = pan(n, u)
    c.translate(-shift, 0)
    c.set_line_join(0)
    c.set_line_cap(0)
    gradient(c, -180, 1180, "459BCD", "D3E8E1")
    c.save()
    c.translate(shift * 0.58 + t % 100 * 0.35, 0)
    for x, y in [(-60, 508), (644, 378), (450, 614)]:
        poly(
            c,
            [
                (x, y),
                (x + 170, y - 12),
                (x + 230, y - 46),
                (x + 302, y - 41),
                (x + 361, y - 16),
                (x + 612, y),
                (x + 320, y + 10),
            ],
            "F3F7EF",
            0.81,
        )
    for i in range(-5, 16):
        x = i * 112
        y = 700 + 102 * sin(i * 12.79)
        rect(c, x, y, 104, 990 - y, "80ADBB")
        rect(c, x, y, 34, 990 - y, "A4C6CD")
        for j in range(9):
            rect(c, x + 44, y + 18 + 25 * j, 53, 7, "6894A7")
    c.restore()
    for i in range(-2, 15):
        tree(c, i * 91, 961, 0.8 + 0.19 * sin(i))
    for x, y in [(-132, 534), (118, 692), (868, 589)]:
        facet(
            c,
            [(x, y), (x + 171, y - 34), (x + 246, y + 4), (x + 246, 968), (x, 968)],
            "385869",
        )
        facet(c, [(x, y), (x + 171, y - 34), (x + 171, 965), (x, 965)], "97BFC4")
        for j in range(int((943 - y) / 40)):
            yy = y + 16 + 40 * j
            facet(
                c,
                [
                    (x + 6, yy),
                    (x + 165, yy - 24),
                    (x + 165, yy - 4),
                    (x + 6, yy + 20),
                ],
                "446F83",
                3,
            )
            line(c, [(x + 178, yy - 2), (x + 237, yy + 16)], "213E50", 9)
        for i in range(1, 5):
            line(c, [(x + i * 34, y - i * 6), (x + i * 34, 962)], D, 3)
    for x in [60, 974]:
        line(c, [(x, 990), (x, 574), (x + 74, 527), (x + 148, 527)], D, 10)
        rect(c, x + 85, 524, 80, 13, D)
    for i in range(9):
        tree(c, 1201 + i * 126, 984, 1.34 + 0.24 * cos(i))
    rect(c, -220, 964, 1600, 40, D)
    for x in range(-90, 1320, 101):
        rect(c, x, 977, 66, 14, "BEC9BE")
    rect(c, -220, 1004, 1600, 248, "546572")
    for i in range(-1, 7):
        rect(c, i * 213, 1115, 137, 8, P)
    for i in range(6):
        x = 299 + i * 74
        poly(
            c,
            [
                (x, 1010),
                (x + 37, 1010),
                (x + 81 + i * 16, 1240),
                (x + 28 + i * 16, 1240),
            ],
            "B9C7C6",
        )
    rect(c, -220, 1245, 1600, 720, "8FA4A9")
    for i in range(-2, 11):
        line(c, [(i * 153, 1248), (i * 313 - 462, 1950)], M, 4)
    for y in [1245, 1327, 1461, 1675, 1900]:
        rect(c, -200, y, 1600, 6, M)
    poly(
        c,
        [(-200, 1412), (1030, 1730), (1300, 1589), (1300, 2000), (-200, 2000)],
        "637D89",
    )
    for i in range(-1, 6):
        x = 235 * i
        facet(c, [(x, 1670), (x + 21, 1665), (x + 56, 1940), (x + 24, 1940)], D)
    for y in [1678, 1750]:
        rect(c, -200, y, 1600, 27, D)
        rect(c, -200, y, 1600, 6, "B1D0D2")
    c.save()
    c.translate(864, 0)
    c.move_to(325, 962)
    c.line_to(1350, 962)
    c.line_to(1350, 2000)
    c.line_to(12, 2000)
    c.close_path()
    c.clip()
    rect(c, -220, 963, 1600, 1000, "66836A")
    for i in range(36):
        x = i * 61 % 1220
        y = 1000 + i * 67 % 812
        facet(
            c,
            [
                (x, y),
                (x - 19, y - 23),
                (x + 7, y - 10),
                (x + 12, y - 37),
                (x + 16, y),
            ],
            "345B50",
            2,
        )
    facet(c, [(376, 962), (529, 962), (1580, 1960), (169, 1960)], "997F61")
    for i in range(6):
        xx = 445 + 32 * i + (-1) ** i * 44
        yy = 998 + i * 40
        k = 0.31 + i * 0.124
        oval(c, xx, yy, 65 * k, 25 * k, "493D35")
        for j in range(4):
            oval(c, xx + (j - 1.5) * 27 * k, yy - 21 * k, 11 * k, 8 * k, "493D35")
        if i % 2:
            for j in range(4):
                line(
                    c,
                    [(xx + j * 8, yy), (xx + j * 11 - 10, yy - 27 + 4 * j)],
                    "516837",
                    6,
                )
    c.restore()
    line(c, [(1189, 962), (876, 2000)], D, 7)
    line(c, [(1128, 1170), (1128, 867)], D, 10)
    facet(c, [(1046, 844), (1160, 844), (1200, 886), (1160, 928), (1046, 928)], Y)
    label(c, "RỪNG", 1116, 886, 28, D, "black", 120, "m")
    car(c, -105, 1101)
    line(c, [(92, 1230), (92, 824)], D, 12)
    rect(c, 29, 806, 254, 77, D)
    label(c, "THÔNG XE", 156, 844, 35, W, "black", 226, "m")
    rect(c, 29, 883, 254, 10, Y)

    c.restore()


def car(c, x, y):
    c.save()
    c.translate(x, y)
    oval(c, 136, -5, 229, 21, D, 0.5)
    facet(
        c,
        [
            (-145, -72),
            (-116, -134),
            (-20, -209),
            (164, -209),
            (255, -128),
            (351, -99),
            (366, -37),
            (344, -19),
            (-142, -19),
        ],
        "DFEAE6",
        8,
    )
    facet(c, [(49, -193), (156, -193), (225, -126), (49, -126)], "244659")
    poly(c, [(58, -188), (153, -188), (193, -153)], "598492")
    line(c, [(40, -203), (40, -45), (152, -45)], M, 4)
    rect(c, 60, -112, 35, 7, D)
    rect(c, 301, -89, 52, 17, Y)
    for i in (-66, 233):
        dot(c, i, -48, 51, N)
        dot(c, i, -48, 29, "73949D")
        dot(c, i, -48, 15, D)
    c.restore()


def step(distance, near, j):
    # Distance in local coordinates. Four staggered phases. The stance
    # displacement cancels body travel even when the shot scale changes.
    length = 178
    phase = (j * 0.40 + near * 0.20 + 0.015) % 1
    q = (phase + distance / length) % 1
    swing = max(0, (q - 0.66) / 0.34)
    dx = length * (q - 0.33 - smooth(swing))
    lift = 36 * sin(pi * swing) ** 2
    return dx, lift


def limb(c, near, j, distance):
    dx, lift = step(distance, near, j)
    a = (-121 if j == 0 else 84) + (17 if near else -14)
    bottom = (-2 if near else -23) - lift
    foot = a + dx
    knee = a + dx * 0.46 + (-10 if j else 9)
    y = -123 - lift * 0.44
    fill = "AD6342" if near else "643F39"
    # Inside the shoulder and hip use an open contour, not a horizontal seam.
    edge = [
        (a - 38, -261),
        (a - 37, -205 if near else -255),
        (knee - 32, y),
        (foot - 30, bottom - 43),
        (foot - 48, bottom - 24),
        (foot - 49, bottom - 8),
        (foot - 38, bottom),
        (foot + 32, bottom),
        (foot + 38, bottom - 12),
        (foot + 29, bottom - 49),
        (knee + 32, y),
        (a + 41, -220 if near else -255),
        (a + 39, -265),
    ]
    poly(c, edge, fill)
    line(c, edge[1:-1], D, 7)
    if near:
        poly(
            c,
            [
                (a - 33, -237),
                (a - 20, -213),
                (knee - 14, y),
                (foot - 14, bottom - 36),
                (foot - 27, bottom - 29),
                (knee - 26, y),
            ],
            "D78D55",
        )
        poly(
            c,
            [
                (a + 36, -245),
                (a + 16, -210),
                (knee + 15, y),
                (foot + 18, bottom - 16),
                (foot + 29, bottom - 13),
                (knee + 28, y),
            ],
            "87503A",
        )
        for r in range(3):
            xx = foot - 42 + r * 18
            facet(
                c,
                [
                    (xx, bottom - 4),
                    (xx + 3, bottom - 16),
                    (xx + 12, bottom - 18),
                    (xx + 16, bottom - 4),
                ],
                "DABBA0",
                2,
            )


def animal(c, x, y, k, t, stride=0, bend=0):
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    rust = "AD6342"
    lit = "D78D55"
    shade = "693F37"
    oval(c, 0, -8, 252, 20, D, 0.42)
    for near in (0, 1):
        for j in (0, 1):
            dx, lift = step(stride / k, near, j)
            oval(
                c,
                (-121 if j == 0 else 84) + (17 if near else -14) + dx - 5,
                -2 if near else -23,
                53,
                7,
                D,
                0.73 * (1 - lift / 45),
            )
    for near in (0, 1):
        for j in (0, 1):
            limb(c, near, j, stride / k)
        if not near:
            hx = -212 + 12 * sin(t) + bend * 8
            hy = -606 + 7 * sin(1.8 * t) + bend * 87
            shape(
                c,
                rust,
                (hx - 20, hy + 5),
                (hx + 32, hy + 119, -273, -278, -160, -204),
                (-59, -140, 80, -172, 157, -241),
                (254, -303, 438, -285, 639, -232 + 28 * sin(t)),
                (359, -353, 240, -294, 124, -381),
                (54, -430, -25, -406, -100, -366),
                (-166, -339, hx + 63, hy + 84, hx + 19, hy - 17),
                width=8,
            )
            shape(
                c,
                lit,
                (hx + 12, hy + 1),
                (hx + 56, hy + 108, -152, -323, -95, -360),
                (-11, -410, 71, -418, 134, -362),
                (29, -386, -10, -336, -95, -330),
                (-178, -300, hx + 37, hy + 110, hx + 12, hy + 1),
                width=0,
            )
            shape(
                c,
                shade,
                (hx - 13, hy + 18),
                (hx + 32, hy + 109, -240, -316, -142, -247),
                (-85, -205, 40, -223, 118, -252),
                (-13, -139, -180, -171, -193, -274),
                width=0,
            )
            for j in range(7):
                line(
                    c,
                    [
                        (-67 + 28 * j, -366 + 6 * sin(j)),
                        (-89 + j * 28, -316 + 11 * sin(j)),
                    ],
                    shade,
                    8,
                )
            c.save()
            c.translate(hx, hy)
            facet(
                c,
                [
                    (-93, 8),
                    (-80, -15),
                    (-47, -22),
                    (-26, -38),
                    (8, -37),
                    (27, -15),
                    (14, 9),
                    (-26, 24),
                    (-84, 23),
                ],
                lit,
                7,
            )
            line(c, [(-86, 12), (-33, 10), (-15, 5)], shade, 4)
            dot(c, -18, -16, 8, N)
            dot(c, -19, -18, 2.6, Y)
            dot(c, -72, -5, 3, N)
            if bend > 0.4:
                line(c, [(-85, 13), (-150, 47)], T, 5)
                for j in range(3):
                    poly(
                        c,
                        [
                            (-100 - j * 16, 21 + j * 8),
                            (-133 - j * 16, 9 + j * 8),
                            (-119 - j * 16, 32 + j * 8),
                        ],
                        T,
                    )
            c.restore()
    c.restore()


def crossing(delta):
    # Solve both centreline equations at the same point, including on a detour.
    y = 332
    for _ in range(15):
        x = 289 + 27 * sin((y - 43) * 0.025)
        y = 332 - delta * sin(pi * (x - 15) / 560)
    return x, y


def diagram(c, n, u, t):
    c.save()
    c.translate(390, 552)
    rect(c, 10, 12, 590, 668, N)
    rect(c, 0, 0, 590, 668, "C3D9CF")
    for i in range(15):
        rect(c, 41 * i, 0, 2, 668, "A4BEBA")
        rect(c, 0, 48 * i, 590, 2, "A4BEBA")
    for y in [0, 508]:
        facet(
            c,
            [
                (0, y),
                (590, y),
                (590, y + 138),
                (435, y + 118),
                (263, y + 160),
                (157, y + 120),
                (0, y + 154),
            ],
            "316559",
        )
        for i in range(25):
            x = i * 23
            poly(
                c,
                [(x, y + 91), (x + 19, y + 22 + i % 4 * 8), (x + 40, y + 92)],
                "518577",
            )
    pts = [(289 + 27 * sin(i * 0.15), i * 6 + 43) for i in range(98)]
    line(c, pts, D, 65)
    line(c, pts, Y, 48)
    for j in range(8):
        x, y = pts[int((j * 12 + t * 8) % 96)]
        poly(c, [(x - 12, y - 8), (x + 12, y - 8), (x, y + 9)], D)
    for y, s in [(65, "RỪNG BẮC"), (604, "RỪNG NAM")]:
        rect(c, 162, y - 29, 266, 58, N)
        label(c, s, 295, y, 32, W, "black", 248, "m")
    if n > 9:
        delta = 134 * sin(u * 2 * pi) if n == 11 else 0
        pts = [(15 + 7 * i, 332 - delta * sin(pi * i / 80)) for i in range(81)]
        path = pts[: max(2, int(81 * smooth(u / 0.55)))] if n == 10 else pts
        line(c, path, D, 62)
        line(c, path, "617481", 48)
        for i in range(1, len(path) - 4, 6):
            line(c, path[i : i + 4], W, 4)
        if n != 12 and len(path) > 46:
            x, y = crossing(delta)
            dot(c, x, y, 34, D)
            dot(c, x, y, 28, "B93C25")
            for s in [-1, 1]:
                line(c, [(x - 12, y + s * 12), (x + 12, y - s * 12)], W, 6)
        if n == 12:
            for y in [293, 369]:
                rect(c, 160, y, 270, 9, D)
            for x in [160, 420]:
                rect(c, x, 285, 12, 100, N)
            for i in range(3):
                rect(c, 25 + (i * 173 + 130 * t) % 490, 317, 37, 23, W)
            rect(c, 191, 197, 211, 58, N)
            label(c, "CẦU XE", 296, 226, 33, Y, "black", 194, "m")
    c.restore()


def scene(c, b, u, t):
    n = int(b["beat_id"][1:])
    c.set_line_join(0)
    c.set_line_cap(0)
    c.save()
    c.translate(-pan(n, u), 0)
    if n <= 4:
        d = 1420 * smooth(u) if n == 4 else 0
        bend = (
            0.16 + 0.69 * smooth(u)
            if n == 1
            else 0.85 * (1 - smooth(u / 0.34)) if n == 4 else 0.85
        )
        animal(c, 702 - d, 1175, 1.04, t, d, bend)
    if n in (5, 6):
        for j in range(2):
            entry = smooth((u - 0.07 * (1 - j)) / 0.49) if n == 5 else 1
            leave = 1610 * smooth(u / 0.94) if n == 6 else 0
            d = (4 * 178 * 0.82 if not j else 5 * 178 * 1.02) * entry + leave
            animal(c, 1400 - d, 1062 + j * 125, 0.82 + 0.2 * j, t + j, d)
    if n == 8:
        d = 1810 * smooth(u)
        animal(c, 2240 - d, 1006, 0.67, t, d)
    c.restore()
    if 9 <= n <= 12:
        diagram(c, n, u, t)
    if n == 13:
        c.save()
        c.translate(382, 585)
        c.rotate(-0.035)
        rect(c, 9, 12, 589, 618, N)
        rect(c, 0, 0, 589, 618, "F1F3EB")
        rect(c, 0, 0, 589, 87, D)
        label(c, "BIÊN BẢN", 289, 44, 42, W, "black", 496, "m")
        label(c, "NGÀY THÔNG XE", 44, 143, 29, M, "black", 493)
        line(c, [(43, 190), (545, 190)], D, 5)
        label(c, "VẬT CẢN", 44, 249, 36, D, "black", 487)
        if u > 0.21:
            label(c, "KHỦNG LONG", 44, 338, 53, D, "black", 481)
        if u > 0.54:
            line(
                c, [(35, 355), (35 + 478 * smooth((u - 0.54) / 0.1), 315)], "B33821", 12
            )
        if u > 0.78:
            rect(c, 36, 411, 502, 92, Y)
            label(c, "CON ĐƯỜNG", 286, 457, 57, N, "black", 480, "m")
        c.restore()
    x = 312 - 78 * travel(n, u)
    h = 184 + 47 * (smooth(u) if n == 7 else int(n > 7))
    if n == 9:
        h += 45 * smooth(u)
    if n > 9:
        h = 276
    return x, 1285, h, (630, 651 if n < 6 else 1060 if n <= 7 else 798)


def ui(c, b, index, n, u):
    on_dark = b.get("title_on_dark", False)
    wordmark.draw(c, 630, 135, 298, dark=not on_dark)
    boxes = []
    if b.get("editing_standard") == "smooth_v2":
        # Film-wide clock, no resetting segments or changing scene counter.
        rect(c, 91, 165, 480, 8, M)
        rect(c, 91, 165, 480 * max(0.0,min(1.0,b["film_progress"])), 8, Y)
    else:
        rect(c, 91, 147, 63, 48, N)
        boxes.append(label(c, f"{index+1:02}", 122, 171, 29, Y, "black", 52, "m"))
        step, cell = min(29, 420 / n), min(23, 340 / n)
        for i in range(n):
            x = 168 + i * step
            rect(c, x, 166, cell, 9, Y if i < index else M)
            if i == index:
                rect(c, x, 166, cell * max(0.0, min(1.0, u)), 9, Y)
    a, z = b["copy"]
    boxes.append(label(c, a, 91, 282, 59, W if on_dark else D, "black", 811, shadow=2 if on_dark else 0))
    _, w, h, _ = mask(z, 72, "black", 803)
    rect(c, 83, 381 - h / 2 - 18, w + 42, h + 36, Y)
    rect(c, 83, 381 - h / 2 - 18, 8, h + 36, D)
    boxes.append(label(c, z, 106, 381, 72, N, "black", 803))
    cap = b["caption"]
    if cap:
        _, w, h, _ = mask(cap, 53, "inter", 808)
        rect(c, 513 - w / 2 - 21, 1421 - h / 2 - 19, w + 42, h + 38, D)
        boxes.append(label(c, cap, 513, 1421, 53, W, "inter", 808, "m"))
    if any(x < 65 or y < 125 or r > 954 or d > 1525 for x, y, r, d in boxes):
        raise ValueError(boxes)
    return boxes
