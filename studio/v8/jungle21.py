"""Monsoon clearing. Camera drift moves the distant canopy only."""

from math import sin, cos, tau
from random import Random
import cairocffi as ca
from ink import src, rgb, poly, line, dot, glow, rect
from sets14 import _oval


def _frond(c, x, y, a, s, col, lit):
    # Segmented pinnae along a bowed midrib.
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    for j in range(10):
        u = j / 10
        xx = 11 + 16 * j
        yy = 56 * u * u - 40 * u
        length = 23 + 51 * sin(u * 3.1)
        for d in (-1, 1):
            poly(
                c,
                [
                    (xx, yy),
                    (xx + 12, yy),
                    (xx + length * 0.87, yy + d * length * 0.34 + 12 * u),
                    (xx + length, yy + d * length * 0.62 + 21 * u),
                    (xx + 18, yy + d * 15),
                ],
                lit if d < 0 else col,
            )
    line(c, [(0, 0), (48, -7), (91, -6), (138, 3), (189, 23)], col, 5)
    c.restore()


def _canopy(c, t, far):
    c.save()
    c.translate(*far)
    rng = Random(171)
    for j, (bark, leaf) in enumerate(
        [("3C9890", "62B997"), ("196B6A", "388E70"), ("0D5058", "166964")]
    ):
        for x in range(-1420, 1470, 138):
            x += rng.uniform(-68, 68)
            y = rng.uniform(538, 936) + j * 76
            if abs(770 - x) < 153:
                y += 355
            k = rng.uniform(-80, 80)
            poly(
                c,
                [(x - 22, 1185), (x + k - 9, y), (x + k + 11, y), (x + 23, 1195)],
                bark,
                0.84,
            )
            for m in range(5):
                _oval(
                    c,
                    x + k + rng.uniform(-97, 97),
                    y + rng.uniform(-27, 75),
                    rng.uniform(48, 117),
                    rng.uniform(33, 94),
                    leaf,
                    0.86,
                )
        for n in range(6):
            _oval(
                c,
                -1300 + 530 * n + 32 * sin(t * 0.27 + j),
                1030 - 80 * j,
                471,
                43,
                "AAFFE1",
                0.08,
            )
    c.restore()


def _falls(c, t, rain):
    # Light through the clearing strikes the waterfall lip.
    glow(c, 770, 790, 371, "F3FFAB", 0.82 - 0.38 * rain)
    for x in (614, 664, 701, 749, 808):
        x += 13 * sin(t * 0.58 + x)
        poly(
            c,
            [(x + 110, 385), (x + 168, 385), (x - 11, 1105), (x - 98, 1105)],
            "FFFABE",
            0.1 * (1 - rain),
        )
    poly(
        c,
        [
            (518, 1177),
            (568, 973),
            (642, 956),
            (705, 880),
            (846, 883),
            (901, 944),
            (1031, 962),
            (1151, 1177),
        ],
        "185057",
    )
    poly(
        c,
        [
            (621, 985),
            (669, 901),
            (701, 865),
            (851, 869),
            (889, 926),
            (906, 969),
            (837, 922),
            (710, 916),
        ],
        "378067",
    )
    poly(c, [(691, 892), (763, 875), (847, 888), (866, 1110), (652, 1110)], "36C6C3")
    for j in range(17):
        k = j / 16
        x = 694 + 150 * k
        a = (j * 0.377 + t * (0.94 + 0.14 * (j % 4))) % 1
        w = 2 + 4 * (j % 3) + 4 * rain
        line(
            c,
            [(x, 891), (x + (k - 0.5) * 16, 949), (x + (k - 0.5) * 57, 1101)],
            "A6FFF2",
            w,
            0.26,
        )
        v = 185 * a * a
        xx = x + (k - 0.5) * 0.3 * v
        line(
            c,
            [(xx, 888 + v), (xx + (k - 0.5) * 9, 901 + 1.11 * v)],
            "ECFFFF",
            w * 0.69,
            sin(a * tau * 0.5),
        )
        _oval(
            c,
            770 + 96 * sin(j * 11 + 2 * a),
            1095 - 24 * sin(j * 7 + t),
            38,
            16,
            "B9FFFC",
            0.32,
        )
    _oval(c, 770, 1115, 231, 33, "69DBD0", 0.59)


def _tree(c, x, s, t, rain):
    c.save()
    c.translate(x, 1163)
    c.scale(s, abs(s))
    poly(
        c,
        [
            (-270, 63),
            (-80, -59),
            (-40, -438),
            (-106, -1120),
            (58, -1234),
            (37, -727),
            (251, -915),
            (235, -832),
            (72, -646),
            (93, -413),
            (49, -102),
            (196, 21),
        ],
        "092D37",
    )
    poly(
        c,
        [
            (32, -634),
            (70, -653),
            (94, -408),
            (49, -104),
            (164, 4),
            (9, -72),
            (55, -418),
        ],
        "13534D",
    )
    line(c, [(46, -626), (81, -427), (42, -160)], "378165", 9)
    for j in range(5):
        xx = 54 + 59 * j
        end = 435 + 87 * sin(j * 5.1)
        q = sin(t * 1.45 + j) * (0.03 + 0.09 * rain)
        c.save()
        c.translate(xx, -1040)
        c.rotate(q)
        line(c, [(0, 0), (-16, 212), (7, end)], "0A3842", 6)
        for k in range(7):
            y = end - k * 37
            d = 1 if k % 2 else -1
            x0 = 7 - (23 * k * 37) / (end - 212)
            poly(
                c,
                [
                    (x0, y),
                    (x0 + d * 22, y - 4),
                    (x0 + d * 33, y + 29),
                    (x0 + d * 7, y + 19),
                ],
                "1A705A",
            )
        c.restore()
    for j in range(5):
        _frond(
            c,
            36,
            -618,
            j * 0.44 - 1.3 + 0.07 * rain * sin(2 * t + j),
            1.25,
            "094842",
            "248354",
        )
    c.restore()


def back(c, t, level, far):
    rain = max(0.0, min(1.0, level))
    c.save()
    c.new_path()
    c.set_line_cap(1)
    c.set_line_join(1)
    g = ca.LinearGradient(0, 176, 0, 1611)
    for p, col in [
        (0, "10435D"),
        (0.33, "68C4AA"),
        (0.44, "DAF399"),
        (0.69, "1B7D73"),
        (1, "071C34"),
    ]:
        g.add_color_stop_rgb(p, *rgb(col))
    c.set_source(g)
    c.paint()
    _canopy(c, t, far)
    _falls(c, t, rain)
    _tree(c, 27, 1, t, rain)
    _tree(c, 1082, -0.92, t, rain)
    _tree(c, -563, 1.16, t, rain)
    # Foliage overlaps the tops of the vines, even at low camera angles.
    for j in range(-9, 10):
        xx = j * 172
        _oval(c, xx, 75 + 38 * sin(j * 7.9), 213, 221 + 58 * cos(j * 6.2), "0A3841")
        _oval(c, xx + 13, 17, 172, 211 + 50 * sin(j * 17.3), "104F48")
    _oval(c, 527, 1182, 1709, 89, "24918A")
    rng = Random(351)
    for j in range(48):
        x = rng.uniform(-960, 1300) + 13 * sin(t * 1.8 + j)
        y = rng.uniform(1133, 1208)
        line(c, [(x, y), (x + 86, y)], "72EEE0", 2 + j % 4, 0.47)
    # Wet flagstone terrace and pools at the character's feet.
    poly(
        c,
        [
            (-1640, 1168),
            (11, 1147),
            (194, 1186),
            (659, 1177),
            (891, 1171),
            (1212, 1147),
            (1686, 1177),
            (1870, 2800),
            (-1800, 2800),
        ],
        "122F3C",
    )
    for j in range(-8, 9):
        x = 154 * j
        poly(
            c,
            [
                (x, 1189),
                (x + 105, 1189),
                (x + 141, 1201),
                (x + 173, 1276),
                (x + 126, 1294),
                (x - 25, 1288),
            ],
            "426F60",
        )
        line(c, [(x, 1190), (x + 107, 1190), (x + 140, 1202)], "A3BD67", 5)
        poly(c, [(x - 23, 1296), (x + 108, 1301), (x + 45, 1348), (x, 1341)], "235654")
    _oval(c, 543, 1241, 426, 31, "65DFDE", 0.14 + 0.22 * rain)
    for x, d in [(12, 1), (1076, -1), (-463, 1)]:
        for j in range(6):
            _frond(
                c,
                x,
                1286,
                -1.65 + d * (j * 0.38 - 0.26) + 0.09 * sin(2 * t + j) * rain,
                1.05 + 0.22 * cos(j * 9),
                "06373A",
                "129668",
            )
        for k in range(4):
            xx = x + d * (37 + k * 29)
            yy = 1216 - 39 * sin(k * 11)
            poly(
                c,
                [
                    (xx, yy),
                    (xx - 13, yy - 41),
                    (xx + 7, yy - 21),
                    (xx + 29, yy - 33),
                    (xx + 15, yy - 4),
                ],
                "FF774B",
            )
            dot(c, xx + 6, yy - 14, 6, "FFD24D")
    if rain:
        src(c, "10294F", 0.49 * rain)
        c.paint()
        for j in range(339):
            y = ((t * (897 + 97 * (j % 6)) + j * 337.98) % 2510) - 335
            x = rng.uniform(-997, 1566) + 0.19 * y
            length = 22 + rain * 35 + 5 * (j % 3)
            line(
                c,
                [(x, y), (x + 0.19 * length, y + length)],
                "B7EDFF",
                1.2 + j % 3,
                0.69 * rain,
            )
        for j in range(34):
            a = (t * 1.62 + j * 0.618) % 1
            xx = rng.uniform(-180, 1165)
            yy = rng.uniform(1144, 1299)
            c.save()
            c.translate(xx, yy)
            c.scale(1, 0.23)
            c.arc(0, 0, 2 + 35 * a, 0, tau)
            src(c, "B9F6FF", rain * (1 - a))
            c.set_line_width(3.4)
            c.stroke()
            c.restore()
    c.restore()
