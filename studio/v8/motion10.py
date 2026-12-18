"""V10 camera cues. Render the vector art at lens resolution, never move the UI.
The four V9 presenter inserts own their entire frame and bypass these tracks.
"""

from math import cos, sin, log, exp, radians
from bisect import bisect_right
from functools import lru_cache
import cairocffi as ca
import world

WIPES = {4}
TRANSITIONS = [
    (1.60, "wish close-up"),
    (3.70, "back to cake"),
    (6, "match wick"),
    (10.10, "surprise close-up"),
    (12, "bank into cylinder"),
    (15, "crank to fuel gauge"),
    (18, "match gauge hubs"),
    (25, "vertical wipe down airway"),
    (32, "lung detail to vessel interior"),
    (39, "red cell to sun"),
    (45, "descending ray to glass"),
    (51, "water loupe to planet"),
    (54.70, "idea close-up"),
    (58, "return to cold wick"),
    (63, "match wick"),
    (67.933, "payoff close-up"),
]
# (absolute second, optical zoom, native focus x, y, bank in degrees)
# At normal size the native 700-unit field fits entirely. Close-ups use a
# feathered aperture within the art lane, avoiding rectangular cut edges.
MOVES = [
    [
        (0, 1.02, 350, 350, 0),
        (0.27, 1.04, 350, 350, 0),
        (1.24, 3.02, 350, 131, -3),
        (1.6, 3.12, 348, 131, -3),
        (3.7, 1.64, 349, 219, 0),
        (4.49, 0.97, 350, 350, 0),
        (5.23, 0.97, 350, 350, 0),
        (6, 1.11, 350, 318, 0),
    ],
    [
        (6, 1.11, 350, 318, 0),
        (6.99, 2.92, 350, 130, 0),
        (7.30, 2.92, 350, 130, 0),
        (8.60, 3.89, 350, 168, 0),
        (9.15, 3.76, 350, 161, 0),
        (10.1, 1.20, 350, 280, 0),
    ],
    [
        (12, 2.02, 358, 232, -11),
        (12.42, 1.86, 350, 239, -4),
        (13.3, 1.59, 350, 237, 0),
        (13.95, 1.01, 350, 350, 0),
        (14.38, 1.01, 350, 350, 0),
        (14.99, 2.29, 350, 535, 0),
        (15, 1.02, 350, 350, 0),
        (15.47, 0.97, 350, 350, 0),
        (17.47, 0.97, 350, 350, 0),
        (18, 1.39, 350, 359, 0),
    ],
    [
        (18, 1.39, 350, 359, 0),
        (18.51, 0.98, 350, 350, 0),
        (21.95, 0.98, 350, 350, 0),
        (22.4, 1.15, 350, 380, 0),
        (24.6, 1.15, 350, 380, 0),
        (25, 1.12, 350, 409, 0),
    ],
    [
        (25, 1.92, 350, 175, 0),
        (26.1, 1.69, 350, 207, 0),
        (27.92, 0.98, 350, 350, 0),
        (29.3, 0.98, 350, 350, 0),
        (30.74, 1.27, 395, 387, 0),
        (31.48, 1.4, 425, 415, 0),
        (32, 2.9, 527, 465, 4),
    ],
    [
        (32, 2.15, 322, 370, 8),
        (32.84, 0.98, 350, 350, 0),
        (35.3, 0.98, 350, 350, 0),
        (35.8, 1.28, 350, 350, 0),
        (36.55, 2.15, 350, 350, 0),
        (38.56, 2.24, 350, 350, 0),
        (39, 2.51, 350, 350, 0),
    ],
    [
        (39, 2.92, 135, 159, 0),
        (39.38, 2.65, 135, 159, 0),
        (40, 1.27, 280, 273, 0),
        (41.2, 1.17, 320, 320, 0),
        (41.71, 0.98, 350, 350, 0),
        (44.34, 0.98, 350, 350, 0),
        (45, 1.48, 399, 410, 0),
    ],
    [
        (45, 1.51, 247, 229, 0),
        (45.82, 0.99, 302, 350, 0),
        (46.10, 0.99, 302, 350, 0),
        (46.78, 1, 350, 350, 0),
        (47.9, 1, 350, 350, 0),
        (48.58, 1.69, 501, 359, 0),
        (50.75, 1.69, 513, 359, 0),
        (51, 1.69, 513, 359, 0),
    ],
    [
        (51, 1.01, 350, 350, 0),
        (51.8, 0.98, 350, 350, 0),
        (52.62, 0.98, 350, 350, 0),
        (54.12, 1.07, 350, 350, 0),
        (54.7, 1.12, 368, 354, 0),
    ],
    [
        (58, 0.99, 350, 350, 0),
        (59.6, 0.99, 350, 350, 0),
        (60.35, 4.05, 350, 183, 0),
        (61.97, 4.23, 350, 181, 0),
        (63, 1.61, 372, 239, 0),
    ],
    [
        (63, 1.61, 372, 239, 0),
        (63.48, 1.53, 439, 220, 0),
        (64.2, 1.94, 367, 183, 0),
        (64.77, 1.90, 350, 167, 0),
        (65.45, 1, 350, 350, 0),
        (66.55, 1, 350, 350, 0),
        (67.35, 1.62, 335, 196, 0),
        (67.933, 1.5, 354, 215, 0),
    ],
]
STARTS = (0, 6, 12, 18, 25, 32, 39, 45, 51, 58, 63)
LANE = {"short": (88, 581, 956, 1181), "long": (922, 154, 1842, 1018)}


def ramp(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def camera(i, t):
    now = STARTS[i] + t
    track = MOVES[i]
    j = bisect_right([k[0] for k in track], now)
    a = track[max(0, j - 1)]
    b = track[min(len(track) - 1, j)]
    k = ramp((now - a[0]) / (b[0] - a[0])) if a != b else 0
    z = a[1] * exp(log(b[1] / a[1]) * k)
    x, y, angle = [u + (v - u) * k for u, v in zip(a[2:], b[2:])]
    if i == 5 and t >= 3.3:
        # Match biology.blood's highlighted foreground cell, including the
        # second pulse. It must hold center while the vessel drifts past.
        p = ramp((t - 3.3) / 0.86)
        u = t * 63 + 19 + 11 * ramp((t - 3.8) / 0.41) - 325
        v = 22 - 0.11 * u + 15 * sin(t * 1.6)
        q = -0.48 + 0.024 * sin(t * 1.35)
        x += p * 0.94 * (u * cos(q) - v * sin(q))
        y += p * 0.94 * (u * sin(q) + v * cos(q))
    if i == 7:
        y += 9 * sin(2.3 * t) * ramp((t - 2.9) / 0.68)
    return z, x, y, radians(angle)


@lru_cache(2)
def matte(fmt):
    x, y, r, b = LANE[fmt]
    w, h = r - x, b - y
    s = ca.ImageSurface(ca.FORMAT_A8, w, h)
    c = ca.Context(s)
    for axis in range(2):
        g = ca.LinearGradient(0, 0, 0 if axis else w, h if axis else 0)
        for pos in (0, 0.025, 0.05, 0.075, 0.1, 0.9, 0.925, 0.95, 0.975, 1):
            g.add_color_stop_rgba(pos, 1, 1, 1, ramp(min(pos, 1 - pos) * 10))
        c.set_source(g)
        c.paint()
        c.set_operator(ca.OPERATOR_DEST_IN)
    return s


def layer(c, fmt, i, t, edit):
    short = fmt == "short"
    w, h = (1080, 1920) if short else (1920, 1080)
    x, y, r, b = LANE[fmt]
    cx, cy = (x + r) / 2, (y + b) / 2
    zoom, fx, fy, angle = camera(i, t)
    # Background motion is slower and shares the same optical axis. Leave
    # enough overscan at both axes, even in the deepest push toward the wick.
    far = 1.035 + 0.078 * (zoom - 1)
    c.save()
    c.translate(w / 2 + 0.045 * (350 - fx), h / 2 + 0.049 * (350 - fy))
    c.scale(far, far)
    c.translate(-w / 2, -h / 2)
    world.draw(c, i, t, w, h, int(cx), int(cy))
    c.restore()
    c.save()
    c.new_path()
    c.rectangle(x, y, r - x, b - y)
    c.clip()
    c.push_group()
    c.save()
    c.translate(cx, cy)
    c.rotate(angle)
    size = (568 if short else 801) * zoom / 700
    c.scale(size, size)
    c.translate(-fx, -fy)
    edit.subject(c, i, t)
    c.restore()
    c.pop_group_to_source()
    c.mask_surface(matte(fmt), x, y)
    c.restore()
    return {"art": [x, y, r, b]}
