"""Staging and dialogue for the dinosaur commute. All times use the picture clock."""

from ink import smooth
from math import sin, pi
import herd33, map33


def prepare(beats):
    if len(beats) != 13 or any("dino" not in b for b in beats):
        raise ValueError("Expected dinosaur episode")
    for j, b in enumerate(beats):
        b["performance"]["acting29"] = (
            "panic",
            "doubt",
            "smug",
            "relief",
            "panic",
            "focus",
            "doubt",
            "focus",
            "focus",
            "doubt",
            "smug",
            "relief",
            "panic",
        )[j]
        b["transition"] = "cut" if j else "open"
        b["motion"] = "locked" if 8 <= j <= 11 else "portrait"
        b["commute33"] = True
        b["wide34"] = b["performance"].get("fmt") == "short"


def camera(b, u):
    n = int(b["beat_id"][1:])
    if b.get("wide34"):
        z = {
            1: 1 + 0.045 * (1 - smooth(u / 0.6)),
            3: 1 + 0.045 * smooth(u),
            5: 1 + 0.045 * smooth(u / 0.28),
            6: 1.05,
            13: 1 + 0.06 * smooth(u),
        }.get(n, 1)
        return z, (19 - 38 * smooth(u) if n == 6 else 0), -248 * (z - 1), 0
    if 9 <= n <= 12:
        return 1, 0, 0, 0
    a = smooth(u)
    z = {
        1: 1 + 0.09 * smooth(u / 0.36),
        2: 1 + 0.09 * (1 - a),
        3: 1 + 0.11 * a,
        4: 1.08 - 0.075 * a,
        5: 1 + 0.07 * smooth(u / 0.31),
        6: 1.09,
        7: 1 + 0.08 * a,
        8: 1,
        13: 1.04 + 0.07 * smooth((u - 0.64) / 0.25),
    }[n]
    return z, (50 - 100 * a if n == 6 else 0), -300 * (z - 1), 0


def scene(c, b, u, t):
    n = int(b["beat_id"][1:])
    if 9 <= n <= 12:
        map33.draw(c, b, u, t)
    else:
        herd33.draw(c, b, u, t)
    if b.get("wide34"):
        h = {
            1: 175,
            2: 175,
            3: 229,
            4: 190,
            5: 249,
            6: 196,
            7: 181,
            8: 182,
            13: 292,
        }.get(n, 305)
        x = 204 if n < 9 else 247
        y = 1286
        if n == 4:
            x += 68 * smooth((u - 0.44) / 0.33)
        if n == 5:
            x += 68 * (1 - smooth(u / 0.32))
        if n == 6:
            x += 428 * smooth(u)
            y -= 12 * abs(sin(10 * pi * u))
        return x, y, h, (585, 929 if n >= 9 else 644)
    x, y, h = 265, 1268, 454
    if n == 6:
        x = 194 + 189 * smooth(u)
        y -= abs(sin(10 * pi * u)) * 15
    if n in (1, 3, 5, 13):
        h = 495
    if n == 4:
        x += 74 * smooth((u - 0.52) / 0.32)
    if n == 5:
        x += 74 * (1 - smooth(u / 0.27))
    return x, y, h, (692, 974 if n in (5, 7, 9, 10, 11, 12, 13) else 736)


def dialogue(b, u):
    if b["beat_id"] == "b13":
        text = next(
            s
            for end, s in (
                (0.17, "Điện thoại reo…"),
                (0.35, "“Em tới công ty chưa?”"),
                (0.61, "“Dạ, em còn kẹt ở đuôi đàn.”"),
                (0.82, "“Vậy họp qua điện thoại đi.”"),
                (1.1, b["caption"]),
            )
            if u < end
        )
        return dict(b, caption=text)
    if b["beat_id"] == "b05" and u > 0.64:
        return dict(b, caption="Rồi tới con thứ ba…")
    return b
