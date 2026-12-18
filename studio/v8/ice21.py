"""Blue-hour glacier valley with a faceted ice shelf and drifting snowfall."""

from math import sin, cos, tau
from random import Random
import cairocffi as ca
from ink import src, line, glow, poly, dot, rect
from sets14 import _wash, _pool


def _wall(c, rng, x, y, w, h):
    c.save()
    c.translate(x, y)
    c.scale(w / 120, h / 270)
    q = rng.randint(-23, 18)
    poly(
        c,
        [
            (0, 8),
            (-17, -149),
            (-11, -230),
            (26, -251),
            (38, -270 + q),
            (89, -263 + q),
            (119, -242),
            (147, -121),
            (144, 6),
        ],
        "1266A2",
    )
    poly(
        c,
        [(0, 0), (-17, -149), (-11, -230), (37, -218), (59, -145), (31, -49), (20, -8)],
        "278DC2",
    )
    poly(
        c,
        [
            (45, -30),
            (52, -186),
            (36, -236),
            (74, -230),
            (101, -192),
            (82, -143),
            (85, -90),
        ],
        "42C7EB",
    )
    poly(c, [(84, -69), (98, -230), (112, -232), (124, -144), (105, -157)], "0A487F")
    poly(
        c,
        [
            (-11, -230),
            (26, -251),
            (38, -270 + q),
            (89, -263 + q),
            (119, -242),
            (87, -239),
            (58, -221),
            (39, -227),
            (32, -207),
        ],
        "D4F7FF",
    )
    poly(c, [(32, -207), (51, -221), (54, -179), (45, -197), (41, -161)], "73ECFF")
    for j in range(4):
        u = rng.randint(2, 105)
        v = rng.randint(-208, -137)
        line(c, [(u, v), (u + 9, v + 33), (u + 6, v + 71)], "9AF7FF", 2, 0.61)
    c.restore()


def _flakes(c, t, level):
    rng = Random(407)
    rect(c, -2150, -800, 4300, 3200, "BBDDF5", 0.15 * level)
    for j in range(760):
        close = j % 3 == 0
        speed = rng.uniform(1.1, 2) if close else rng.uniform(0.45, 1.08)
        x = (rng.uniform(0, 3820) + t * 218 * speed) % 3820 - 1910 + 44 * sin(j + t * 2)
        y = (rng.uniform(0, 2010) + t * 311 * speed) % 2010 - 200
        r = speed * rng.uniform(1.65, 3.8)
        a = level * (0.8 + 0.17 * cos(j + t * 2))
        if close:
            line(
                c,
                [(x - 10 * speed, y - 12 * speed), (x, y)],
                "DCF4FF",
                r * 0.86,
                a * 0.54,
            )
        dot(c, x, y, r, "FCFFFF", a)
    for j in range(15):
        x = (j * 273 + 326 * t) % 3800 - 1900
        y = 1197 + 42 * sin(j * 45 + t * 2)
        _pool(c, x, y, 228, 54, "F5FFFF", 0.36 * level)


def back(c, t, level, far):
    c.save()
    c.new_path()
    c.set_line_join(ca.LINE_JOIN_ROUND)
    c.set_line_cap(ca.LINE_CAP_ROUND)
    level = max(0, min(1, level))
    _wash(
        c,
        -2400,
        -1200,
        5000,
        4100,
        "02091F",
        "081341",
        "132964",
        "216DA8",
        "9FF1FC",
        "4372A8",
        "123056",
        "061023",
        "020A17",
    )
    rng = Random(815)
    c.save()
    c.translate(*far)
    for i in range(175):
        dot(
            c,
            rng.uniform(-1720, 1700),
            rng.uniform(50, 880),
            rng.uniform(1, 2.6),
            "FFFFFF",
            0.5 + 0.4 * cos(i + t),
        )
    # Soft folded ribbons of polar light beyond the peaks.
    for i in range(6):
        y = 437 + 28 * i + 38 * sin(t * 0.54 + i * 0.29)
        c.move_to(-1460, y)
        c.curve_to(-240, y - 331, 129, y + 303, 514, y + 98)
        c.curve_to(681, y + 11, 926, y - 132, 1650, y + 71)
        c.set_line_width(34 - i * 3)
        src(c, "45FFD5", 0.05 + 0.05 * sin((i + 1) * 0.46))
        c.stroke()
    c.restore()
    glow(c, 780, 730, 251, "E8FAFF", 0.78)
    dot(c, 780, 730, 67, "DFFFFE")
    dot(c, 780, 730, 60, "FFFFFF")
    c.save()
    c.translate(*far)
    for i in range(-7, 8):
        x = i * 311 + 80
        y = rng.randint(638, 864) if abs(x - 780) > 226 else 882
        poly(
            c,
            [
                (x - 370, 1190),
                (x - 178, y + 199),
                (x - 127, y + 156),
                (x - 45, y + 41),
                (x, y),
                (x + 129, y + 166),
                (x + 364, 1190),
            ],
            "4973AD",
        )
        poly(
            c,
            [
                (x, y),
                (x + 129, y + 166),
                (x + 332, 1190),
                (x + 26, 1176),
                (x + 42, y + 148),
                (x + 6, y + 82),
            ],
            "254584",
        )
        poly(
            c,
            [
                (x - 127, y + 156),
                (x - 45, y + 41),
                (x, y),
                (x + 129, y + 166),
                (x + 37, y + 78),
                (x + 54, y + 156),
                (x, y + 64),
                (x - 8, y + 106),
                (x - 31, y + 88),
            ],
            "B2DEFD",
        )
    for j in range(-15, 17):
        x = j * 123
        h = rng.randrange(155, 240) + 110 * min(1, abs(x - 648) / 560)
        _wall(c, rng, x, 1164, 125, h)
    c.restore()
    _wash(c, -2020, 1105, 4040, 185, "183973", "186893", "57BBDE")
    for j in range(145):
        x = rng.uniform(-1390, 1380) + 11 * sin(t * 1.6 + j)
        y = rng.uniform(1108, 1216)
        rect(c, x, y, rng.uniform(16, 134), rng.uniform(1, 4), "BCF5FF", 0.44)
    _pool(c, 780, 1140, 142, 42, "D6FBFF", 0.48)
    _wash(c, -2020, 1227, 4040, 1800, "92E9FF", "3468A3", "142C63", "07102D")
    ridge = [(x, rng.uniform(1183, 1225)) for x in range(-2120, 2150, 122)]
    poly(c, ridge + [(2160, 1249), (-2160, 1249)], "A8EDFF")
    line(c, ridge, "EAFDFF", 7)
    for j in range(-6, 7):
        x = j * 316
        y = rng.uniform(1289, 1412)
        pts = [
            (x - 186, y + 21),
            (x - 59, y - 7),
            (x + 94, y + 11),
            (x + 164, y + 141),
            (x + 48, y + 196),
            (x - 218, y + 141),
        ]
        poly(c, pts, "68BADF")
        line(c, pts[:4], "BBF4FF", 5, 0.91)
        poly(
            c,
            [(x - 186, y + 22), (x - 91, y + 15), (x + 27, y + 83), (x - 106, y + 24)],
            "215386",
        )
        poly(
            c,
            [(x - 185, y + 27), (x - 97, y + 24), (x + 14, y + 85), (x - 108, y + 29)],
            "45F0FB",
        )
    if level:
        _flakes(c, t, level)
    c.restore()
