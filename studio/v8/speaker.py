"""Longitudinal sound in a gas. Distances, amplitudes and speed are schematic."""

from math import cos, sin, tau, pi
import cairocffi as ca

if __package__:
    from .ink import N, C, W, Y, src, dot, poly, line, rect, glow
else:
    from ink import N, C, W, Y, src, dot, poly, line, rect, glow

ICE = "AFF8FF"
SILVER = "84ACD6"
STEEL = "3C5C8B"
BLUE = "19315A"
ORANGE = "FF7316"
PLANE = -183
MIC = 245
K = tau / 209
OMEGA = tau * 1.5
A = 17


# A*K = 0.51. Lagrangian neighbours never overtake each other.
def wave(x, t):
    phase = OMEGA * t - K * (x - PLANE)
    return A * sin(phase), cos(phase)


def ellipse(c, x, y, rx, ry, col, border=N, w=5):
    c.new_path()
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, tau)
    c.restore()
    src(c, col)
    c.fill_preserve()
    if border:
        src(c, border)
        c.set_line_width(w)
        c.stroke()
    else:
        c.new_path()


def plate(c, pts, col, w=5):
    poly(c, pts, col)
    line(c, [*pts, pts[0]], N, w)


def driver(c, dx):
    # Cylindrical magnet, suspension basket, stationary rubber surround.
    ellipse(c, -367, 0, 19, 75, STEEL)
    plate(c, [(-368, -73), (-312, -80), (-312, 80), (-368, 73)], SILVER)
    poly(c, [(-364, 32), (-315, 37), (-316, 76), (-364, 69)], STEEL)
    rect(c, -364, -46, 42, 12, ICE)
    for x in (-358, -344):
        line(c, [(x, -13), (x, 19)], N, 6)
    plate(c, [(-327, -85), (-236, -162), (-236, 162), (-327, 85)], BLUE, 7)
    poly(c, [(-321, -82), (-239, -151), (-240, -108), (-321, -53)], STEEL)
    poly(c, [(-321, 48), (-233, 79), (-234, 135), (-321, 80)], "0D1933")
    for y in (-48, 0, 48):
        plate(
            c,
            [
                (-327, y - 7),
                (-245, 1.61 * y - 12),
                (-245, 1.61 * y + 12),
                (-327, y + 7),
            ],
            SILVER,
            4,
        )
        line(c, [(-323, y - 4), (-258, 1.54 * y - 6)], ICE, 4)
    ellipse(c, -244, 0, 44, 171, ORANGE, N, 7)
    ellipse(c, -230, 0, 46, 171, Y, N, 7)
    ellipse(c, -226, 0, 40, 154, STEEL, N, 7)
    ellipse(c, -223, 0, 36, 138, BLUE, N, 5)
    # Flex cone between fixed rim and the oscillating dust cap.
    x = PLANE + dx - 25
    for sign in (-1, 1):
        poly(c, [(-235, sign * 128), (x, sign * 56), (x, 0), (-257, 0)], "244A79")
        poly(
            c,
            [
                (-229, sign * 125),
                (x, sign * 59),
                (x - 12, sign * 36),
                (-251, sign * 78),
            ],
            SILVER if sign < 0 else STEEL,
        )
        line(c, [(-241, sign * 106), (x - 6, sign * 44)], N, 4)
    ellipse(c, x - 10, 0, 28, 70, ORANGE, N, 6)
    ellipse(c, x, 0, 25, 67, Y, N, 5)
    ellipse(c, x + 3, 0, 14, 48, "FFF298", None)
    ellipse(c, x + 5, -18, 7, 16, W, None)
    for y in (-160, 160):
        dot(c, -230, y, 4, N)
    line(c, [(-261, -117), (-255, -140), (-243, -157)], "FFF8C7", 4)


def receiver(c, pressure):
    # Studio microphone and fixed yoke. The LEDs read rectified local pressure.
    ellipse(c, 309, 165, 75, 17, STEEL, N, 6)
    ellipse(c, 309, 159, 73, 14, SILVER, N, 5)
    ellipse(c, 308, 160, 40, 7, BLUE, None)
    for col, w in [(N, 34), (STEEL, 23), (ICE, 7)]:
        x = 302 if col == ICE else 309
        line(c, [(x, 68), (x, 155)], col, w)
    for col, w in [(N, 24), (SILVER, 13)]:
        c.new_path()
        c.move_to(235, 3)
        c.line_to(235, 28)
        c.curve_to(235, 130, 383, 130, 383, 28)
        c.line_to(383, 3)
        c.set_line_width(w)
        src(c, col)
        c.stroke()
    c.new_path()
    c.arc(309, -73, 55, pi, tau)
    c.arc(309, 17, 55, 0, pi)
    c.close_path()
    src(c, STEEL)
    c.fill_preserve()
    src(c, N)
    c.set_line_width(7)
    c.stroke()
    c.save()
    c.new_path()
    c.arc(309, -73, 51, pi, tau)
    c.arc(309, 17, 51, 0, pi)
    c.close_path()
    c.clip()
    rect(c, 264, -134, 76, 211, ICE)
    rect(c, 282, -129, 43, 210, W)
    rect(c, 348, -122, 11, 188, "274470")
    rect(c, 253, -18, 112, 92, BLUE)
    rect(c, 267, -18, 10, 80, STEEL)
    rect(c, 253, -22, 116, 12, Y)
    line(c, [(253, -24), (365, -24)], N, 5)
    line(c, [(253, -9), (365, -9)], N, 4)
    for y in range(-99, -31, 17):
        line(c, [(253, y), (292, y)], N, 9)
        line(c, [(326, y), (369, y)], N, 9)
    c.restore()
    for x in (242, 376):
        ellipse(c, x, 7, 13, 16, Y, N, 5)
        line(c, [(x, 2), (x, 12)], N, 4)
    for j in range(5):
        h = 9 + 5 * j
        active = abs(pressure) > (j + 0.5) / 5
        x = 287 + j * 11
        if active:
            glow(c, x, 28, 17, C, 0.56)
        line(c, [(x, 39), (x, 39 - h)], (C if j < 4 else Y) if active else "48668A", 6)


def gas(c, t):
    # A highlighted parcel keeps its identity. The bright compression band
    # travels to the right while every parcel oscillates about its own x0.
    for row in range(-4, 5):
        for col in range(20):
            x0 = PLANE + 28 + col * 18.1 + (row % 2) * 8
            dx, p = wave(x0, t)
            x = x0 + dx
            y = row * 26
            h = Y if col == 10 and row == 0 else ICE if p > 0.5 else C
            r = 5 if h == Y else 4.15
            alpha = 1 if h == Y else 0.78 + 0.22 * p
            dot(c, x, y, r, h, alpha)
            if p > 0.5:
                dot(c, x - 1, y - 1, 1.7, W)


def draw(c, t, vacuum=False):
    """Draw on an existing dark field, in local coordinates about (0,0)."""
    c.save()
    c.set_line_cap(ca.LINE_CAP_ROUND)
    c.set_line_join(ca.LINE_JOIN_ROUND)
    driver(c, wave(PLANE, t)[0])
    if not vacuum:
        gas(c, t)
    receiver(c, 0 if vacuum else wave(MIC, t)[1])
    c.restore()
