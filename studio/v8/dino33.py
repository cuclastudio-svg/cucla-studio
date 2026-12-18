"""Original creatures for the Cục Lạ crossing. All poses use the picture clock."""

from math import pi, sin, cos, tau
from ink import src, line, dot, smooth, N, W, Y

SKIN = "FF993F"
DARK = "CD5432"
LIGHT = "FFDA7B"


def shape(c, color, start, *segments, width=7):
    c.new_path()
    c.move_to(*start)
    for part in segments:
        if len(part) == 2:
            c.line_to(*part)
        else:
            c.curve_to(*part)
    c.close_path()
    src(c, color)
    c.fill_preserve()
    if width:
        src(c, N)
        c.set_line_width(width)
        c.stroke()
    else:
        c.new_path()


def oval(c, x, y, w, h, color, alpha=1):
    c.save()
    c.translate(x, y)
    c.scale(w, h)
    dot(c, 0, 0, 1, color, alpha)
    c.restore()


def eye(c, x, y, r, t, side=0):
    blink = max(0, cos(2.83 * t + 0.6)) ** 230
    c.save()
    c.translate(x, y)
    c.scale(r / 30, r / 30 * (1 - 0.9 * blink))
    oval(c, 0, 0, 31, 37, N)
    oval(c, 0, 0, 25, 31, W)
    dx = -8 + side + 4 * sin(t * 3)
    oval(c, dx, 5, 15, 21, N)
    dot(c, dx - 4, -3, 5, W)
    c.restore()


def foot(c, x, y, bob, lift, near):
    c.save()
    c.translate(x, y - lift)
    top = -167 + bob + lift
    col = SKIN if near else "BA4837"
    shape(
        c,
        col,
        (-34, top),
        (-36, -52),
        (-69, -32, -57, -7, -42, -2),
        (-12, 5, 38, 2, 39, -13),
        (28, top),
    )
    shape(
        c,
        DARK,
        (17, top + 22),
        (28, -24),
        (19, -9),
        (-32, -5),
        (34, -9),
        (32, top + 20),
        width=0,
    )
    for j in range(3):
        h = -45 + j * 22
        shape(c, LIGHT, (h, -6), (h - 2, -29, h + 19, -28, h + 18, -5), width=4)
    c.restore()


def sprig(c, t):
    c.save()
    c.translate(-52, 25)
    c.rotate(0.24 * sin(t * 8))
    line(c, [(0, 0), (-83, 53)], N, 9)
    line(c, [(0, 0), (-83, 53)], "CBED47", 4)
    for x, y, s in [(-27, 18, 1), (-50, 32, -1), (-72, 45, 1)]:
        shape(
            c,
            "BCE947" if s > 0 else "60CF6D",
            (x, y),
            (x - 15, y + 25 * s, x - 37, y + 30 * s, x - 55, y + 24 * s),
            (x - 42, y + 2 * s, x - 20, y - 8 * s, x, y),
            width=4,
        )
    c.restore()


def dinosaur(c, mode, u, t, seconds, *, bite=1, travel=None, adult=False):
    moving = mode in ("walk", "cross")
    distance = {"walk": 128, "cross": 258}.get(mode, 0)
    if travel is not None:
        distance = travel
    offset = distance * (0.76 - u) if moving else 0
    if mode == "peek":
        offset = 118 * (1 - smooth(u / 0.38))
    phase = u * seconds * 0.77
    bob = 5 * sin(phase * 2 * tau) if moving else 4 * sin(2 * t)
    hx = 642 + 12 * sin(2 * t)
    hy = 690 + 10 * sin(t * 2.5)
    if mode == "peek":
        hy += 173 * smooth(u / 0.54)
        hx -= 38 * smooth(u / 0.54)
    if mode == "eat":
        hy += 37 + 18 * sin(5 * t)
        hx += 14 * cos(5 * t)
    c.save()
    if adult:
        hy -= 48 if mode == "eat" else 36
        hx += 33
    c.translate(offset, 0)
    oval(c, 887, 1233, 245, 25, N, 0.38)

    # Stance cancels translation. Only the lifted foot returns.
    def pair(near):
        for j, x in enumerate((787, 975)):
            q = (phase + j * 0.5 + 0.28 * near) % 1
            lift = 0
            if moving:
                stride = distance / (0.77 * seconds)
                x += stride * (q - 0.33 - smooth((q - 0.66) / 0.34))
                lift = 36 * sin(pi * max(0, (q - 0.66) / 0.34)) ** 2
            foot(c, x + (19 if near else -29), 1241 if near else 1215, bob, lift, near)
            if near:
                oval(c, x + 17, 1076 + bob, 36, 29, SKIN)

    pair(False)
    c.save()
    c.translate(0, bob)
    end = 923 + 42 * sin(2.8 * t)
    shape(
        c,
        SKIN,
        (931, 948),
        (1052, 903, 1109, 1050, 1232, end),
        (1268, end - 33, 1299, end - 5, 1247, end + 32),
        (1126, 1074, 1102, 1103, 967, 1097),
    )
    # Neck and trunk share one unbroken silhouette.
    shape(
        c,
        SKIN,
        (hx - 19, hy + 19),
        (hx + 43, hy + 86, 601, 1058, 783, 1115),
        (904, 1196, 1077, 1128, 1048, 990),
        (1022, 866, 892, 850, 797, 914),
        (742, 946, hx + 119, hy + 16, hx + 32, hy - 9),
    )
    shape(
        c,
        LIGHT,
        (hx - 11, hy + 33),
        (hx + 39, hy + 102, 615, 1050, 794, 1111),
        (850, 1143, 929, 1141, 958, 1117),
        (692, 1131, 743, 914, hx + 31, hy + 25),
        width=0,
    )
    shape(
        c,
        DARK,
        (884, 1087),
        (976, 1093, 1030, 1042, 1031, 960),
        (1093, 1121, 921, 1157, 841, 1124),
        width=0,
    )
    for x, y, r in [
        (819, 952, 16),
        (860, 931, 23),
        (917, 927, 18),
        (960, 938, 12),
        (879, 984, 11),
    ]:
        oval(c, x, y, r, r * 1.38, DARK)
    if mode != "peek":
        line(c, [(729, 979), (717, 947), (709, 914)], "FFCC72", 6)
    c.restore()
    pair(True)

    if adult:
        c.save()
        c.translate(hx, hy + bob)
        c.scale(0.78, 0.78)
        head(c, 0, 0, mode, t, bite)
        c.restore()
    else:
        head(c, hx, hy + bob, mode, t, bite)
    c.restore()


def head(c, hx, hy, mode, t, bite=1):
    c.save()
    c.translate(hx, hy)
    c.rotate(-0.24 if mode == "peek" else 0.055 * sin(3 * t))
    chew = 0.5 - 0.5 * cos(10 * t) if mode == "eat" else 0.1
    shape(
        c,
        LIGHT,
        (-104, 13),
        (-111, 65 + 11 * chew, -30, 74 + 11 * chew, 10, 39),
        (32, 10),
    )
    shape(
        c,
        SKIN,
        (-116, 0),
        (-109, -37, -75, -25, -53, -47),
        (-34, -93, 49, -81, 57, -17),
        (65, 15, 44, 39, 19, 42),
        (-21, 44, -72, 36, -101, 25),
        (-113, 21, -120, 11, -116, 0),
    )
    shape(
        c,
        "FFB95C",
        (-109, 4),
        (-96, -11, -55, -9, -30, -51),
        (-10, -73, 19, -72, 35, -55),
        (-42, -67, -13, 19, -109, 4),
        width=0,
    )
    eye(c, -4, -17, 31, t)
    line(c, [(-29, -61), (-9, -68), (11, -66)], N, 7)
    oval(c, -88, -3, 7, 5, N)
    oval(c, 27, 21, 13, 7, "FF684B")
    line(c, [(-100, 25), (-55, 30), (-25, 24), (-17, 18)], N, 5)
    if mode == "eat":
        if bite > 0:
            c.scale(bite, bite)
            sprig(c, t)
    c.restore()


def bird(c, t, flap):
    # Face left. Wing pivots at the shoulder.
    shape(c, "165993", (74, -12), (202, -60), (152, -3), (195, 21), (59, 42))
    shape(
        c,
        "30BAE5",
        (-111, -44),
        (-148, -177, -3, -202, 56, -109),
        (83, -68, 92, -31, 129, -8),
        (126, 146, -146, 132, -111, -44),
    )
    shape(
        c,
        "FFE4AF",
        (-105, -32),
        (-61, -26, 8, -89, 36, 57),
        (-22, 110, -131, 76, -105, -32),
        width=0,
    )
    shape(
        c,
        "FF6852",
        (-89, -130),
        (-126, -195, -88, -202, -58, -167),
        (-67, -226, -16, -221, -15, -159),
        (20, -191, 52, -177, 17, -142),
        width=6,
    )
    shape(c, "ED7641", (-110, -31), (-167, -35), (-116, -2), (-88, -20))
    shape(c, Y, (-100, -26), (-183, -33), (-115, -73), (-89, -49))
    eye(c, -63, -86, 36, t)
    line(c, [(-96, -122), (-48, -136)], N, 9)
    oval(c, -22, -43, 18, 9, "FF7757")
    c.save()
    c.translate(43, -18)
    c.rotate(-0.21 + (0.95 if flap else 0.09) * sin(t * (12 if flap else 3)))
    shape(
        c,
        "1669B2",
        (-21, -9),
        (0, -59, 57, -19, 125, -23),
        (108, 13),
        (75, 22),
        (91, 31),
        (39, 54),
        (4, 60, -36, 30, -21, -9),
    )
    line(c, [(14, 0), (45, 6), (82, 0)], "66E1FF", 10)
    c.restore()


def birds(c, mode, u, t):
    c.save()
    c.translate(757, 1072)
    nest = mode == "nest"
    if mode == "flock":
        for i in range(4):
            c.save()
            c.translate(-111 + 97 * i + 38 * sin(t + i), -317 + 56 * sin(t * 2 + i))
            c.scale(0.28, 0.28)
            bird(c, t + i, True)
            c.restore()
    oval(c, 12, 168, 185, 27, N, 0.36)
    if not nest:
        for x in (-39, 44):
            line(c, [(x, 68), (x, 146), (x - 36, 157)], N, 17)
            line(c, [(x, 68), (x, 146), (x - 36, 157)], Y, 8)
    c.save()
    c.translate(0, -57 if nest else 7 + 6 * sin(4 * t))
    c.rotate(0.16 * sin(t * 2.4))
    c.scale(1.22, 1.22)
    bird(c, t, mode == "flock")
    c.restore()
    if nest:
        oval(c, 0, 51, 201, 51, N)
        for x, y in [(-102, 38), (96, 40), (-4, 35)]:
            oval(c, x, y, 48, 71, N)
            oval(c, x, y, 42, 65, "FFF0C5")
            for i in range(4):
                dot(c, x + 16 * cos(i * 2), y - 23 + 21 * sin(i * 2), 6, "AE6843")
        shape(
            c,
            "AA522F",
            (-198, 47),
            (-30, 102, 62, 70, 199, 47),
            (177, 207, -140, 232, -198, 47),
        )
        for i in range(8):
            x = -172 + 39 * i
            line(c, [(x, 72), (x + 53, 121), (x + 92, 81)], "F7B85B", 9)
    c.restore()


def draw(c, b, u, t):
    mode = b.get("dino")
    if not mode:
        return
    c.save()
    c.set_line_join(1)
    c.set_line_cap(1)
    if mode in ("walk", "eat", "peek", "cross"):
        dinosaur(c, mode, u, t, b.get("seconds", 4))
    elif mode in ("bird", "nest", "flock"):
        birds(c, mode, u, t)
    else:
        raise ValueError("Unknown creature pose " + str(mode))
    c.restore()
