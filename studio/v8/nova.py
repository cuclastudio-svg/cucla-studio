"""Hand-drawn stellar flare and ejecta. Centre the context on the star."""

from math import sin, cos, exp, tau, pi
import cairocffi as ca

if __package__:
    from .ink import rgb, src, poly, dot, glow, smooth, W, Y
else:
    from ink import rgb, src, poly, dot, glow, smooth, W, Y


def _polar(a, r):
    return cos(a) * r, sin(a) * r


def _rim(c, r, start, length, width, col, opacity=1):
    c.arc(0, 0, r, start, start + length)
    src(c, col, opacity)
    c.set_line_width(width)
    c.stroke()


def _flare(c, r, h, col, opacity):
    for i in range(4):
        poly(c, [(0, 0), (r * 0.16, h), (r, 0), (r * 0.16, -h)], col, opacity)
        c.rotate(pi / 2)


def _sun(c, t):
    f = 1 + 0.035 * sin(t * 8) - 0.11 * smooth((t - 0.46) / 0.19)
    c.save()
    c.scale(f, f)
    glow(c, 0, 0, 262, "FE2858", 0.6)
    glow(c, 0, 0, 192, "FF9F13", 0.93)
    for j in range(48):
        a = tau * j / 48 + 0.06 * sin(3 * t + j)
        r = 137 + 25 * sin(7 * t + 6.7 * j)
        poly(
            c,
            [_polar(a - 0.13, 95), _polar(a, r), _polar(a + 0.045, 102)],
            "FF7F17",
            0.62,
        )
    for j in range(5):
        c.save()
        c.rotate(j * 1.32 + 0.15 * t)
        for width, col in ((11, "FF5B15"), (4, "FFD135")):
            c.move_to(87, -34)
            c.curve_to(146 + 13 * sin(j + t * 5), -68, 161, 41, 93, 24)
            src(c, col)
            c.set_line_width(width)
            c.stroke()
        c.restore()
    dot(c, 0, 0, 114, "FFCA2A")
    g = ca.RadialGradient(-32, -42, 5, 0, 0, 109)
    for p, h in [
        (0, "FFFFD5"),
        (0.37, "FFF361"),
        (0.75, "FFAD07"),
        (0.97, "FF550A"),
        (1, "FFDE44"),
    ]:
        g.add_color_stop_rgb(p, *rgb(h))
    c.arc(0, 0, 110, 0, tau)
    c.set_source(g)
    c.fill()
    for j in range(65):
        a = j * 2.4 + 0.13 * t
        r = 20 + (j * 61) % 84
        _rim(
            c,
            r,
            a,
            0.05 + 0.25 * (0.5 + 0.5 * sin(t * 4 + j)),
            2 + j % 7,
            "FF6626" if j % 3 == 0 else "FFFF91",
            0.52,
        )
    _rim(c, 107, 3.14, 1.97, 6, "FFFECA")
    c.rotate(-0.28)
    _flare(c, 198, 12, "FFFCE3", 0.56)
    c.restore()


def _burst(c, z):
    # Fast ignition, slower front and a lingering luminous remnant.
    open_up = 1 - exp(-6 * z)
    decay = smooth((z - 0.49) / 1.91)
    heat = 1 - 0.75 * decay
    r = 88 + 153 * open_up + 24 * decay
    glow(c, 0, 0, 353, "9B36FF", 0.7)
    glow(c, 0, 0, 332, "FA2969", heat * 0.75)
    for j in range(2):
        c.save()
        c.rotate(-0.32 + 0.05 * z + j * 0.11)
        c.scale(1, 0.36 + j * 0.06)
        radius = 99 + 243 * (1 - exp(-z * 4 / (j + 1)))
        _rim(c, radius, 0, tau, 16, "4EBBFF", 0.21)
        _rim(c, radius, 0, tau, 4, "75ECFF", 0.93 - j * 0.45)
        for k in range(6):
            _rim(c, radius - 9, k * 1.07 + z * 0.4, 0.35, 3, W, 0.64)
        c.restore()
    for j in range(40):
        a = tau * j / 40 + 0.044 * sin(j * 7 + z * 0.9)
        tip = r * (0.75 + 0.47 * (0.5 + 0.5 * sin(j * 3.73)))
        col = ("CB3FD0", "8A49FD", "FF345F", "FF6443")[j % 4]
        poly(
            c,
            [
                _polar(a - 0.15, r * 0.24),
                _polar(a - 0.05, tip * 0.77),
                _polar(a, tip),
                _polar(a + 0.16, r * 0.25),
            ],
            col,
            0.73,
        )
    # Scalloped fronts and narrow spikes have different expansion speeds.
    for j in range(23):
        a = tau * j / 23 + 0.05 * sin(j * 7 + z * 0.8)
        b = (0.6 + 0.10 * cos(j * 4.25 + z * 0.79)) * r
        x, y = _polar(a, b)
        size = r * (0.17 + 0.095 * cos(j * 5.7))
        dot(c, x, y, size, "F73265", 0.9)
        dot(c, x * 0.92, y * 0.92, size * 0.93, "FF7920", 0.97)
        dot(c, x * 0.83, y * 0.83, size * 0.82, "FFB922", 0.97)
    for k, (col, q) in enumerate([("FF7A10", 1), ("FFEE68", 0.86), ("FFFFE5", 0.69)]):
        pts = []
        for j in range(36):
            a = tau * j / 36 + 0.02 * cos(j * 4 + z * 2)
            d = 0.57 + 0.39 * sin(j * 7.82 + z * 0.7) ** 4
            pts.extend(
                [
                    _polar(a, r * q * d * (1 - 0.37 * decay)),
                    _polar(a + 0.087, r * q * 0.41 * (1 - 0.44 * decay)),
                ]
            )
        poly(c, pts, col)
    # Detached hot fragments move outward without resetting their trajectories.
    for j in range(80):
        a = 2.4 * j + 0.04 * sin(j * 6 + z)
        d = 65 + (177 + (31 * j) % 108) * (1 - exp(-z * (1.3 + 0.37 * (j % 8))))
        x, y = _polar(a, d)
        s = (2 + j % 6) * (0.8 + 0.2 * sin(7 * j + z * 5))
        col = ["48E5FF", "FFDE3D", "FFF5EE", "FF6644"][j % 4]
        poly(
            c,
            [_polar(a, d - 5 * s), _polar(a - s / d, d), _polar(a + s / d, d)],
            col,
            0.88,
        )
        dot(c, x, y, s * 0.91, col)
    glow(c, 0, 0, 153, "FFFBE7", 0.95)
    dot(c, 0, 0, 53 * heat + 7, W)
    c.save()
    c.rotate(-0.31 + 0.06 * z)
    _flare(c, 109 + 222 * open_up - 95 * decay, 15 * heat + 6, W, 0.97)
    c.rotate(pi / 4)
    _flare(c, 191 * open_up + 60 - 69 * decay, 8, W, 0.78)
    c.restore()


def draw(c, t):
    c.save()
    c.new_path()
    c.set_line_cap(ca.LINE_CAP_ROUND)
    if t < 0.65:
        _sun(c, t)
    else:
        _burst(c, t - 0.65)
    c.restore()
