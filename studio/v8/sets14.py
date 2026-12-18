"""Full-bleed environments for the V14 camera. Stage units are portrait pixels."""

from math import pi, tau, sin, cos, exp, floor
from random import Random
from functools import lru_cache
import cairocffi as ca

if __package__:
    from .ink import src, dot, poly, line, rect, glow, rgb, smooth, N, W
else:
    from ink import src, dot, poly, line, rect, glow, rgb, smooth, N, W


def _wash(c, x, y, w, h, *stops, horiz=False):
    g = ca.LinearGradient(x, y, x + w if horiz else x, y if horiz else y + h)
    for n, col in enumerate(stops):
        g.add_color_stop_rgb(
            n / (len(stops) - 1), *(rgb(col) if isinstance(col, str) else col)
        )
    c.rectangle(x, y, w, h)
    c.set_source(g)
    c.fill()


def _sky(c, *colors):
    _wash(c, -550, -400, 2200, 2800, *colors)


def _oval(c, x, y, rx, ry, col, a=1):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    dot(c, 0, 0, 1, col, a)
    c.restore()


def _round(c, x, y, w, h, r, col):
    c.new_path()
    for n, (u, v) in enumerate(
        ((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))
    ):
        c.arc(u, v, r, (n - 1) * pi / 2, n * pi / 2)
    c.close_path()
    if col:
        src(c, col)
        c.fill()
    else:
        c.clip()


def _bar(c, x, y, w, h):
    _wash(c, x, y, w, h, "0A1930", "4F708B", "A1BED4", "38516D", "14233A", horiz=h > w)


@lru_cache(3)
def _city(level):
    # Seamless strips, rasterized once to keep all glazing details at speed.
    s = ca.ImageSurface(ca.FORMAT_ARGB32, 2400, 640)
    c = ca.Context(s)
    rng = Random(114 + level)
    color = ("668BA3", "395570", "14304A")[level]
    side = ("8EB2BB", "587791", "204467")[level]
    for i in range(24):
        x = i * 100
        y = rng.randint(15 + level * 117, 260 + level * 115)
        w = rng.randint(67, 100)
        rect(c, x, y, w, 650, color)
        rect(c, x, y, w * 0.23, 650, side)
        rect(c, x + 6, y - 7, w * 0.66, 8, color)
        if i % 4 == 0:
            rect(c, x + 21, y - 30, w * 0.31, 30, color)
            line(c, [(x + 33, y), (x + 33, y - 58)], color, 3)
            dot(c, x + 33, y - 58, 3, "FC9476")
        for v in range(y + 12, 637, 15):
            if i % 3 == 1:
                rect(c, x + 3, v, w - 7, 6, "0E2843", 0.48)
                rect(c, x + 5, v, rng.randrange(9, 46), 4, "FFC97F", rng.random() * 0.6)
            else:
                for u in range(x + int(w * 0.23) + 4, x + w - 9, 13):
                    a = rng.random()
                    rect(
                        c,
                        u,
                        v,
                        8,
                        8,
                        "FFD290" if a > 0.87 else "152F47",
                        0.56 if a > 0.87 else 0.31,
                    )
    return s


def _pool(c, x, y, rx, ry, color, strength):
    """A local light pool. Stretching the gradient limits the painted region."""
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    glow(c, 0, 0, 1, color, strength)
    c.restore()


def tram_travel(t, brake_at):
    """Integral of the metro's normalized velocity during linear braking."""
    z = min(max(t - brake_at, 0), 1.1)
    return min(t, brake_at) + z - z * z / 2.2


def _tram(c, t, shift, light, brake_at, far):
    travel = tram_travel(t, brake_at)
    post_phase = (-travel * 901) % 635
    _sky(c, "051328", "1B334C", "536B7F", "12273C", "0B1529")
    c.translate(0.36 * shift, 0)
    for x in (-1300, -16, 1268):
        _round(c, x, 464, 1112, 620, 71, "90AEC1")
        _round(c, x + 3, 467, 1106, 609, 70, "071626")
        c.save()
        _round(c, x + 25, 489, 1062, 565, 49, None)
        c.translate(x + 16, 0)
        _wash(c, -100, 459, 1350, 640, "2B6695", "87B7C8", "FDB283", "BB6784")
        for k, rate in enumerate((93, 263, 535)):
            dx = (-travel * rate - 0.36 * shift + k * 470 + far[0]) % 2400
            for base in (dx - 2400, dx):
                c.set_source_surface(_city(k), base, 509 - k * 8 + far[1])
                c.paint()
        _pool(c, 740, 688, 482, 312, "FFBB74", 0.31)
        for base in range(-1, 4):
            px = base * 635 + post_phase
            rect(c, px, 489, 16, 575, "0B253B", 0.8)
            line(c, [(px, 548), (px - 115, 499)], "123555", 9)
        for yy in (937, 958, 1020):
            rect(c, -50, yy, 1200, 12, "0D2842")
            rect(c, -50, yy, 1200, 2, "A4C4CC")
        rect(c, -50, 460, 1200, 620, "052643", 0.27)
        for u, w in ((198, 85), (311, 23), (949, 136)):
            poly(
                c,
                [(u, 470), (u + w, 470), (u + w - 242, 1070), (u - 242, 1070)],
                "D2F7FF",
                0.085,
            )
        c.restore()
    # Ceiling lighting and recessed linear vents.
    for y, h in ((-130, 86), (256, 26), (405, 17)):
        _wash(c, -560, y, 2200, h, "425B71", "142637", "07182C")
    for x in range(-500, 1650, 72):
        rect(c, x, 325, 52, 17, "0B1B2E")
        rect(c, x, 342, 52, 2, "8EABB6", 0.64)
    _wash(c, -460, 362, 2100, 36, "48728A", "CEFFFF", "7DC1D9")
    for x in range(-460, 1550, 416):
        rect(c, x, 360, 9, 42, "284052")
    for x in range(-252, 1580, 416):
        _pool(c, x, 384, 276, 96, "B8FFFF", 0.19)
        _pool(c, x, 400, 179, 32, "F4FFFF", 0.27)
    rect(c, -500, 462, 2100, 13, "030B16", 0.32)
    _bar(c, -500, 435, 2100, 28)
    # Rail-mounted triangular hand loops. A damped forward catch at braking.
    z = max(0, t - brake_at)
    swing = 0.54 * smooth(z / 0.45) * (1 - smooth((z - 0.73) / 0.65))
    q = max(0, z - 1.1)
    swing -= 0.22 * sin(q * 7) * exp(-q * 2)
    for j, x in enumerate((-305, 112, 336, 745, 969, 1375)):
        c.save()
        c.translate(x, 447)
        c.rotate(-swing * (1 + 0.064 * cos(j)) + 0.026 * sin(3.7 * t + j))
        line(c, [(5, 84), (-43, 161), (53, 161), (5, 84)], "051326", 29, 0.27)
        _bar(c, -14, 0, 28, 87)
        _round(c, -23, -11, 46, 36, 7, "0A1827")
        dot(c, 0, 5, 6, "9DB5C4")
        for col, wd in (("0B1927", 28), ("F3A432", 19), ("FFD453", 12)):
            line(c, [(0, 73), (-48, 151), (48, 151), (0, 73)], col, wd)
        line(c, [(-36, 145), (34, 145)], "FFF1A4", 3, 0.95)
        line(c, [(-41, 142), (-6, 84)], "FFFADC", 3, 0.69)
        c.restore()
    # Bucket seats, foot space and the anti-slip band at the floor seam.
    _wash(c, -480, 1062, 2050, 214, "17283D", "336185", "10263B", "080F20")
    for x in range(-492, 1610, 258):
        _round(c, x, 1070, 250, 88, 18, "0C385B")
        _round(c, x + 5, 1073, 240, 74, 15, "12688D")
        _round(c, x + 19, 1086, 212, 50, 14, "0E5378")
        _round(c, x, 1148, 251, 44, 17, "091C33")
        _round(c, x + 2, 1146, 245, 31, 15, "328AA7")
        rect(c, x + 16, 1152, 215, 4, "79CFE5", 0.67)
        rect(c, x + 46, 1192, 12, 73, "364D62")
        _pool(c, x + 107, 1096, 117, 30, "79EAFA", 0.21)
        _pool(c, x + 86, 1151, 88, 9, "E8FAFF", 0.39)
        _pool(c, x + 124, 1197, 155, 26, "020818", 0.64)
    _wash(c, -550, 1265, 2250, 1010, "233B51", "142138", "081628")
    for j in range(-8, 9):
        line(c, [(540 + 135 * j, 1266), (540 + 460 * j, 2310)], "0E1B2C", 3)
    rect(c, -500, 1267, 2200, 7, "FBB841", 0.77)
    rect(c, -500, 1280, 2200, 3, "ED9F24", 0.58)
    # Backlight spills across the sill, seat mouldings and polished floor.
    # Only posts crossing the window interrupt the warm light.
    c.save()
    c.move_to(7, 1062)
    c.line_to(1066, 1062)
    c.line_to(915, 1620)
    c.line_to(-145, 1620)
    c.close_path()
    c.clip()
    _pool(c, 649, 1091, 566, 175, "FFC589", 0.16)
    _pool(c, 592, 1353, 598, 173, "74CEFF", 0.19)
    _pool(c, 640, 1296, 374, 62, "FFB75F", 0.18)
    for w, opacity in ((63, 0.05), (41, 0.07), (24, 0.12)):
        shade = ca.LinearGradient(0, 1250, 0, 1470)
        shade.add_color_stop_rgba(0, *rgb("04102A"), opacity)
        shade.add_color_stop_rgba(1, *rgb("04102A"), 0)
        for base in range(-1, 3):
            x = base * 635 + post_phase
            c.move_to(x - w, 1062)
            c.line_to(x + w, 1062)
            c.line_to(x + w - 108, 1470)
            c.line_to(x - w - 108, 1470)
            c.close_path()
        c.set_source(shade)
        c.fill()
    c.restore()
    for x in (-61, 1142):
        _bar(c, x - 28, 300, 56, 984)


def _mix(a, b, t):
    return tuple(u + (v - u) * t for u, v in zip(rgb(a), rgb(b)))


def _tree(c, x, y, h, col):
    rect(c, x - h * 0.035, y - h, h * 0.07, h, col)
    for i in range(4):
        p = y - h + i * 0.17 * h
        w = h * (0.095 + 0.042 * i)
        poly(c, [(x, p), (x - w, p + 0.38 * h), (x + w, p + 0.38 * h)], col)


def _ridge(c, t, shift, light, far):
    v = max(0, min(1, light))
    rng = Random(414)
    _sky(c, "030920", "081329", "101732", "061426")
    _wash(
        c,
        -500,
        -390,
        2150,
        1530,
        *[
            _mix(a, b, v)
            for a, b in [
                ("050923", "162D66"),
                ("101436", "236AAA"),
                ("1B2956", "69BAC4"),
                ("854A60", "FFB077"),
                ("BB686D", "FFD99D"),
            ]
        ]
    )
    for k in range(194):
        x = rng.randrange(-310, 1450)
        y = rng.randrange(-200, 1025)
        dot(c, x, y, rng.uniform(0.6, 2.7), W, (1 - v) * (0.65 + 0.31 * sin(t * 3 + k)))
    c.save()
    c.translate(*far)
    for j in range(22):
        x = rng.uniform(-520, 1500)
        y = rng.uniform(675, 1030)
        if -60 < x < 820:
            y += 220
        x += 7 * t + 0.08 * shift
        w = rng.randrange(90, 430)
        poly(
            c,
            [
                (x, y),
                (x + w * 0.36, y - 8),
                (x + w * 0.59, y - 5),
                (x + w * 0.69, y - 18),
                (x + w, y + 4),
                (x + w * 0.35, y + 1),
            ],
            "FFDDB5",
            0.10 + 0.26 * v,
        )
    for j, (a, b) in enumerate(
        (("35264E", "B97775"), ("241F42", "785775"), ("121B37", "343859"))
    ):
        c.save()
        c.translate((0.13 + j * 0.16) * shift, 0)
        points = []
        for x in range(-480, 1600, 40):
            y = (
                1046
                + j * 43
                - 190 * min(1, abs(x - 540) / 555) ** 2
                + 36 * sin(0.018 * x + 3 * j)
                + rng.uniform(-21, 21)
            )
            points.append((x, y))
        c.set_source_rgb(*_mix(a, b, v))
        for x, y in points:
            c.line_to(x, y)
        c.line_to(1630, 1450)
        c.line_to(-480, 1450)
        c.fill()
        # Glancing sunset on the skyline, cooler edges during totality.
        line(c, points, "A4CCFF", 2.8, 0.18 * (1 - v))
        line(c, points, "FFCF89", 3.6, 0.48 * v / (1 + j))
        for k in range(1, len(points) - 1):
            x, y = points[k]
            if points[k - 1][1] > y < points[k + 1][1]:
                side = -1 if x > 540 else 1
                poly(
                    c,
                    [
                        (x, y),
                        points[k + side],
                        (x + side * 60, y + 82),
                        (x + side * 19, y + 38),
                        (x + side * 12, y + 47),
                    ],
                    "FFE0C6",
                    (0.15 + 0.5 * v) / (j + 1),
                )
        c.restore()
    c.restore()
    _pool(c, 634, 1026, 461, 116, "FF9854", 0.21 * v)
    _wash(
        c,
        -480,
        1129,
        2060,
        360,
        _mix("34213F", "DB9578", v),
        _mix("0F1E36", "395770", v),
        "0B1329",
    )
    for j in range(123):
        y = 1130 + rng.random() * 151
        x = rng.randrange(-350, 1420) + 11 * sin(t * 2 + j)
        rect(
            c,
            x,
            y,
            rng.uniform(5, 91),
            rng.uniform(1, 4),
            "FFD485" if abs(x - 550) < 133 else "7EABC6",
            rng.uniform(0.05, 0.52) * (0.38 + 0.62 * v),
        )
    # Observatory on a pine-clad rocky outcrop to the right of the disc.
    c.save()
    c.translate(0.6 * shift, 0)
    poly(
        c,
        [
            (685, 1145),
            (795, 1101),
            (814, 1053),
            (981, 1023),
            (1190, 972),
            (1500, 943),
            (1500, 1155),
        ],
        "0A142F",
    )
    for j in range(49):
        x = rng.uniform(962, 1460)
        _tree(c, x, 1100 - (x - 940) * 0.21, rng.uniform(45, 147), "0A142F")
    dot(c, 909, 989, 83, "111D3B")
    dot(c, 901, 986, 75, "354568", 0.46 + 0.35 * v)
    c.arc(909, 989, 82, pi, 1.57 * pi)
    src(c, "FFE5BA", 0.14 + 0.73 * v)
    c.set_line_width(4)
    c.stroke()
    poly(c, [(853, 949), (866, 928), (939, 996), (912, 1001)], "0A1129")
    line(c, [(850, 928), (912, 988)], "111934", 23)
    line(c, [(849, 921), (880, 951)], "7481A3", 5)
    rect(c, 819, 992, 180, 87, "101832")
    rect(c, 808, 984, 202, 12, "070F25")
    for x in range(840, 988, 30):
        rect(c, x, 1011, 12, 21, "FFC172", 0.91 - 0.52 * v)
        _pool(c, x + 6, 1022, 34, 43, "FFAA42", 0.34 * (1 - v))
    glow(c, 925, 898, 26, "FF6352", 0.33 + 0.15 * cos(4 * t))
    dot(c, 925, 898, 4, "FF5441", 0.77 + 0.21 * cos(4 * t))
    c.restore()
    poly(
        c,
        [
            (-450, 1102),
            (170, 1228),
            (357, 1253),
            (723, 1260),
            (1275, 1172),
            (1580, 1195),
            (1580, 2220),
            (-450, 2220),
        ],
        "071126",
    )
    line(
        c,
        [(-200, 1151), (170, 1228), (357, 1253), (723, 1260), (1275, 1172)],
        "FFC384",
        3,
        0.13 + 0.27 * v,
    )
    _pool(c, 641, 1282, 383, 60, "FFA544", 0.13 * v)
    for k in range(18):
        x = rng.uniform(-250, 155) + 0.72 * shift
        h = rng.uniform(90, 262)
        poly(
            c,
            [(x + 26, 1227), (x - 19, 1227), (x - h * 1.04, 1227 + h * 0.56)],
            "020615",
            0.27 * v,
        )
        _tree(c, x, 1227, h, "08132A")
    for j in range(34):
        x = rng.uniform(-350, 1460)
        y = rng.uniform(1273, 1590)
        poly(
            c,
            [(x, y), (x + 45, y - 9), (x + 94, y + 4), (x - 8, y + 6)],
            "5B7397",
            0.14,
        )


def market_lamp(x, t, shift):
    """World location of one filament and normalized radiant intensity."""
    intensity = 0.88 + 0.081 * sin(t * 2.2 + x) + 0.037 * sin(t * 3.31 + 0.12 * x)
    return x + 0.42 * shift, 618 + 52 * cos((x - 530) * 0.008), intensity


def _bulb(c, x, y, intensity):
    line(c, [(x - 7, y - 82), (x, y)], N, 4)
    _round(c, x - 13, y - 15, 26, 26, 5, "5F3F36")
    _pool(c, x, y + 62, 93, 144, "FF9046", 0.16 * intensity)
    glow(c, x, y + 18, 103, "FF9E27", 0.51 * intensity)
    dot(c, x, y + 18, 21, "FFBA50")
    dot(c, x, y + 17, 16, "FFEDAF", intensity)
    dot(c, x - 7, y + 12, 5, W, intensity)
    line(c, [(x - 7, y + 7), (x - 4, y + 16), (x + 4, y + 16), (x + 7, y + 7)], W, 3)


def _market(c, t, shift, light, far):
    _sky(c, "09172F", "0B3440", "0A2636", "072033", "081728")
    rng = Random(214)
    c.save()
    c.translate(*far)
    for j in range(18):
        x = -490 + j * 129 + 0.17 * shift
        h = rng.randint(165, 512)
        rect(c, x, 1160 - h, 125, h, "041422", 0.72)
        for k in range(5):
            for i in range(3):
                y = 1180 - h + k * 51
                rect(
                    c,
                    x + 14 + i * 35,
                    y,
                    18,
                    28,
                    "FFC97B" if rng.random() > 0.7 else "1C7D81",
                    0.32,
                )
    for i in range(45):
        x = rng.randrange(-360, 1400) + 0.16 * shift
        y = rng.randrange(750, 1140)
        col = rng.choice(["22EBD6", "FFAB47", "FF6750"])
        glow(c, x, y, 41, col, 0.23)
        dot(c, x, y, rng.uniform(4, 16), col, 0.24)
    c.restore()
    c.translate(0.42 * shift, 0)
    for x in (-80, 1085):
        _bar(c, x - 35, 200, 84, 1160)
        rect(c, x - 14, 605, 27, 511, "FF9A44")
        rect(c, x - 8, 613, 14, 480, "FFF4B2")
        for y in (710, 920, 1073):
            glow(c, x, y, 176, "FF7218", 0.33)
    # Cotton valance with gathered scallops, under-canopy lamps and a festoon.
    _wash(c, -550, -420, 2200, 963, "0A1C2C", "154154", "112438", "2B373F")
    for i in range(-6, 17):
        x = i * 102
        h = "F16740" if i % 2 else "FFCD86"
        poly(
            c,
            [
                (x, 512),
                (x + 103, 512),
                (x + 439 - i * 64, -330),
                (x + 404 - i * 64, -330),
            ],
            h,
            0.78,
        )
        rect(c, x, 511, 102, 48, h)
        _oval(c, x + 51, 558, 51, 38, h)
        _oval(c, x + 51, 557, 51, 32, "78352E", 0.21)
        rect(c, x + 2, 517, 6, 33, "692927", 0.36)
    _bar(c, -550, 482, 2200, 27)
    wire = [(x, 577 + 52 * cos((x - 530) * 0.008)) for x in range(-460, 1600, 23)]
    line(c, wire, N, 5)
    lamps = [market_lamp(x, t, shift) for x in range(-410, 1600, 155)]
    for wx, wy, power in lamps:
        _bulb(c, wx - 0.42 * shift, wy - 18, power)
    # Oiled hardwood, brass lip and recessed teal cabinet panels.
    _wash(c, -540, 1141, 2200, 152, "815042", "D39358", "99523B", "583229")
    for j in range(130):
        x = rng.randrange(-420, 1500)
        y = rng.randrange(1141, 1291)
        line(
            c,
            [(x, y), (x + rng.randint(14, 157), y + 2)],
            rng.choice(["FFDD83", "63352B"]),
            2,
            0.24,
        )
    for j in range(-6, 8):
        line(c, [(j * 211, 1142), (j * 268 - 153, 1293)], "6F362D", 3)
    _wash(c, -540, 1290, 2200, 56, "F8B669", "884638", "311F2B")
    # Warm pools and fine specular streaks use the very same filament as
    # the actor lighting. Low lamp positions reflect deeper into the countertop.
    for wx, wy, power in lamps:
        x = wx - 0.42 * shift
        y = 1211 + (wy - 618) * 0.29
        _pool(c, x, y, 130, 63, "FFDB79", 0.33 * power)
        _pool(c, x, y, 43, 52, "FFF5CE", 0.31 * power)
        for k in range(7):
            yy = y + (k - 3) * 10
            cx = x + 6 * sin(k * 13 + x)
            w = 17 + 11 * cos(k * 1.7 + x)
            line(
                c,
                [(cx - w, yy), (cx + w, yy)],
                "FFEAA9",
                2.6,
                power * (0.27 - 0.045 * abs(k - 3)),
            )
        _pool(c, x, 1293, 82, 6, "FFEDA7", 0.58 * power)
    _wash(c, -540, 1344, 2200, 1050, "0B2331", "124355", "06182B")
    for x in range(-420, 1550, 282):
        _round(c, x, 1370, 264, 540, 15, "295962")
        _round(c, x + 6, 1376, 252, 528, 13, "113943")
        _round(c, x + 87, 1411, 92, 16, 8, "96654F")


def back(c, place, t, shift, light, brake_at=5, far=(0, 0)):
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    if place == "tram":
        _tram(c, t, shift, light, brake_at, far)
    else:
        {"ridge": _ridge, "market": _market}[place](c, t, shift, light, far)
    c.restore()


def front(c, place, t, shift, light):
    c.save()
    c.translate(0.78 * shift, 0)
    if place == "tram":
        for x in (-40, 1081):
            _bar(c, x, 355, 40, 1350)
            _round(c, x - 6, 891, 52, 61, 12, "122339")
            _bar(c, x - 8, 909, 56, 15)
    elif place == "ridge":
        _tree(c, -53, 1480, 498, "050D21")
        _tree(c, 1163, 1450, 436, "050D21")
    elif place == "market":
        for x in (-58, 1139):
            for i in range(9):
                a = i * 2.4 + 0.05 * sin(t + i)
                c.save()
                c.translate(x, 1156)
                c.rotate(a)
                c.move_to(0, 0)
                c.curve_to(-45, -49, -13, -92, 4, -113)
                c.curve_to(34, -84, 31, -39, 0, 0)
                src(c, "13504C" if i % 2 else "0B323B")
                c.fill()
                line(c, [(0, 0), (5, -91)], "247167", 3)
                c.restore()
    c.restore()
