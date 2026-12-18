"""One continuous driving curve for staging, light, surface response and sound."""

from math import sin, cos, isfinite
import cairocffi as ca
from ink import smooth, rgb, dot, line
from light16 import Key
import crater20, reef20
import color21

SETS = {"crater": crater20, "reef": reef20}
SETS.update(color21.SETS)


def prepare(beats):
    prev = None
    soot = 0
    for b in beats:
        place = b["place"]
        if place in SETS:
            level = b.get("level")
            if (
                type(level) not in (int, float)
                or not isfinite(level)
                or not 0 <= level <= 1
            ):
                raise ValueError("Expected world level in [0,1]")
            start = prev["level"] if prev and prev["place"] == place else level
            b["level_from"] = start
            b["soot_from"] = soot
            if place == "crater":
                soot = min(
                    1,
                    soot
                    + 0.08
                    * (start + level)
                    * (b["end_exclusive"] - b["start_frame"])
                    / 30,
                )
            else:
                soot = 0
            b["soot"] = soot
        prev = b
    color21.prepare(beats)


def sample(b, u):
    return b["level_from"] + (b["level"] - b["level_from"]) * smooth(u)


def key(c, place, v):
    if place == "reef":
        return Key(c.user_to_device(360, 450), rgb("91F6FF"), 0.78, 0.105)
    tint = tuple(a + (b - a) * v for a, b in zip(rgb("A5C4FF"), rgb("FF9244")))
    return Key(c.user_to_device(760, 850), tint, 0.38 + 0.62 * v, 0.155)


def stance(place, v, t):
    if place in color21.SETS:
        return color21.stance(place, v, t)
    if place == "reef":
        return 350 + 125 * v, v * (13 + 2.5 * sin(t * 3.1)), (780, 925)
    return 350 - 38 * v, -v * (7 + 1.8 * sin(t * 18)), (760, 850)


def contact(actor, b, t, u, v):
    pen = ca.Context(actor.layer)
    pen.set_operator(ca.OPERATOR_ATOP)
    for x, y, r in actor.anchors.values():
        pen.rectangle(0, 0, actor.layer.get_width(), actor.layer.get_height())
        pen.new_sub_path()
        pen.arc_negative(x, y, 1.5 * r + 3, 6.283185307179586, 0)
        pen.clip()
    x, y, h = actor.feet
    pen.translate(x - actor.xy[0], y - actor.xy[1])
    pen.scale(h / 380, h / 380)
    if b["place"] in color21.SETS:
        return color21.touch(pen, b, t, u, v)
    if b["place"] == "crater":
        soot = b["soot_from"] + (b["soot"] - b["soot_from"]) * smooth(u)
        for j in range(45):
            dot(
                pen,
                ((j * 71) % 190) - 95,
                -36 - (j * 23) % 46,
                1.3 + j % 3,
                "462F38",
                0.64 * soot,
            )
        for j in range(2):
            line(pen, [(12 + j * 8, -31), (94, -48 - j * 13)], "FF7940", 5, 0.56 * v)
    else:
        for j in range(6):
            yy = -((t * 38 + j * 66) % 396)
            line(
                pen,
                [
                    (i, yy + 9 * sin(0.035 * i + 2 * t + j) - i * 0.18)
                    for i in range(-210, 231, 10)
                ],
                "BFFFFB",
                4,
                0.19 + 0.13 * v,
            )
