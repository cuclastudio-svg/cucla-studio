"""World weather and rig-local precipitation. All motion follows episode time."""

from math import sin, cos, tau, atan2, pi
from random import Random
import cairocffi as ca
from ink import W, src, rect, dot, poly, glow, line, smooth


def _state(b):
    e = b.get("experience") or {}
    return e.get("weather", "clear"), e.get("intensity", 0), e.get("wetness", 0)


def _spark(c, x, y, s, a):
    if s <= 0 or a <= 0:
        return
    for r, w in [(s, 0.17 * s), (0.72 * s, 0.105 * s)]:
        poly(
            c,
            [
                (x, y - r),
                (x + w, y - w),
                (x + 0.8 * r, y),
                (x + w, y + w),
                (x, y + r),
                (x - w, y + w),
                (x - 0.8 * r, y),
                (x - w, y - w),
            ],
            W,
            a,
        )


def _water(c, t, wet, rain):
    rng = Random(173)
    for i, (x, y, w) in enumerate(
        (
            (211, 1292, 207),
            (696, 1288, 210),
            (862, 1350, 155),
            (47, 1420, 298),
            (468, 1465, 186),
            (1370, 1302, 408),
            (-278, 1345, 322),
            (1782, 1378, 329),
        )
    ):
        c.save()
        c.translate(x, y)
        c.scale(0.38 + 0.62 * wet, 0.16 * (0.38 + 0.62 * wet))
        c.move_to(-w, 0)
        c.curve_to(-w * 0.91, -w * 0.58, w * 0.02, -w * 0.28, w * 0.52, -w * 0.46)
        c.curve_to(w * 0.97, -w * 0.6, w * 1.17, w * 0.23, w * 0.68, w * 0.25)
        c.curve_to(w * 0.32, w * 0.18, -w * 0.53, w * 0.78, -w, 0)
        c.close_path()
        src(c, "416B91", 0.53 * wet)
        c.fill_preserve()
        c.clip()
        for j in range(13):
            xx = rng.uniform(-w, w)
            yy = rng.uniform(-0.46, 0.39) * w
            rect(
                c,
                xx,
                yy,
                w * rng.uniform(0.1, 0.4),
                rng.uniform(3, 13),
                "9EDFFF",
                0.25 * wet,
            )
        for j in range(6):
            f = (t * (1.17 + 0.16 * j) + i * 0.76 + j * 0.36) % 1
            xx = rng.uniform(-0.72, 0.67) * w
            yy = rng.uniform(-0.22, 0.19) * w
            c.arc(xx, yy, 4 + 37 * f, 0, tau)
            src(c, "C8F3FF", 0.89 * (1 - f) * rain)
            c.set_line_width(3.4)
            c.stroke()
        c.restore()
        if rain:
            for k in range(4):
                xx = x + w * (k - 1.52) * 0.34
                v = (t * 1.83 + k * 0.3 + i * 0.27) % 1
                for side in (-1, 1):
                    dot(
                        c,
                        xx + side * 11 * v,
                        y - 8 - 39 * v * (1 - v),
                        2.7,
                        "B5F2FF",
                        rain * (1 - v),
                    )


def _storm(c, t, rain):
    rect(c, -1350, -500, 4500, 3100, "0A2345", 0.47 * rain)
    # Two depth planes. Slanted drops enter and leave outside the camera.
    rng = Random(715)
    for plane, count in enumerate((350, 164)):
        for j in range(count):
            speed = rng.uniform(820, 1330) * (1 + 0.46 * plane)
            y = ((rng.random() * 2580 + t * speed) % 2580) - 270
            x = rng.uniform(-1110, 3190) - 0.24 * y - 32 * sin(t * 1.63)
            length = rng.uniform(17, 46) * (1 + 0.52 * plane)
            strength = (0.28 + 0.37 * plane) * rain
            line(
                c,
                [(x, y), (x - length * 0.24, y + length)],
                "BEEDFF",
                1.8 + 1.1 * plane,
                strength,
            )
            if plane:
                dot(c, x - length * 0.24, y + length, 1.8, W, 0.88 * rain)


def _heat(c, t, heat):
    x, y = 634, 770
    glow(c, x, y, 358, "FF8236", 0.69 * heat)
    glow(c, x, y, 166, "FFD52D", 0.88 * heat)
    for j in range(12):
        a = j * tau / 12 + 0.12 * t
        reach = 119 + 10 * sin(3 * t + 2 * j)
        line(
            c,
            [
                (x + 86 * cos(a), y + 86 * sin(a)),
                (x + reach * cos(a), y + reach * sin(a)),
            ],
            "FFF189",
            7.5,
            heat,
        )
    dot(c, x, y, 72, "FF9B20", heat)
    dot(c, x - 2, y - 3, 68, "FFDD35", heat)
    dot(c, x - 5, y - 9, 56, "FFFBC1", 0.99 * heat)
    _spark(c, x + 43, y - 45, 16 + 14 * sin(t * 3.6) ** 4, heat)
    for j in range(8):
        f = (t * 0.54 + j * 0.387) % 1
        xx = 53 + j * 146 + 12 * sin(t * 2 + j)
        yy = 1250 - 98 * f
        c.move_to(xx, yy)
        c.curve_to(xx - 32, yy - 21, xx + 29, yy - 42, xx, yy - 72)
        src(c, "FFDE91", 0.72 * heat * sin(f * pi))
        c.set_line_width(5)
        c.stroke()


def back(c, b, t, u):
    weather, power, wet = _state(b)
    rain = power if weather == "rain" else 0
    c.save()
    c.new_path()
    c.set_line_cap(ca.LINE_CAP_ROUND)
    if rain:
        _storm(c, t, rain)
    if wet:
        _water(c, t, wet, rain)
    if weather == "heat" and power:
        _heat(c, t, power)
    c.restore()


def _drop(c, x, y, r, stretch, power):
    if power < 0.01 or r < 0.15:
        return
    c.save()
    c.translate(x, y)
    c.scale(r, r)
    c.move_to(0, -stretch)
    c.curve_to(0.42, -0.91, 1, -0.63, 1, 0.04)
    c.curve_to(1, 1.37, -1, 1.37, -1, 0.04)
    c.curve_to(-1, -0.63, -0.46, -0.94, 0, -stretch)
    src(c, "57D5FF", 0.91 * power)
    c.fill_preserve()
    src(c, "06406D", power)
    c.set_line_width(0.32)
    c.stroke()
    dot(c, -0.31, -0.2, 0.35, W, power)
    c.restore()


def touch(actor, b, t, u):
    weather, power, wet = _state(b)
    heat = power if weather == "heat" else 0
    rain = power if weather == "rain" else 0
    if not (rain or heat or wet):
        return
    layer = actor.layer
    pen = ca.Context(layer)
    pen.set_operator(ca.OPERATOR_ATOP)
    # Exclude the eye and grip even when the head dips across the belt.
    for name, (x, y, r) in actor.anchors.items():
        pen.rectangle(0, 0, layer.get_width(), layer.get_height())
        pen.new_sub_path()
        pen.arc_negative(x, y, r * (1.45 if name == "grip" else 1.26) + 3, tau, 0)
        pen.clip()
    water = max(wet, 0.79 * rain)
    pen.set_line_cap(ca.LINE_CAP_ROUND)
    for j, m in enumerate(actor.glass):
        pen.save()
        pen.set_matrix(m)
        if water:
            for k, xx in enumerate((-18, -7, 13, 20)):
                v = (t * (0.65 + 0.1 * k) + j * 0.67 + 0.38 * k) % 1
                size = 2.4 + 0.69 * (k % 3)
                _drop(
                    pen,
                    xx,
                    -11 + (12 + 9 * rain) * v,
                    size,
                    1.5 + 0.78 * v,
                    water * min(1, v * 8, 7 * (1 - v)),
                )
            _drop(pen, -16 if j == 0 else 13, 24 + 3 * sin(6 * t + j), 3.5, 1.92, water)
        if heat:
            _spark(pen, 20 - 8 * j, -10, 6 + 9 * sin(t * 3 + j) ** 6, heat)
            if j == 0:
                # Temple is on the left-hand side, clear of the central eye.
                f = (t * 0.84) % 1
                _drop(
                    pen,
                    -44 + 4 * sin(f * pi),
                    47 + 36 * f,
                    8.7,
                    1.9,
                    heat * min(1, 6 * f, 6 * (1 - f)),
                )
        pen.restore()
    if not water:
        return
    # Follow the sole plane to stay on the two cloth folds through leans.
    (lx, ly), (rx, ry) = actor.soles
    x, y, h = actor.feet
    pen.translate(x - actor.xy[0], y - actor.xy[1])
    pen.rotate(atan2(ry - ly, rx - lx))
    pen.scale(h / 380, h / 380)
    for side in (-1, 1):
        mid = side * 51
        glow(pen, mid, -58, 48, "133A64", 0.28 * wet)
        for j in range(3):
            v = (t * (0.68 + j * 0.17) + 0.31 * j + 0.22 * side) % 1
            xx = mid + (j - 1) * 18
            yy = -82 + (39 + 6 * rain) * v
            alpha = water * min(1, 6 * v, 8 * (1 - v))
            line(pen, [(xx, yy - 13 * v), (xx, yy)], "D7F8FF", 2.25, 0.74 * alpha)
            _drop(pen, xx, yy, 3.5 + j * 0.64, 1.8, alpha)
        v = (t * 0.98 + 0.3 * side) % 1
        _drop(
            pen, mid, -39 + 22 * v * v, 5.2, 1.3 + v, water * min(1, 5 * v, 7 * (1 - v))
        )


def personal(c, actor, b, t):
    # Draw behind the actor in device coordinates, after safe-area correction.
    x, y, h = actor.feet
    top = actor.xy[1]
    c.save()
    c.identity_matrix()
    power = b["experience"]["intensity"] if b["weather"] == "rain" else 0
    if power:
        cy = top - 44
        for dy, col in [(7, "193455"), (0, "7397BB"), (-9, "B3D7E9")]:
            for dx, r in [(-109, 41), (-52, 59), (18, 70), (83, 45), (121, 34)]:
                dot(c, x + dx, cy + dy - r * 0.42, r, col, power)
        for j in range(47):
            xx = x + ((j * 79) % 295) - 145
            yy = cy + 22 + ((j * 67 + t * (910 + j * 6)) % (y - cy - 22))
            line(c, [(xx, yy), (xx - 4, yy + 24)], "B5E9FF", 3, 0.88 * power)
    wet = b["experience"]["wetness"]
    for j in range(6):
        v = (t * 1.7 + j * 0.37) % 1
        dot(c, x + (j - 2.5) * 42, y + 45 * v, 5 - 2 * v, "77CCFF", wet * (1 - v))
    c.restore()
