"""Overhead map. Both street crossings and the bridge share one trail."""

from math import sin, pi
from ink import N, W, C, Y, dot, line, rect, poly, smooth, label, glow


def grove(c, y):
    for j in range(2):
        for i in range(7):
            x = 51 + i * 65 + 8 * j
            yy = y + 32 * j + 9 * sin(i * 3.6)
            r = 35 + 6 * sin(i * 9 + j)
            dot(c, x, yy + 6, r + 3, "092433")
            dot(c, x, yy, r, ("127F6D", "199865", "1A986F")[(i + j) % 3])
            dot(c, x - 6, yy - 10, 0.64 * r, "59DC89")
            line(c, [(x + 3, yy + 16), (x - 4, yy - 6), (x + 6, yy - 19)], "13564D", 5)


def town(c, show_label):
    for y in (192, 394):
        rect(c, 0, y - 22, 492, 44, "172E4A")
        for x in range(9, 490, 38):
            rect(c, x, y - 2, 20, 4, "7994B9")
    for x in (30, 342):
        rect(c, x, 233, 120, 122, N)
        rect(c, x, 233, 120, 114, "56799F")
        rect(c, x + 8, 241, 104, 66, "9AC3DB")
        for i in range(4):
            rect(c, x + 13 + i * 25, 320, 18, 12, Y if i % 3 else C)
        if show_label:
            label(c, "CTY", x + 60, 274, 34, N, "black", 90, "m")


def bridge(c, k, t):
    c.save()
    c.rectangle(33, 213, 426 * k, 153)
    c.clip()
    pts = [(35 + i * 21, 319 - 54 * sin(pi * i / 20)) for i in range(21)]
    for dy, w, color in (
        (19, 66, N),
        (11, 58, "007696"),
        (0, 62, N),
        (0, 51, C),
        (0, 32, "185176"),
    ):
        line(c, [(x, y + dy) for x, y in pts], color, w)
    for i in range(6):
        q = (i / 6 + t * 0.15) % 1
        x = 35 + 420 * q
        y = 319 - 54 * sin(pi * q)
        line(c, [(x - 6, y - 8), (x + 4, y), (x - 6, y + 8)], W, 6)
    c.restore()


def draw(c, b, u, t):
    scene = int(b["beat_id"][1:])
    if not 9 <= scene <= 12:
        return
    c.save()
    c.translate(482, 632)
    c.set_line_join(1)
    c.set_line_cap(1)
    c.push_group()
    rect(c, 8, 9, 492, 590, N, 0.78)
    rect(c, 0, 0, 492, 590, N)
    c.save()
    c.rectangle(8, 8, 476, 574)
    c.clip()
    rect(c, 8, 8, 476, 574, "103F49")
    for i in range(0, 590, 40):
        line(c, [(i, 0), (i, 590)], C, 2, 0.13)
        line(c, [(0, i), (492, i)], C, 2, 0.13)
    grove(c, 65)
    grove(c, 491)
    city = (
        1 - smooth((u - 0.33) / 0.4)
        if scene == 10
        else smooth(u / 0.19) if scene == 11 else 1
    )
    c.push_group()
    town(c, scene <= 10)
    c.pop_group_to_source()
    c.paint_with_alpha(city)
    amount = smooth(u / 0.72) if scene == 9 else 1
    c.save()
    c.rectangle(170, 0, 152, 86 + 418 * amount)
    c.clip()
    line(c, [(246, 74), (246, 512)], N, 60)
    line(c, [(246, 74), (246, 512)], Y, 49)
    for j in range(12):
        y = (j * 42 + t * 54) % 504 + 43
        x = 246 + 6 * (-1) ** j
        dot(c, x, y, 7, N)
        for dx in (-7, 0, 7):
            dot(c, x + dx, y + 10 - abs(dx) * 0.35, 3, N)
    c.restore()
    if scene <= 10:
        for i, y in enumerate((192, 394)):
            a = smooth((u - 0.3 - 0.33 * i) / 0.12) if scene == 9 else city
            if a <= 0:
                continue
            c.save()
            c.translate(246, y)
            c.scale(a, a)
            glow(c, 0, 0, 72, "FF4646", 0.85)
            dot(c, 0, 0, 34, N)
            dot(c, 0, 0, 28, "FF5054")
            line(c, [(-11, -11), (11, 11)], W, 7)
            line(c, [(11, -11), (-11, 11)], W, 7)
            label(c, "CỔNG " + str(i + 1), -43, 0, 30, W, "black", 141, "r", 3)
            c.restore()
    else:
        bridge(c, smooth((u - 0.16) / 0.52) if scene == 11 else 1, t)
    c.restore()
    for y, text in ((63, "RỪNG A"), (526, "RỪNG B")):
        rect(c, 132, y - 27, 228, 54, N)
        label(c, text, 246, y, 35, W, "black", 211, "m")
    if scene >= 11:
        rect(c, 119, 368, 254, 52, N)
        label(c, "CẦU DỰ KIẾN", 246, 394, 31, C, "black", 227, "m")
    c.pop_group_to_source()
    alpha = (
        smooth(u / 0.10)
        if scene == 9
        else 1 - smooth((u - 0.68) / 0.3) if scene == 12 else 1
    )
    c.paint_with_alpha(alpha)
    c.restore()
