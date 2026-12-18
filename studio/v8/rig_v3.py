"""Rig khối cho nhân vật phụ V3 (bắt đầu với Bíp).

Mỗi khối là PNG tách từ asset khóa, xoay quanh khớp, theo cây cha–con trong <id>_rig.json.
draw(c, cid, action, u, x, y, height_px, facing=1, t=0) — (x, y) là điểm chạm đất.
"""
from functools import lru_cache
from math import sin, pi, radians, exp
from pathlib import Path
import json
import cairocffi as cairo

RIG = Path(__file__).resolve().parents[2] / "characters" / "cast_v3" / "rig"


@lru_cache(maxsize=None)
def rig(cid):
    r = json.loads((RIG / f"{cid}_rig.json").read_text(encoding="utf-8"))
    r["surf"] = {k: cairo.ImageSurface.create_from_png(str(RIG / p["file"])) for k, p in r["parts"].items()}
    return r


def _e(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def _arc(v):
    return sin(pi * max(0.0, min(1.0, v)))


# ---------------------------------------------------------------- Bíp
BIP_ACTIONS = ("idle", "walk", "scamper", "talk", "sniff", "follow_vibration", "alert", "surprise",
               "happy", "jump", "turn", "shiver")


def bip_pose(action, u, t):
    """Góc (độ) từng khớp + dịch thân (đơn vị px ảnh gốc)."""
    j = dict(body=0.0, head=0.0, jaw=0.0, tail=0.0, leg_front=0.0, leg_front_far=0.0, leg_back=0.0, leg_back_far=0.0)
    lift = 0.0
    bx = 0.0
    breath = sin(2 * pi * 0.4 * t)
    j["head"] = 1.2 * breath
    j["tail"] = 4 * sin(2 * pi * 0.7 * t)
    flip = False
    if action == "idle":
        pass
    elif action in ("walk", "scamper"):
        f = 1.6 if action == "walk" else 3.2
        ph = 2 * pi * f * t
        a = 9 if action == "walk" else 11
        # dáng đi 4 chân: chéo đối xứng (trước-gần cùng pha sau-xa)
        j["leg_front"] = a * sin(ph)
        j["leg_back_far"] = a * sin(ph)
        j["leg_front_far"] = -a * sin(ph)
        j["leg_back"] = -a * sin(ph)
        lift = 10 * abs(sin(ph))
        j["body"] = 1.5 * sin(2 * ph)
        j["head"] = 3 * sin(2 * ph + .6)
        j["tail"] = 9 * sin(ph + 1.2)
    elif action == "talk":
        j["jaw"] = 9 * abs(sin(2 * pi * 3.1 * t)) * (0.5 + 0.5 * abs(sin(2 * pi * 0.9 * t)))
        j["head"] = 3 * sin(2 * pi * 1.4 * t)
        j["tail"] = 8 * sin(2 * pi * 1.2 * t)
    elif action == "sniff":
        k = _arc((u * 3) % 1)
        j["head"] = 10 * k
        j["jaw"] = 2 * abs(sin(2 * pi * 8 * t)) * k
        j["body"] = -2 * k
        j["tail"] = 10 * sin(2 * pi * 2 * t)
    elif action == "follow_vibration":
        ph = 2 * pi * 2.4 * t
        for leg, s in (("leg_front", 1), ("leg_back_far", 1), ("leg_front_far", -1), ("leg_back", -1)):
            j[leg] = 7 * s * sin(ph)
        j["head"] = -6 + 2 * sin(2 * pi * 9 * t)
        j["tail"] = 10 * sin(2 * pi * 6 * t)          # đuôi tia sét rung theo tín hiệu
        lift = 4 * abs(sin(ph))
        bx = 0
    elif action == "alert":
        k = _e(u / .2)
        j["head"] = 3.5 * k
        j["tail"] = -8 * k + 2 * sin(2 * pi * 14 * t) * k
        j["body"] = 1.5 * k
        lift = 14 * k
    elif action == "surprise":
        k = _arc(u / .35)
        j["jaw"] = 16 * _e(u / .12)
        j["head"] = 6 * k
        j["tail"] = -9 * k
        lift = 40 * k
        for leg in ("leg_front", "leg_front_far"):
            j[leg] = -8 * k
        for leg in ("leg_back", "leg_back_far"):
            j[leg] = 8 * k
    elif action == "happy":
        j["jaw"] = 6 + 3 * sin(2 * pi * 2 * t)
        j["tail"] = 12 * sin(2 * pi * 3 * t)
        j["head"] = 4 * sin(2 * pi * 1.5 * t)
        lift = 12 * abs(sin(2 * pi * 1.5 * t))
    elif action == "jump":
        k = _arc((u - .15) / .6)
        crouch = _arc(u / .18) + _arc((u - .75) / .2)
        lift = 160 * k - 12 * crouch
        for leg in ("leg_front", "leg_front_far"):
            j[leg] = -9 * k
        for leg in ("leg_back", "leg_back_far"):
            j[leg] = 9 * k
        j["tail"] = -12 * k
        j["head"] = 6 * k
        j["body"] = -4 * k
    elif action == "turn":
        flip = u >= .5
        lift = -8 * _arc(u)
        j["head"] = -6 * _arc(u)
    elif action == "shiver":
        j["body"] = 1.2 * sin(2 * pi * 13 * t)
        j["head"] = 2 * sin(2 * pi * 11 * t)
        j["tail"] = -8 + 3 * sin(2 * pi * 16 * t)
        j["jaw"] = 2 * abs(sin(2 * pi * 12 * t))
    else:
        raise ValueError(f"HOLD rig_v3: Bíp chưa có động tác '{action}'")
    return j, lift, bx, flip


def _mouth(c, line, opening):
    """Miệng mở theo nét cười: mép trên là nét cười, mép dưới võng xuống; viền mực như asset."""
    d = min(opening, 18) * 2.4
    n = len(line)
    low = [(x, y + d * sin(pi * i / (n - 1)) ** 0.8) for i, (x, y) in enumerate(line)]
    c.new_path()
    c.move_to(*line[0])
    for x, y in line[1:]:
        c.line_to(x, y)
    for x, y in reversed(low):
        c.line_to(x, y)
    c.close_path()
    c.set_source_rgb(0.20, 0.05, 0.12)
    c.fill_preserve()
    c.save(); c.clip()
    mx = (line[1][0] + line[-2][0]) / 2
    c.arc(mx, line[2][1] + d * 1.05, max(d * .55, 1), 0, 2 * pi)
    c.set_source_rgb(0.93, 0.45, 0.52); c.fill()
    c.restore()
    c.new_path()
    c.move_to(*line[0])
    for x, y in line[1:]:
        c.line_to(x, y)
    for x, y in reversed(low):
        c.line_to(x, y)
    c.close_path()
    c.set_source_rgb(0.02, 0.02, 0.03)
    c.set_line_width(10); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


POSES = {"bip": (bip_pose, BIP_ACTIONS)}


def draw(c, cid, action, u, x, y, height_px, facing=1, t=0.0, shadow=True):
    r = rig(cid)
    W, H = r["size"]
    j, lift, bx, flip = POSES[cid][0](action, u, t)
    f = -facing if flip else facing
    k = height_px / H
    if shadow:
        rr = W * k * .4 * (1 - min(.6, lift / 300))
        c.save(); c.translate(x, y); c.scale(1, .13); c.arc(0, 0, rr, 0, 2 * pi)
        c.set_source_rgba(.04, .06, .1, .26); c.fill(); c.restore()
    parts = r["parts"]

    def chain(name):  # áp biến đổi từ gốc xuống khối này
        p = parts[name]
        if p["parent"]:
            chain(p["parent"])
        px, py = p["pivot"]
        c.translate(px, py); c.rotate(radians(-j.get(name, 0.0))); c.translate(-px, -py)

    c.save()
    c.translate(x + bx * k * facing, y - lift * k)
    c.scale(k * f, k)
    c.translate(-W / 2, -H)
    for name in r["order"]:
        c.save()
        chain(name)
        c.set_source_surface(r["surf"][name], 0, 0)
        c.get_source().set_filter(cairo.FILTER_GOOD)
        c.paint()
        if name == r.get("mouth", {}).get("parent") and j.get("jaw", 0) > 0.4:
            _mouth(c, r["mouth"]["line"], j["jaw"])
        c.restore()
    c.restore()
