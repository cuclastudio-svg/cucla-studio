"""Oxygen, shot 2. A four-stroke slider-crank in a cutaway casting."""

import math
import cairocffi as cairo

INK = "#09172E"
RIM = "#304D70"
GUN = "#436888"
ICE = "#C7EBFB"
WHITE = "#F3FCFF"
CYAN = "#4CC9FF"
BLUE = "#1274ED"
TAU = math.tau
BEAT = 1.3


def rgb(s):
    return tuple(int(s[j : j + 2], 16) / 255 for j in (1, 3, 5))


def paint(c, color, alpha=1.0):
    if isinstance(color, str):
        c.set_source_rgba(*rgb(color), alpha)
    else:
        c.set_source(color)


def metal(x, width, stops=None):
    g = cairo.LinearGradient(x, 0, x + width, 0)
    if stops is None:
        stops = [
            (0, "#405B79"),
            (0.12, "#87ABBF"),
            (0.29, "#DEF5FB"),
            (0.58, "#89ACC7"),
            (0.61, "#648BA9"),
            (0.89, "#436589"),
            (1, "#90BBCE"),
        ]
    for u, col in stops:
        g.add_color_stop_rgb(u, *rgb(col))
    return g


def finish(c, fill, outline, w):
    if fill is not None:
        paint(c, fill)
        c.fill_preserve()
    if w:
        paint(c, outline)
        c.set_line_width(w)
        c.stroke()
    else:
        c.new_path()


def box(c, x, y, w, h, color, r=0, border=0, edge=INK):
    if r:
        c.new_sub_path()
        for i, (a, b) in enumerate(
            (
                (x + w - r, y + r),
                (x + w - r, y + h - r),
                (x + r, y + h - r),
                (x + r, y + r),
            )
        ):
            c.arc(a, b, r, (i - 1) * TAU / 4, i * TAU / 4)
        c.close_path()
    else:
        c.rectangle(x, y, w, h)
    finish(c, color, edge, border)


def circle(c, x, y, r, color, border=0, edge=INK):
    c.arc(x, y, r, 0, TAU)
    finish(c, color, edge, border)


def shape(c, points, color, border=0, edge=INK):
    c.move_to(*points[0])
    for v in points[1:]:
        c.line_to(*v)
    c.close_path()
    finish(c, color, edge, border)


def line(c, points, color, w, alpha=1):
    c.move_to(*points[0])
    for v in points[1:]:
        c.line_to(*v)
    paint(c, color, alpha)
    c.set_line_width(w)
    c.stroke()


def bolt(c, x, y, r):
    circle(c, x, y + 1, r + 2, INK)
    shape(
        c,
        [
            (x + r * math.cos(i * TAU / 6), y + r * math.sin(i * TAU / 6))
            for i in range(6)
        ],
        ICE,
    )
    circle(c, x, y, r * 0.56, GUN)
    line(c, [(x - r * 0.31, y + r * 0.23), (x + r * 0.31, y - r * 0.23)], INK, 2.5)


def motion(t):
    # Before oxygen loss, one full four-stroke cycle/s in editorial slow motion.
    # Thereafter integrate constant deceleration to rest over 1.7 s.
    coast = min(1.7, max(0.0, t - BEAT))
    theta = 2 * TAU * (min(BEAT, t) + coast - coast * coast / 3.4 - 0.08)
    dx, dy = 78 * math.sin(theta), -78 * math.cos(theta)
    pin = 350 + dx, 545 + dy
    wrist = 350, pin[1] - math.sqrt(186**2 - dx**2)
    return theta, pin, wrist


def crank(c, theta):
    c.save()
    c.translate(350, 545)
    c.rotate(theta)
    circle(c, 0, 0, 122, metal(-122, 244), 6)
    circle(c, 0, 0, 111, "#1A3353", 4)
    for j in range(12):
        c.rotate(TAU / 12)
        box(c, -4, -109, 8, 10, CYAN if j % 3 == 0 else GUN, 2)
    circle(c, 0, 0, 92, "#395878", 5)
    for x in (-1, 1):
        circle(c, x * 62, -17, 17, INK, 3, GUN)
        circle(c, x * 62, -20, 13, "#122743")
    c.move_to(-22, -69)
    c.line_to(-31, 4)
    c.line_to(-81, 48)
    c.arc_negative(0, 0, 94, math.pi - 0.535, 0.535)
    c.line_to(31, 4)
    c.line_to(22, -69)
    c.close_path()
    finish(c, metal(-81, 162), INK, 6)
    c.arc(0, 0, 82, 0.71, math.pi - 0.71)
    paint(c, ICE)
    c.set_line_width(4)
    c.stroke()
    for x in (-33, 33):
        bolt(c, x, 54, 9)
    circle(c, 0, 0, 33, GUN, 6)
    circle(c, 0, 0, 24, metal(-24, 48), 4)
    bolt(c, 0, 0, 14)
    c.restore()


def piston(c, pin, wrist):
    top = wrist[1] - 72
    c.save()
    c.translate(350, top)
    box(c, -107, 4, 214, 101, metal(-107, 214), 10, 6)
    box(c, -108, 0, 216, 20, metal(-108, 216), 5, 5)
    box(c, -102, 4, 204, 5, WHITE, 2)
    for y in (21, 33, 46):
        box(c, -106, y, 212, 7, INK)
        box(c, -104, y + 7, 208, 2, ICE)
    for x in (-87, 87):
        box(c, x - 7, 65, 14, 27, "#365579", 6, 2)
    box(c, -56, 75, 112, 34, INK, 8)
    c.restore()
    c.save()
    c.translate(*wrist)
    c.rotate(-math.atan2(pin[0] - 350, pin[1] - wrist[1]))
    shape(
        c,
        [
            (-23, 0),
            (-17, 57),
            (-24, 151),
            (-34, 184),
            (34, 184),
            (24, 151),
            (17, 57),
            (23, 0),
        ],
        metal(-25, 50),
        6,
    )
    box(c, -8, 30, 16, 119, "#2A4C6D", 7, 3, ICE)
    line(c, [(-4, 40), (-4, 140)], INK, 4)
    for y, r in ((186, 35), (0, 26)):
        circle(c, 0, y, r, metal(-r, 2 * r), 6)
        circle(c, 0, y, r * 0.67, RIM, 4)
        circle(c, 0, y, r * 0.41, "#93BCD5", 3)
        circle(c, -3, y - 3, r * 0.18, WHITE)
    c.restore()


def manifold(c, side, lift, t):
    # Mirror one casting. The valve seat faces the cylinder roof on both sides.
    c.save()
    if side == 1:
        c.translate(700, 0)
        c.scale(-1, 1)
    tone = CYAN if side == -1 else "#FFA148"
    pipe = [(74, 108), (218, 108), (249, 134), (278, 134)]
    c.save()
    c.rectangle(52, 20, 270, 220)
    c.clip()
    for color, w in [(INK, 78), (GUN, 64), (ICE, 52), (INK, 42), ("#193451", 34)]:
        line(c, pipe, color, w)
    c.restore()
    box(c, 49, 60, 28, 96, metal(49, 28), 6, 6)
    box(c, 49, 89, 30, 38, "#193451", 1)
    box(c, 77, 76, 12, 64, metal(77, 12), 1, 3)
    # Flow changes direction on exhaust. Air is still drawn in after oxygen loss.
    if lift > 0.02:
        for j in range(5):
            u = (j * 0.2 + t * 2.4) % 1
            if side == 1:
                u = 1 - u
            x = 94 + 165 * u
            y = 108 + min(26, max(0, (x - 218) * 0.84))
            line(
                c, [(x + side * 8, y - 7), (x, y), (x + side * 8, y + 7)], tone, 5, lift
            )
    box(c, 268, 48, 17, 103 + lift * 22, metal(268, 17), 3, 4)
    for j in range(5):
        y = 53 + j * 9 + lift * 3 * j
        line(c, [(258, y + 6), (295, y)], INK, 9)
        line(c, [(258, y + 5), (295, y - 1)], ICE, 4)
    box(c, 253, 36, 47, 14, GUN, 4, 4)
    y = 146 + lift * 22
    shape(
        c,
        [
            (250, y + 6),
            (266, y - 5),
            (287, y - 5),
            (303, y + 6),
            (303, y + 11),
            (250, y + 11),
        ],
        metal(250, 53),
        4,
    )
    c.restore()


def casting(c):
    # Main cylinder, side coolant galleries, ribs, then sump.
    shape(
        c,
        [
            (143, 121),
            (557, 121),
            (557, 430),
            (519, 462),
            (494, 564),
            (436, 648),
            (264, 648),
            (206, 564),
            (181, 462),
            (143, 430),
        ],
        metal(143, 414),
        9,
    )
    box(c, 226, 121, 248, 359, INK, 14)
    box(
        c,
        237,
        131,
        226,
        349,
        metal(
            237,
            226,
            [(0, "#2F4F6B"), (0.15, "#152849"), (0.81, "#0D1D36"), (1, "#436280")],
        ),
        10,
    )
    for x in (178, 522):
        box(c, x - 49, 410, 98, 28, RIM, 5, 6)
        box(c, x - 32, 155, 64, 246, "#163759", 8, 5)
        box(c, x - 23, 161, 46, 230, BLUE, 6)
        box(c, x - 19, 163, 7, 216, CYAN, 2)
        for j in range(6):
            y = 171 + j * 39
            box(c, x - 60, y, 109, 23, metal(x - 60, 109), 4, 5)
            box(c, x - 56, y + 3, 99, 4, ICE, 2)
            box(c, x - 54, y + 16, 99, 4, RIM, 1)
        bolt(c, x, 422, 9)
        box(c, x - 53, 139, 101, 14, ICE, 3, 4)
    circle(c, 350, 545, 140, metal(210, 280), 8)
    circle(c, 350, 545, 128, INK)
    box(c, 203, 53, 294, 93, metal(203, 294), 14, 7)
    box(c, 193, 36, 314, 22, metal(193, 314), 6, 6)
    for x in (223, 477):
        bolt(c, x, 47, 9)
    # Ceramic spark plug with two contacts.
    box(c, 336, 16, 28, 33, GUN, 6, 5)
    box(c, 326, 32, 48, 72, ICE, 7, 5)
    for y in (42, 54, 66, 78):
        box(c, 322, y, 56, 9, WHITE, 3, 3, RIM)
    box(c, 315, 95, 70, 25, metal(315, 70), 4, 5)
    box(c, 326, 121, 48, 28, GUN, 2, 4)
    for y in range(124, 148, 7):
        line(c, [(326, y + 3), (374, y)], ICE, 3)
    box(c, 343, 148, 14, 13, WHITE, 2, 3)
    line(c, [(370, 148), (370, 174), (351, 174)], INK, 11)
    line(c, [(370, 148), (370, 174), (351, 174)], ICE, 5)


def ignition(c, phase, top, t):
    # Combustion expands into the moving chamber. Sparks alone cannot drive it.
    c.save()
    c.rectangle(241, 152, 218, top - 152)
    c.clip()
    if t < BEAT and phase < math.pi:
        scale = math.sin(phase) ** 0.42
        g = cairo.RadialGradient(350, 180, 0, 350, 192, 205)
        for u, col in (
            (0, "#FFFFCC"),
            (0.34, "#FFBE00"),
            (0.64, "#FF4C15"),
            (1, "#AA1637"),
        ):
            g.add_color_stop_rgba(u, *rgb(col), scale)
        box(c, 241, 152, 218, top - 152, g)
        c.save()
        c.translate(350, 173)
        c.scale(scale, scale * (top - 173) / 100)
        for size, col in [
            (1.0, "#F74228"),
            (0.78, "#FF9E00"),
            (0.51, "#FFE74D"),
            (0.33, WHITE),
        ]:
            pts = []
            for j in range(31):
                a = j * TAU / 31
                r = (0.52 + 0.21 * math.sin(j * 7 + t * 25) + 0.31 * (j % 2)) * size
                pts.append((109 * r * math.cos(a), 34 + 68 * r * math.sin(a)))
            shape(c, pts, col)
        c.restore()
    if min(phase, 2 * TAU - phase) < 0.51:
        line(c, [(350, 160), (341, 168), (355, 166), (351, 172)], CYAN, 10)
        line(c, [(350, 160), (341, 168), (355, 166), (351, 172)], WHITE, 4)
    if t > BEAT:
        # Small remnants dissipate above the stopped crown.
        for j in range(11):
            u = (j * 0.377 + t * 0.39) % 1
            x = 257 + (j * 57) % 187 + 7 * math.sin(t * 3 + j)
            y = top - 6 - u * (top - 167)
            paint(c, CYAN, 0.65 * math.sin(u * math.pi))
            c.arc(x, y, 1.8 + j % 3, 0, TAU)
            c.fill()
    c.restore()


def draw(c, i, t):
    """Paint one isolated 700×700 engine, t in local seconds."""
    c.save()
    c.new_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    theta, pin, wrist = motion(t)
    phase = theta % (2 * TAU)
    casting(c)
    crank(c, theta)
    ignition(c, phase, wrist[1] - 72, t)
    for side, start in ((-1, TAU), (1, math.pi)):
        lift = math.sin(phase - start) if start < phase < start + math.pi else 0
        manifold(c, side, lift, t)
    piston(c, pin, wrist)
    c.restore()
