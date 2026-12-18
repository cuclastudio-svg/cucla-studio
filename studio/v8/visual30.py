"""Draw a single actor's predicted and measured paths in the world plane."""

from ink import N, Y, C, W, R, line, dot, rect, poly, smooth, label
from math import pi, sin, cos


def flight(k, speed):
    return 302 + 195 * speed * k, 1268 - 464 * k * (1 - k)


def arrow(c, x, y, u, v, color):
    for col, w in [(N, 19), (color, 9)]:
        line(c, [(x, y), (u, v)], col, w)
        if x == u:
            line(c, [(u - 20, v - 24), (u, v), (u + 20, v - 24)], col, w)
        else:
            line(c, [(u - 24, v - 20), (u, v), (u - 24, v + 20)], col, w)


def pin(c, x, color):
    line(c, [(x, 1265), (x, 1309)], N, 9)
    poly(c, [(x - 21, 1292), (x + 21, 1292), (x, 1324)], N)
    poly(c, [(x - 14, 1296), (x + 14, 1296), (x, 1316)], color)
    line(c, [(x - 13, 1281), (x + 13, 1255)], N, 14)
    line(c, [(x - 13, 1281), (x + 13, 1255)], color, 7)
    line(c, [(x - 13, 1255), (x + 13, 1281)], N, 14)
    line(c, [(x - 13, 1255), (x + 13, 1281)], color, 7)


def draw(c, b, u):
    kind = b.get("diagram")
    if not kind:
        return
    d = (u - b["performance"]["hit"]) * b["performance"]["duration"]
    k = max(0, min(1, 1 + d / 0.64))
    if kind in ("arc", "start"):
        speed = b.get("trial_speed", 1)
        pin(c, 302, Y)
        if kind == "arc":
            for i in range(int(16 * k) + 1):
                x, y = flight(i / 16, speed)
                dot(c, x, y - 24, 9, N)
                dot(c, x, y - 24, 5, Y)
        if d >= 0 and b["move"] == "jump":
            x, y = flight(1, speed)
            pin(c, x, C)
            for j in range(7):
                v = j * pi / 7
                a = smooth(d / 0.32)
                dot(c, x + 120 * a * cos(v), y - 105 * a * sin(v), 8 * (1 - a), W)
        return
    # Inset on the open side. No second copy of the character.
    x = 119 if b["shot"] == "reverse" else 584
    y = 771
    rect(c, x, y, 318, 308, N, 0.91)
    rect(c, x, y, 318, 7, Y)
    q = smooth((u - 0.09) / 0.66)
    if kind == "vertical":
        for j in range(3):
            xx = x + 65 + j * 93
            dot(c, xx, y + 54, 13, W)
            arrow(c, xx, y + 83, xx, y + 130 + 110 * q, Y)
    elif kind == "horizontal":
        for j in range(3):
            yy = y + 67 + 84 * j
            arrow(c, x + 35, yy, x + 120 + 138 * q, yy, C)
    elif kind == "compare":
        for i, col in enumerate([Y, C]):
            yy = y + 95 + i * 115
            end = x + 38 + 118 * (i + 1) * q
            line(c, [(x + 38, yy), (end, yy)], col, 12)
            dot(c, end, yy, 14, W)
            label(c, str(i + 1) + "×", x + 32, yy - 35, 34, col, "black", 105)
    else:
        for j in range(9):
            t = j / 8
            xx = x + 39 + 238 * t
            yy = y + 244 - 540 * t * (1 - t)
            if t <= q:
                dot(c, xx, yy, 10 if j % 2 == 0 else 5, Y)
                if kind == "equal":
                    line(c, [(xx, yy + 15), (xx, y + 263)], C, 3, 0.64)
                    dot(c, xx, y + 270, 5, W)
        dot(c, x + 39 + 238 * q, y + 244 - 540 * q * (1 - q), 15, W)
