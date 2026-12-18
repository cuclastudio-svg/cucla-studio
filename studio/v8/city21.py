"""Midnight rooftop. One electrical circuit drives the city, sign and reflections."""

from math import sin, cos, tau
from random import Random
import cairocffi as ca
from ink import src, poly, dot, line, rect, rgb, glow
from sets14 import _oval


def _skyline(c, t, power, far):
    c.save()
    c.translate(*far)
    rng = Random(769)
    for j in range(165):
        dot(
            c,
            rng.uniform(-1530, 1460),
            rng.uniform(-120, 863),
            1 + j % 3 * 0.49,
            "B9DAF1",
            0.62 + 0.21 * sin(j * 9 + t),
        )
    dot(c, 374, 485, 61, "B6D2FD")
    dot(c, 391, 465, 51, "1F295B")
    glow(c, 374, 485, 198, "6BAAFF", 0.27)
    for k, col in enumerate(("423773", "241F53", "111735")):
        stride = (103, 149, 179)[k]
        for j in range(-12, 11):
            x = j * stride + 53 * k
            y = rng.uniform(612, 913) + 83 * k
            if 440 < x < 891:
                y += 148
            w = stride + rng.randrange(-36, 22)
            rect(c, x, y, w, 1236 - y, col)
            rect(c, x + w * 0.78, y, w * 0.22, 1236 - y, "10122C", 0.48)
            rect(c, x + 14, y - 29, w * 0.40, 28, col)
            if j % 3 == 0:
                line(c, [(x + 26, y - 25), (x + 26, y - 128)], col, 6)
                dot(c, x + 26, y - 128, 5, "FF5375", power)
            accent = ("7AEBFF", "FF598D", "FFC97A")[(k + j) % 3]
            line(
                c, [(x + 2, y + 6), (x + w * 0.74, y + 6)], accent, 3 + k, power * 0.81
            )
            if j % 2:
                line(
                    c,
                    [(x + w * 0.78, y + 7), (x + w * 0.78, 1155)],
                    accent,
                    3 + k,
                    power * 0.58,
                )
            # Broken strips suggest occupied floors without flashing windows.
            for row, yy in enumerate(range(round(y + 25), 1172, 25 + 4 * k)):
                r = rng.random()
                if r < 0.26:
                    continue
                width = (0.16 + 0.52 * r) * w
                rect(c, x + 10, yy, width, 7 + k, "6576A9", 0.15)
                rect(c, x + 10, yy, width, 7 + k, accent, (0.27 + 0.46 * r) * power)
                if row % 2 == 0:
                    rect(c, x + 10 + width * 0.6, yy, 6, 7 + k, col)
    c.restore()


def _traffic(c, t, power):
    # Elevated viaduct with two moving lanes and slot reflections.
    rect(c, -1590, 1049, 3430, 102, "141934")
    for j in range(-9, 11):
        x = j * 203
        poly(c, [(x, 1077), (x + 60, 1126), (x + 157, 1077)], "38456A")
    for lane, col in enumerate(("FF4486", "51CDFF")):
        y = 1031 + lane * 31
        line(c, [(-1710, y + 12), (1647, y + 12)], "455278", 6)
        for k in range(7):
            x = ((t * (356 + 87 * lane) + k * 558 + 37 * sin(k * 7)) % 3910) - 1900
            if lane:
                x = 220 - x
            rect(c, x, y - 11, 81, 21, "111326")
            rect(c, x + 11, y - 19, 45, 9, "23375C")
            line(
                c,
                [(x - 58 + 164 * lane, y), (x + 56 - 32 * lane, y)],
                col,
                6,
                0.66 * power,
            )
            dot(c, x + 75 - 70 * lane, y, 5, "FFFFD0", 0.95 * power)
    line(c, [(-1430, 1096), (1660, 1096)], "FF538F", 6, 0.68 * power)


def _sign(c, t, power):
    c.save()
    c.translate(770, 790)
    for x in (-74, 74):
        rect(c, x - 10, 76, 20, 303, "0B102A")
        rect(c, x - 8, 81, 4, 299, "395077")
    for y in (144, 242):
        line(c, [(-70, y), (68, y + 88)], "11162E", 12)
        line(c, [(69, y), (-69, y + 88)], "182748", 11)
    glow(c, 0, 0, 404, "14DFFE", 0.43 * power)
    dot(c, 0, 0, 151, "0A1231")
    dot(c, 0, 0, 141, "293F70")
    dot(c, 0, 0, 134, "091832")
    for i in range(32):
        angle = tau * i / 32
        dot(c, 126 * cos(angle), 126 * sin(angle), 3.5, "FF578F", 0.16 + 0.84 * power)
    for r, w, alpha in [(143, 23, 0.15), (143, 8, 0.76), (143, 3, 1)]:
        c.new_path()
        c.arc(0, 0, r, 0, tau)
        src(c, "FF507E" if w != 3 else "FFE8F5", alpha * power)
        c.set_line_width(w)
        c.stroke()
    shape = [(9, -96), (-66, 10), (-12, 10), (-35, 97), (71, -26), (12, -26), (52, -96)]
    poly(c, shape, "1D3750")
    glow(c, 0, 0, 165, "00D8FF", power * 0.53)
    line(c, shape + [shape[0]], "41ECFF", 16, power * 0.6)
    poly(c, shape, "3BFCFF", power)
    line(c, shape + [shape[0]], "E4FFFF", 5, power)
    if power:
        dot(c, -98, -103, 6.5, "FFE2FE", power)
        glow(c, -98, -103, 48, "FF66AA", 0.82 * power)
    c.restore()


def _street(c, t, power):
    g = ca.LinearGradient(0, 1145, 0, 1549)
    for p, col in ((0, "354769"), (0.33, "182B4A"), (0.67, "111832"), (1, "060C21")):
        g.add_color_stop_rgb(p, *rgb(col))
    c.set_source(g)
    c.rectangle(-1800, 1142, 3850, 1800)
    c.fill()
    for x in range(-1650, 1740, 145):
        line(c, [(x, 1144), (x + (x - 540) * 2, 1875)], "080D21", 5)
    for y in (1158, 1198, 1258, 1348, 1480):
        line(c, [(-1580, y), (1630, y)], "090F24", 5)
        line(c, [(-1580, y + 3), (1630, y + 3)], "557195", 2, 0.45)
    if power:
        rng = Random(116)
        for x, col, w in (
            (72, "FF508D", 88),
            (263, "536AFF", 46),
            (769, "27EDFF", 131),
            (936, "FF408A", 80),
        ):
            _oval(c, x, 1250, w, 166, col, 0.041 * power)
            for j in range(64):
                y = rng.uniform(1152, 1477)
                xx = (
                    x
                    + (0.00043 * (x - 540)) * (y - 1142)
                    + rng.uniform(-w * 0.78, w * 0.78)
                )
                length = rng.uniform(4, w * 0.83)
                line(
                    c,
                    [(xx - length * 0.53, y), (xx + length * 0.47, y)],
                    col,
                    rng.uniform(2, 6),
                    power * (0.24 + 0.17 * sin(j + t * 2)),
                )
    for x in (-18, 1130, -478):
        rect(c, x - 16, 482, 32, 674, "0C1026")
        rect(c, x - 7, 482, 6, 650, "323A68")
        line(c, [(x, 688), (x, 525), (x - 36, 485)], "0C1026", 22)
        for y in (574, 628, 1105):
            rect(c, x - 31, y, 64, 24, "151831")
            rect(c, x - 29, y + 4, 60, 7, "EA437E", power)
    for j in range(3):
        c.move_to(-18, 530 + j * 21)
        c.curve_to(339, 604 + j * 24, 752, 616 + j * 28, 1130, 487 + j * 39)
        c.set_line_width(4 + j)
        src(c, "090D22")
        c.stroke()


def back(c, t, level, far):
    power = max(0.0, min(1.0, level))
    c.save()
    c.new_path()
    c.set_line_cap(1)
    c.set_line_join(1)
    g = ca.LinearGradient(0, 153, 0, 1156)
    for p, col in ((0, "070D23"), (0.50, "1E285A"), (0.82, "683D88"), (1, "D47791")):
        g.add_color_stop_rgb(p, *rgb(col))
    c.set_source(g)
    c.paint()
    _skyline(c, t, power, far)
    _traffic(c, t, power)
    _sign(c, t, power)
    _street(c, t, power)
    c.restore()
