"""Color script for the world plane only. Preserve foreground and type."""

from math import sin
import cairocffi as ca
from ink import rgb, smooth, dot, line
from light16 import Key
import desert21, ice21, jungle21, city21, cave21, planet21

SETS = dict(
    desert=desert21,
    ice=ice21,
    jungle=jungle21,
    city=city21,
    cave=cave21,
    planet=planet21,
)
# Local source, translucent midtone, focal point, ground response.
PALETTE = {
    "desert": ("FFE097", "A65138", 780, 730, "sand"),
    "ice": ("D0FFFF", "416CBB", 780, 730, "snow"),
    "jungle": ("A5FFBC", "065947", 770, 790, "rain"),
    "city": ("FF97DA", "343686", 770, 790, "neon"),
    "cave": ("76F7FC", "342164", 765, 780, "crystal"),
    "planet": ("B7FFC8", "582583", 765, 780, "aurora"),
}
TONES = {
    "curious": ("715ADA", 0.10),
    "uneasy": ("161F52", 0.24),
    "tense": ("451737", 0.26),
    "discovery": ("55EEF2", 0.13),
    "relief": ("FFBF75", 0.14),
    "quiet": ("182949", 0.12),
}
DEFAULT = dict(
    hook="curious",
    setup="uneasy",
    detail="quiet",
    turn="tense",
    explain="discovery",
    payoff="relief",
)


def prepare(beats):
    last = None
    residue = 0
    for b in beats:
        if b["place"] not in SETS:
            last = None
            continue
        same = last and last["place"] == b["place"]
        tone = b.get("emotion", DEFAULT[b["role"]])
        if tone not in TONES:
            raise ValueError("Unknown emotion")
        if not same:
            residue = 0
        b["emotion"] = tone
        b["tone_from"] = last["emotion"] if same else tone
        b["residue_from"] = residue
        d = (b["end_exclusive"] - b["start_frame"]) / 30
        residue = min(1, residue + 0.15 * d * (b["level_from"] + b["level"]))
        b["residue"] = residue
        last = b


def grade(c, b, u, v):
    source, base, x, y, _ = PALETTE[b["place"]]
    k = smooth(u / 0.42)
    a, p = TONES[b["tone_from"]]
    z, q = TONES[b["emotion"]]
    tint = tuple(i + (j - i) * k for i, j in zip(rgb(a), rgb(z)))
    weight = p + (q - p) * k
    import palette
    if b.get("set") in palette.ADOPTED:
        weight *= 0.35   # set đã vẽ theo palette.py: chỉ phủ nhẹ cảm xúc, giữ màu bảng chung
    g = ca.LinearGradient(0, 360, 0, 1490)
    for s, col, m in [
        (0, tint, 0.42),
        (0.35, tint, 1),
        (0.76, rgb(base), 0.5),
        (1, rgb(base), 0.19),
    ]:
        g.add_color_stop_rgba(s, *col, m * weight)
    c.save()
    c.set_source(g)
    c.paint()
    c.restore()
    strength = (
        0.94 - 0.38 * v
        if b["place"] in ("desert", "ice", "jungle")
        else 0.34 + 0.65 * v
    )
    return Key(
        c.user_to_device(x, y),
        tuple(0.81 * i + 0.19 * j for i, j in zip(rgb(source), tint)),
        strength,
        0.125,
    )


def stance(place, v, t):
    _, _, x, y, _ = PALETTE[place]
    lean = {
        "desert": -12 + 2 * sin(9 * t),
        "ice": 3.8 * sin(24 * t),
        "jungle": 6 + 2 * sin(6 * t),
        "city": -4,
        "cave": 6,
        "planet": -7,
    }[place]
    return 368 + v * (37 if place == "desert" else 0), lean * v, (x, y)


def touch(pen, b, t, u, v):
    col, _, _, _, kind = PALETTE[b["place"]]
    wet = b["residue_from"] + (b["residue"] - b["residue_from"]) * smooth(u)
    if kind in ("sand", "snow", "rain"):
        color = dict(sand="A85D2E", snow="F5FFFF", rain="73D3FF")[kind]
        for j in range(38):
            x = j * 73 % 184 - 92
            y = -34 - j * 13 % 58
            if kind == "rain":
                y -= 32 * ((j * 0.23 - t * 1.2) % 1)
                line(pen, [(x, y), (x - 2, y + 9)], color, 2.8, 0.78 * wet)
            else:
                dot(pen, x, y, 1.5 + j % 3, color, 0.82 * wet)
    else:
        for j in range(3):
            y = -35 - 19 * j + 5 * sin(3 * t + j)
            line(pen, [(28, y), (112, y - 24)], col, 3 + j, 0.54 * v)
