"""Three performances built with the V8.1 armature. Native stage 480 x 480."""

from math import sin, pi
from ink import *
import avatar as a, comedy as b
from comedy import hit, f


def clap(c, t):
    c.save()
    c.rotate(-0.09)
    a.path(c, "182846", [(-69, 2), (69, 2), (69, -82), (-69, -82)], 5)
    rect(c, -64, -55, 128, 3, W)
    rect(c, -64, -20, 128, 2, W)
    for x in (-28, 21):
        rect(c, x, -53, 2, 33, W)
    for x in (-58, -14, 36):
        line(c, [(x, -30), (x + 9, -45)], C, 3)
        line(c, [(x + 6, -30), (x + 15, -45)], C, 3)
    for j in range(2):
        c.save()
        c.translate(-66, -78 if j else -77)
        if j:
            c.rotate(-0.5 * (1 - f(t, 0.61, 0.80)) - 0.1 * hit(t, 0.864, 0.04))
            c.translate(0, -20)
        a.path(c, N, [(0, 0), (135, 0), (135, 20), (0, 20)], 3)
        for k in range(4):
            x = 5 + k * 31
            poly(c, [(x, 1), (x + 13, 1), (x + 24, 19), (x + 11, 19)], Y if j else W)
        c.restore()
    dot(c, -64, -77, 9, N)
    dot(c, -64, -77, 4, W)
    if 0.80 < t < 1.1:
        b.splats(c, 72, -85, 0.68)
    c.restore()


def radio(c, t):
    a.path(c, "0375B6", [(-44, 2), (44, 2), (44, -123), (-44, -123)], 5)
    rect(c, -37, -117, 74, 113, "163653")
    k = hit(t, 1.6, 0.084) + hit(t, 1.92, 0.091)
    for y, r in [(-93, 21), (-39, 32)]:
        for scale, col in [
            (1.08, N),
            (0.96, Y),
            (0.85, N),
            (0.71, "3D5269"),
            (0.49, "213049"),
            (0.33, C),
        ]:
            dot(c, 0, y, (r + 3 * k) * scale, col)
        dot(c, -4, y - 3, 2.5, W)
    for at in [1.6, 1.92]:
        q = (t - at) / 0.37
        if 0 <= q < 1:
            for j in range(3):
                c.arc(30, -60, 29 + 12 * j + 20 * q, -0.72, 0.72)
                src(c, Y if j == 1 else W, 1 - q * q)
                c.set_line_width(6)
                c.stroke()


def bath_toy(c, t):
    k = hit(t, 0.95, 0.07) + hit(t, 1.2, 0.079)
    c.save()
    c.translate(3, -40 + 10 * k)
    c.scale(1 + 0.14 * k, 1 - 0.26 * k)
    b.duck(c, 0, 0, 65)
    a.curve(c, [(-14, -7), (-15, -36, 12, -38, 16, -33)], "FFF28C", 4)
    c.restore()
    if 0.94 < t < 1.5:
        for j in range(3):
            c.save()
            c.translate(61, -62)
            c.rotate(0.46 * j - 0.56)
            line(c, [(7, 0), (23 + 10 * k, 0)], W, 5)
            c.restore()


def draw(c, mode, t):
    c.save()
    c.translate(34, 27)
    c.set_line_join(1)
    c.set_line_cap(1)
    buzz = hit(t, 1.6, 0.081) + hit(t, 1.92, 0.087)
    if mode == "radio":
        beat = t - 1.60
        peak = hit(t, 0.56, 0.13) + buzz * 0.61
        hand = (301 + 4 * buzz, 269 - 33 * f(t, 0.43, 0.69) - 13 * buzz)
        lean = 0.18 - 0.43 * f(t, 1.54, 1.72) + 0.2 * f(t, 2.18, 2.44)
        gaze = 36 - 39 * f(t, 2.04, 2.18)
        lid = 0.47 + 0.77 * f(t, 1.55, 1.68) - 0.59 * f(t, 2.31, 2.56)
    elif mode == "clap":
        beat = t - 0.80
        peak = hit(t, 0.82, 0.102)
        hand = (323, 266 - 15 * f(t, 0.21, 0.46) + 18 * peak)
        lean = -0.12 + 0.25 * peak + 0.19 * f(t, 1.39, 1.6)
        gaze = 30 - 33 * f(t, 1.2, 1.46)
        lid = 1 - 0.43 * f(t, 1.56, 1.78)
    elif mode == "duck":
        beat = t - 0.95
        peak = hit(t, 0.14, 0.15) + 0.62 * hit(t, 1.04, 0.12)
        hand = (317 - 9 * sin(t * 4), 310 - 121 * f(t, 0.41, 0.83) + 11 * peak)
        lean = -0.27 + 0.48 * f(t, 0.36, 0.64) - 0.32 * f(t, 1.47, 1.72)
        gaze = -17 + 52 * f(t, 0.32, 0.52) - 36 * f(t, 1.54, 1.71)
        lid = 1.29 - 0.46 * f(t, 0.45, 0.58) - 0.52 * f(t, 1.55, 1.7)
    else:
        raise ValueError(mode)
    left = (94 - 6 * peak, 270 + 3 * sin(3.7 * t) - 24 * peak)
    a.ribbon(c, t, peak)
    b.feet(c, t)
    a.torso(c)
    a.arm(c, (135, 223), (76, 235 - 9 * peak), left)
    a.arm(c, (211, 224), (268, 314 - 32 * peak - 33 * f(t, 0.35, 0.61)), hand)
    a.pants(c, left, (247, 291 - 5 * peak), peak, t)
    a.grip(c, left, 1)
    c.save()
    c.translate(47, 14 + 3 * sin(3 * t))
    a.head(
        c,
        t,
        beat,
        -8 * peak,
        lean,
        gaze,
        4,
        lid * (1 - 0.96 * hit(beat, -0.12, 0.04)),
        0.49,
    )
    c.restore()
    c.save()
    c.translate(*hand)
    {"radio": radio, "clap": clap, "duck": bath_toy}[mode](c, t)
    c.restore()
    a.grip(c, hand, -1, mode)
    if mode == "duck" and t > 1.59:
        for j in range(3):
            if t > 1.59 + j * 0.11:
                dot(c, 300 + j * 24, 72, 6, W)
    c.restore()
