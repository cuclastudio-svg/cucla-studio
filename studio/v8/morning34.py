"""Morning boulevard. All coordinates in the portrait stage, ground at y=1280."""

import cairocffi as ca
from ink import rect, line, poly, dot, glow, label, mask, rgb, W, N, Y, smooth
from dino33 import oval
from math import sin


def gradient(c, y, h, a, b):
    g = ca.LinearGradient(0, y, 0, y + h)
    for k, col in enumerate((a, b)):
        g.add_color_stop_rgb(k, *rgb(col))
    c.set_source(g)
    c.rectangle(-1200, y, 3600, h)
    c.fill()


def tree(c, x, y, k):
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    oval(c, 19, 0, 75, 7, "284E67", 0.33)
    line(c, [(0, 0), (0, -128)], "574430", 13)
    for i in [-1, 1]:
        line(c, [(0, -43), (i * 48, -104)], "574430", 8)
    for dx, dy, r in [(-39, -106, 49), (39, -111, 47), (0, -149, 58)]:
        dot(c, dx, dy, r, "137567")
        dot(c, dx - 4, dy - 13, r * 0.91, "34B766")
        dot(c, dx - 14, dy - 27, r * 0.66, "8AD652")
    c.restore()


def office(c):
    rect(c, 53, 722, 284, 250, "225673")
    rect(c, 63, 732, 251, 220, "A2E7F4")
    for j in range(4):
        for i in range(5):
            rect(c, 71 + i * 48, 742 + 46 * j, 41, 39, "3A9DCA" if i != 2 else "5CBFDF")
    for j in range(4):
        rect(c, 50, 782 + j * 46, 274, 7, "EAFFFF")
    rect(c, 42, 702, 294, 20, "F6FEFF")
    rect(c, 55, 828, 275, 68, N)
    rect(c, 55, 828, 275, 6, Y)
    label(c, "CÔNG TY", 192, 863, 37, W, "black", 252, "m")
    rect(c, 146, 901, 90, 72, N)
    for x in [153, 193]:
        rect(c, x, 909, 35, 63, "4BA4C5")
    rect(c, 121, 968, 141, 8, "F5FCFC")


def commuter(c, x, y, h, coat):
    c.save()
    c.translate(x, y)
    c.scale(h / 100, h / 100)
    oval(c, 6, 0, 21, 3, N, 0.3)
    for i in (-1, 1):
        line(c, [(i * 6, -43), (i * 9, -3), (i * 9 + 5, -3)], N, 8)
        line(c, [(i * 11, -68), (i * 15, -43)], coat, 7)
    rect(c, -12, -76, 24, 39, coat)
    dot(c, 0, -87, 12, "F6AC73")
    dot(c, -2, -92, 11, N)
    rect(c, 8, -44, 21, 17, N)
    c.restore()


def back(c, t, forest, shift):
    gradient(c, -200, 1150, "169FF5", "BDF5FF")
    c.save()
    c.translate(shift, 0)
    glow(c, 884, 478, 196, "FFFDC8", 0.75)
    dot(c, 884, 478, 61, "FFF9D7")
    for x, y, k in [
        (34, 488, 1.1),
        (685, 630, 0.64),
        (930, 288, 0.8),
        (311, 631, 0.45),
    ]:
        x += 28 * sin(0.12 * t + x)
        for a, b, r in [(0, 0, 97), (82, -28, 78), (147, -7, 64), (213, 2, 43)]:
            oval(c, x + a * k, y + b * k, r * k, r * 0.55 * k, W, 0.9)
    for x in range(-900, 1240, 77):
        top = 877 - ((x * 31) % 203)
        rect(c, x, top, 69, 960 - top, "80C9DE")
        rect(c, x + 48, top, 21, 960 - top, "65B2D1")
        for j in range(4):
            rect(c, x + 5, top + 14 + 23 * j, 36, 8, "A9E4ED")
    c.restore()
    rect(c, -1100, 941, 3500, 60, "D6E1D9")
    for x in range(-970, 1190, 78):
        tree(c, x, 951, 0.52 + 0.17 * sin(x))
    if not forest:
        office(c)
    else:
        for x in range(-105, 1300, 123):
            tree(c, x, 964, 1.3 + 0.62 * sin(x))
    for x in [-13, 412, 993, 1090]:
        tree(c, x, 979, 1.06 if not forest else 2)
    rect(c, -1100, 986, 3300, 14, "537081")
    gradient(c, 1000, 220, "819EB0", "50637B")
    for x in range(-900, 1340, 174):
        rect(c, x, 1090, 92, 6, "FFE384")

    def road(y):
        p = (y - 1000) / 220
        return 114 - 85 * p, 315 + 466 * p

    for i in range(7):
        y = 1005 + 15 * i + 2.8 * i * i
        a, b = road(y)
        d, e = road(y + 9 + 2.5 * i)
        poly(c, [(a, y), (b, y), (e, y + 9 + 2.5 * i), (d, y + 9 + 2.5 * i)], "EDF5F4")
    rect(c, -1100, 1214, 3300, 16, "F5F7E6")
    gradient(c, 1230, 910, "D1DFDE", "8FA9C2")
    for i in range(-9, 11):
        line(c, [(i * 147, 1231), (i * 410 - 461, 2100)], "8BA1B0", 3)
    for y in [1299, 1415, 1590, 1848]:
        rect(c, -1100, y, 3300, 4, "849DAA")
    for x, y in [(26, 1230), (992, 1230)]:
        rect(c, x - 9, y - 115, 18, 115, N)
        rect(c, x - 9, y - 96, 18, 20, Y)
    if not forest:
        commuter(c, 103, 986, 75, "D15132")
        commuter(c, 313, 986, 79, "264999")
        rect(c, 43, 928, 9, 172, N)
        rect(c, 26, 855, 42, 85, N)
        dot(c, 47, 876, 13, "FF453A")
        dot(c, 47, 916, 13, "41696B")
    for x in [-64, 1140]:
        for i in range(10):
            dot(
                c,
                x + 84 * sin(i * 5),
                1740 + 41 * i,
                114,
                "147A62" if i % 2 else "36A965",
            )

    # Foreground planting strip and guard rail behind the phone controls.
    for x in range(-125, 1320, 140):
        y = 1702 - 0.00057 * (x - 540) ** 2
        for i in range(4):
            dot(c, x + 32 * i, y + 26 * sin(x + i), 75, "39996C" if i % 2 else "72C957")
    for x in range(-164, 1400, 190):
        rect(c, x, 1662, 22, 394, "22526A")
        rect(c, x, 1662, 7, 394, "5196A5")
    rect(c, -400, 1673, 2000, 28, "17415D")
    rect(c, -400, 1673, 2000, 9, "68B4C6")
    for x in range(-95, 1310, 61):
        dot(c, x, 1880 + 45 * sin(x), 103, "146B61")
        dot(c, x - 14, 1852 + 45 * sin(x), 66, "238B64")


def titles(c, b, index, n, u):
    import wordmark

    wordmark.draw(c, 626, 137, 304, dark=True)
    rect(c, 90, 147, 66, 50, Y)
    boxes = [label(c, f"{index+1:02}", 123, 172, 30, N, "black", 57, "m")]
    for i in range(n):
        rect(c, 175 + i * 30, 167, 23, 10, Y if i <= index else "226A99")
    first, second = b["copy"]
    boxes.append(label(c, first, 513, 282, 68, N, "black", 804, "m"))
    _, w, h, _ = mask(second, 73, "black", 780)
    rect(c, 499 - w / 2, 391 - h / 2, w + 40, h + 27, N)
    rect(c, 493 - w / 2, 385 - h / 2, w + 40, h + 27, Y)
    boxes.append(label(c, second, 513, 398, 73, N, "black", 780, "m"))
    _, w, h, _ = mask(b["caption"], 54, "inter", 810)
    rect(c, 513 - w / 2 - 22, 1425 - h / 2 - 17, w + 44, h + 34, N, 0.94)
    boxes.append(label(c, b["caption"], 513, 1425, 54, W, "inter", 810, "m"))
    if any(x < 65 or y < 125 or r > 954 or d > 1525 for x, y, r, d in boxes):
        raise ValueError("Unsafe morning type")
    return boxes
