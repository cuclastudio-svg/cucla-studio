"""Cal Orck'o. Project one track-bearing bed from a lake floor to a steep limb."""

from math import sin, cos, pi
from ink import label, line, rect, poly, dot, N, Y, W, smooth
from road35 import tree, animal, facet, D, oval
import props25
from morning34 import gradient


import logic41


def prepare(beats, fmt):
    if fmt != "short" or len(beats) != 20:
        raise ValueError("Cal Orcko requires twenty portrait beats")
    for i, b in enumerate(beats):
        if i in (2, 3):
            b["performance"]["move22"] = "run"
        b["wide34"] = True
        b["transition"] = "cut" if i else "open"
        b["motion"] = "locked"
        b["performance"]["acting29"] = {
            "inspect": "doubt",
            "startle": "panic",
            "recover": "relief",
            "tug": "doubt",
        }.get(b["move"], "focus")


def imprint(c, x, y, k, angle=0, mark=False):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(k, k)
    oval(c, 0, 4, 29, 38, "F0BE82")
    oval(c, 0, 0, 29, 38, "573934")
    oval(c, 3, 5, 22, 29, "926044")
    for a, w, col in [(0, 16, "503B32"), (5, 9, "966045")]:
        line(c, [(-22, -52 + a), (-15, -63 + a), (11, -67 + a), (22, -60 + a)], col, w)
    if mark:
        for j in range(4):
            c.rotate(pi / 2)
            line(c, [(-39, -26), (-39, -42), (-23, -42)], Y, 5)
    c.restore()


def terrain(c, t):
    gradient(c, -100, 1300, "58A9D4", "F3E6BD")
    dot(c, 863, 581, 88, "FFF3BC")
    for j, col in enumerate(("7BA5AD", "416C75", "234854")):
        p = [
            (i * 115, 740 + j * 93 + sin(i * 1.61 + j) * 65 + sin(i * 0.685) * 48)
            for i in range(-2, 13)
        ]
        facet(c, p + [(1400, 1080), (-230, 1080)], col, 3)
        for i in range(1, len(p) - 2):
            x, y = p[i]
            if p[i - 1][1] > y < p[i + 1][1]:
                poly(
                    c,
                    [(x, y + 5), (x + 105, p[i + 1][1] + 5), (x + 60, y + 122)],
                    "ABC0BA",
                    0.55,
                )
    rect(c, -150, 968, 1500, 950, "377F8A")
    for j in range(36):
        x = (j * 163 + 22 * sin(t + j)) % 1240 - 100
        rect(c, x, 981 + 17 * j, 47 + j * 2, 4, "8AC6C1")
    facet(
        c,
        [
            (-160, 1070),
            (240, 1050),
            (641, 1100),
            (1160, 1033),
            (1190, 2000),
            (-180, 2000),
        ],
        "AC7754",
    )
    for j in range(25):
        x = (j * 223) % 1140
        y = 1130 + j * 31
        poly(c, [(x, y), (x + 89, y - 7), (x + 115, y), (x + 15, y + 5)], "885941")
    for j in range(13):
        x = j * 95 - 45
        y = 1650 + 93 * sin(j * 4)
        facet(
            c,
            [
                (x - 100, 1980),
                (x - 70, y + 64),
                (x + 12, y),
                (x + 95, y + 31),
                (x + 144, 1980),
            ],
            "574841",
        )
        poly(
            c,
            [(x - 69, y + 69), (x + 12, y + 4), (x + 84, y + 35), (x + 12, y + 70)],
            "92755A",
        )


def lodge(c):
    facet(c, [(-180, 786), (108, 657), (368, 782), (368, 1096), (-180, 1096)], "EDBE77")
    facet(
        c,
        [(-194, 757), (107, 603), (413, 762), (400, 797), (107, 667), (-164, 802)],
        "8F4639",
    )
    rect(c, 145, 854, 132, 239, D)
    rect(c, 157, 875, 108, 218, "6C4B39")
    rect(c, -25, 861, 124, 112, D)
    rect(c, -12, 874, 95, 86, "90C7CE")
    rect(c, 29, 868, 9, 98, D)
    dot(c, 246, 985, 7, Y)


def cliff(c, u, t):
    facet(
        c,
        [
            (394, 1221),
            (428, 730),
            (480, 566),
            (693, 496),
            (871, 561),
            (1124, 471),
            (1190, 1240),
        ],
        "BA8257",
        8,
    )
    for i in range(16):
        x = 422 + i * 47
        y = 625 + 62 * sin(i * 1.1)
        poly(
            c,
            [(x, y), (x + 35, y + 16), (x + 15, 1190), (x - 16, 1212)],
            "E9B87D" if i % 3 else "83513E",
            0.47,
        )
        line(c, [(x + 12, y + 75), (x + 7, y + 151), (x - 5, y + 191)], "735440", 3)
    for j in range(4):
        for i in range(8):
            x = 514 + 162 * j + (-1) ** i * 20 + 8 * i
            y = 1165 - i * 79 - 37 * (j % 2)
            if y > 607:
                imprint(c, x, y, 0.62 if j == 1 else 0.43, -0.08, j == 1 and i == 4)
    for i in range(10):
        x = 382 + 83 * i
        y = 1220 + 13 * cos(i)
        facet(
            c,
            [
                (x, y),
                (x + 15, y - 56 + 27 * sin(i)),
                (x + 73, y - 23),
                (x + 102, y + 4),
            ],
            "855A47",
            4,
        )
    if u < 1:
        line(c, [(666, 1160), (701, 1160 - 490 * smooth(u))], Y, 5, 0.9)
        dot(c, 701, 1160 - 490 * smooth(u), 9, Y)


def project(s, v, depth, angle):
    # Orthographic surface, receding edge behind the fold axis.
    x = s * cos(angle) + depth * sin(angle)
    z = s * sin(angle) - depth * cos(angle)
    return 392 + x + 0.39 * v, 1191 - z - 0.34 * v


def fold(c, k, cover, t):
    angle = 1.43 * k

    def pos(s, v, h=0):
        return project(s, v, h, angle)

    for j, col in enumerate(["D3995E", "92503E", "D79060", "65433D", "BD764B"]):
        h = j * 30
        facet(
            c,
            [pos(0, 0, h), pos(585, 0, h), pos(585, 0, h + 30), pos(0, 0, h + 30)],
            col,
            4,
        )
        facet(
            c,
            [
                pos(585, 0, h),
                pos(585, 350, h),
                pos(585, 350, h + 30),
                pos(585, 0, h + 30),
            ],
            col,
            3,
        )
    for bed in range(2):
        if bed and cover == 0:
            break
        h = -cover * 48 * bed
        if bed:
            for j in range(3):
                dep = h * j / 3
                facet(
                    c,
                    [
                        pos(0, 0, dep),
                        pos(585, 0, dep),
                        pos(585, 0, dep + h / 3),
                        pos(0, 0, dep + h / 3),
                    ],
                    ["CFAD7D", "704139", "CE8751"][j],
                    3,
                )
        if bed:
            break
        facet(
            c,
            [pos(0, 0, h), pos(585, 0, h), pos(585, 350, h), pos(0, 350, h)],
            "D9A675",
            5,
        )
        for j in range(3):
            for i in range(6):
                s, v = 54 + i * 92, 69 + j * 106 + (-1) ** i * 21
                c.save()
                c.translate(*pos(s, v, h))
                import cairocffi as ca

                c.transform(ca.Matrix(0.39, -0.34, -cos(angle), sin(angle), 0, 0))
                imprint(c, 0, 0, 0.57, 0, j == 1 and i == 3)
                c.restore()
    if cover:
        poly(
            c,
            [pos(0, 0, h), pos(585, 0, h), pos(585, 350, h), pos(0, 350, h)],
            "C39B74",
            0.72 * cover,
        )
    x, y = pos(330, 154, 0)
    dot(c, x, y, 9, Y)
    line(c, [(x, y), (x - 70, y - 99), (x - 182, y - 99)], D, 4)
    rect(c, x - 209, y - 148, 161, 52, D)
    label(c, "DẤU IN", x - 129, y - 122, 29, Y, "black", 145, "m")
    if 0 < k < 1:
        for side, x in [(-1, 934), (1, 246)]:
            xx = x + side * 32 * sin(pi * k)
            line(c, [(xx - 65 * side, 1020), (xx, 1020)], Y, 11)
            line(c, [(xx - 22 * side, 995), (xx, 1020), (xx - 22 * side, 1045)], Y, 10)


def back(c, b, u, t):
    n = int(b["beat_id"][1:])
    c.save()
    c.set_line_join(0)
    terrain(c, t)
    if n in (2, 3, 4, 5, 6, 20):
        c.save()
        shift = (
            0
            if n in (2, 20)
            else (
                520 * smooth(u)
                if n == 3
                else 520 + 1080 * smooth(u) if n == 4 else 1600
            )
        )
        c.translate(-shift, 0)
        lodge(c)
        for i in range(12):
            tree(c, 464 + 133 * i, 1076, 1.35 + 0.53 * sin(i))
        if b.get("logic41"):
            # Sông lún, có bờ, chảy về hồ; đá kê ngang dòng đúng cao độ bàn chân.
            logic41.river(c, t)
            logic41.crossing(c, t)
        else:
            facet(c, [(763, 1069), (877, 1069), (1295, 1690), (861, 1680)], "4899AC")
            for j in range(6):
                oval(c, 811 + j * 28, 1128 + j * 35, 47, 15, "544845")
        for i in range(14):
            imprint(c, 491 + i * 117, 1200 + (-1) ** i * 35, 0.94, 1.46)
        c.translate(1600, 0)
        cliff(c, u if n == 5 else 1, t)
        c.restore()
        if b.get("logic41"):
            logic41.basalt(c)  # sông khuất sau lớp đá tiền cảnh, không đâm vào nó
    elif n in (1, 7, 8, 9, 10, 11, 19):
        c.save()
        if n == 11:
            c.push_group()
        cliff(c, 1, t)
        if n == 11:
            c.pop_group_to_source()
            c.paint_with_alpha(1 - smooth(u))
        c.restore()
        if n in (8, 9):
            rect(c, 427, 938, 547, 213, D)
            if n == 8:
                label(c, "CAL ORCK’O", 701, 994, 39, W, "black", 498, "m")
                label(c, "BOLIVIA", 701, 1082, 78, Y, "black", 494, "m")
            else:
                imprint(c, 541, 1057, 1.27)
                label(c, "CHÂN TRƯỚC", 779, 997, 33, W, "black", 316, "m")
                label(c, "CHÂN SAU", 779, 1098, 33, Y, "black", 316, "m")
    elif n in (12, 13) and b.get("logic41"):
        # Khủng long đi trên dải bùn ven hồ; dấu chân chỉ in sau lưng chúng.
        logic41.mud_shore(c, t)
        d = 235 * smooth(u) if n == 12 else 235 + 1320 * u
        for j in range(2):
            k = 0.48 + 0.18 * j
            x0 = 1080 + j * 265
            y = logic41.shore_y(min(1160, max(-160, x0 - d))) + 58 + j * 70
            logic41.trail(c, x0 + 60, x0 - d, y - 4, 0.9 + 0.5 * j, phase=j)
            if b.get("subject") == "arthropleura":
                props25.arthropleura(c, x0 - d, y, 0.78 + 0.12 * j, t + j, facing=-1 if j == 0 else 1, walk=u)
            else:
                animal(c, x0 - d, y, k, t + j, d)
    elif n in (12, 13):
        d = 235 * smooth(u) if n == 12 else 235 + 1320 * u
        for j in range(2):
            k = 0.48 + 0.18 * j
            if b.get("subject") == "arthropleura":
                props25.arthropleura(c, 1080 + j * 265 - d, 1035 + j * 117, 0.78 + 0.12 * j, t + j, facing=-1 if j == 0 else 1, walk=u)
            else:
                animal(c, 1080 + j * 265 - d, 1035 + j * 117, k, t + j, d)
        for i in range(5):
            imprint(c, 486 + i * 121, 1226 + (-1) ** i * 20, 0.68, -pi / 2)
    elif 14 <= n <= 18:
        k = (
            0
            if n < 16
            else (
                0.49 * smooth(u)
                if n == 16
                else 0.49 + 0.51 * smooth(u) if n == 17 else 1
            )
        )
        cover = (
            smooth(u) if n == 14 else 1 if n == 15 else 1 - smooth(u) if n == 16 else 0
        )
        if b.get("logic41"):
            # Lớp đá uốn và mọc lên từ đất, rung nhẹ khi đang bị ép; vách cuối hòa
            # vào đúng vách ở đầu tập để người xem nhận ra.
            c.save()
            if n in (16, 17):
                c.translate(3 * sin(t * 53) * sin(pi * min(1, u)), 2 * sin(t * 47))
            logic41.uplift(c, k, cover, t, show_label=True)
            c.restore()
            if n in (15, 16, 17):
                logic41.time_marker(c, t, smooth(u / 0.15) if n == 15 else 1 - smooth((u - 0.85) / 0.15) if n == 17 else 1)
            if n == 18:
                q = smooth((u - 0.35) / 0.5)
                if q > 0:
                    c.push_group()
                    cliff(c, 1, t)
                    c.pop_group_to_source()
                    c.paint_with_alpha(q)
        else:
            fold(c, k, cover, t)
    c.restore()


def scene(c, b, u, t):
    n = int(b["beat_id"][1:])
    h = 286 if n in (1, 5, 6, 7, 8, 9, 10, 11, 19, 20) else 230
    y = 1299
    target = (
        680,
        (
            1180 - 540 * smooth(u)
            if n == 5
            else 652 if n in (1, 6, 7, 8, 9, 10, 11, 17, 18, 19) else 1207
        ),
    )
    if n == 20:
        target = (205, 1322) if u < 0.32 else (75, 877)
    if b.get("logic41") and n == 4:
        # Băng suối bằng cách nhảy qua đá kê, không đi trên mặt nước.
        lift, _ = logic41.hop(215 + 520 + 1080 * smooth(u))
        y -= lift * h / 380 * 2.2
    return 215, y, h, target


def shoes(b, u):
    n = int(b["beat_id"][1:])
    if n not in (3, 4):
        return None
    if b.get("logic41") and n == 4:
        lift, q = logic41.hop(215 + 520 + 1080 * smooth(u))
        if q is not None:
            # Hai chân khép lại khi bật nhảy, duỗi ra đón viên đá.
            tuck = -16 * sin(pi * q)
            return dict(move="hop", air=lift, shoes=((6, tuck), (-6, tuck)))
    distance, cycles = (520, 8) if n == 3 else (1080, 17)
    steps = []
    for offset in (0, 0.5):
        q = (smooth(u) * cycles + offset) % 1
        steps.append(
            (
                distance * 380 / (230 * cycles) * (smooth(2 * q - 1) - q + 0.25),
                -27 * sin(pi * max(0, 2 * q - 1)) ** 2,
            )
        )
    return dict(move="run", air=0, shoes=steps)
