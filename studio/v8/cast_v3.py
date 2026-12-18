"""Dàn nhân vật phụ V3 (PNG đã khóa) · chuyển động dùng chung.

Chỉ dùng phép biến đổi được phép trong characters/cast_v3/source/ASSET_MANIFEST.json:
dịch chuyển, phóng to/thu nhỏ ĐỒNG TỶ LỆ, xoay nhẹ toàn thân, lật ngang, bóng tiếp xúc.
Không kéo giãn một chiều, không warp, không vẽ lại.

draw(c, cid, action, u, x, y, height_px, facing=1, t=0.0, target=None)
  c: cairo Context · u: 0..1 tiến trình cảnh · (x, y): điểm chạm đất giữa hai chân
  height_px: chiều cao nhân vật trên màn · facing: 1 = hướng như PNG, -1 = lật
  t: giây tuyệt đối (cho nhịp thở không reset giữa cảnh)
"""
from functools import lru_cache
from math import sin, cos, pi, exp, radians
from pathlib import Path
import json
import cairocffi as cairo

ROOT = Path(__file__).resolve().parents[2] / "characters" / "cast_v3"
SPEC = json.loads((ROOT / "cast_v3.json").read_text(encoding="utf-8"))
CAST = SPEC["characters"]
ACTIONS = SPEC["actions"]


@lru_cache(maxsize=None)
def surface(cid):
    return cairo.ImageSurface.create_from_png(str(ROOT / CAST[cid]["file"]))


def _ease(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def _hop(v):  # 0..1 → arc 0..1..0
    return sin(pi * max(0.0, min(1.0, v)))


def pose(cid, action, u, t=0.0):
    """Trả về (dx, dy, rot_deg, scale, flip_mid) theo đơn vị chiều cao nhân vật."""
    if action not in ACTIONS:
        raise ValueError(f"HOLD cast_v3: action '{action}' không có trong cast_v3.json")
    quad = CAST[cid]["kind"] == "quadruped"
    breath = 1 + 0.008 * sin(2 * pi * 0.35 * t + hash(cid) % 7)
    dx = dy = rot = 0.0
    sc = breath
    flip_mid = False
    if action == "idle":
        dy = 0.004 * sin(2 * pi * 0.35 * t)
    elif action == "walk":  # bước đều, nhún mỗi bước, tiến 0.9 chiều cao mỗi cảnh
        steps = 4 if not quad else 7
        ph = u * steps
        dy = 0.022 * abs(sin(pi * ph))
        rot = (2.2 if not quad else 3.0) * sin(pi * ph)
        dx = 0.9 * u
    elif action == "run" or action == "scamper":
        steps = 8 if not quad else 12
        ph = u * steps
        dy = 0.05 * abs(sin(pi * ph))
        rot = 5 + 3 * sin(2 * pi * ph)
        dx = 2.0 * u
    elif action == "talk":  # gật nhẹ theo nhịp nói
        rot = 2.0 * sin(2 * pi * 2.2 * t) * (0.6 + 0.4 * sin(2 * pi * u))
        dy = 0.006 * abs(sin(2 * pi * 2.2 * t))
    elif action == "nod":
        rot = 6 * _hop((u * 2) % 1) * (1 if u < 0.9 else 0)
    elif action == "lean_in":  # nghiêng người về mục tiêu rồi giữ
        rot = 7 * _ease(u / 0.35)
        dx = 0.03 * _ease(u / 0.35)
    elif action == "surprise":  # giật lùi + bật nhẹ
        k = _ease(u / 0.15)
        dy = 0.08 * _hop(u / 0.3)
        rot = -8 * k * exp(-3 * u)
        dx = -0.05 * k
        sc = breath * (1 + 0.03 * _hop(u / 0.2))
    elif action == "jump":
        dy = 0.35 * _hop((u - 0.15) / 0.6)
        rot = -4 * _hop((u - 0.15) / 0.6)
    elif action == "celebrate":
        dy = 0.12 * abs(sin(pi * u * 3))
        rot = 6 * sin(2 * pi * u * 3)
    elif action == "turn":  # quay người: hạ thấp, lật ở giữa, nhấc lên — không bóp méo PNG
        dy = -0.015 * _hop(u)
        sc = breath * (1 - 0.03 * _hop(u))
        flip_mid = u >= 0.5
    elif action == "think":
        rot = -3 * _ease(u / 0.3) + 0.8 * sin(2 * pi * 0.5 * t)
    elif action == "shiver":  # rung nhỏ, sợ/lạnh
        dx = 0.006 * sin(2 * pi * 14 * t)
        rot = 1.2 * sin(2 * pi * 11 * t)
    elif action == "sniff":  # Bíp: chúi đầu đánh hơi
        rot = 6 * _hop((u * 3) % 1)
        dx = 0.02 * _hop((u * 3) % 1)
    elif action == "follow_vibration":  # Bíp: rung theo tín hiệu, bò tới
        dx = 0.6 * _ease(u) + 0.008 * sin(2 * pi * 18 * t)
        rot = 2.5 * sin(2 * pi * 9 * t)
        dy = 0.01 * abs(sin(2 * pi * 6 * t))
    elif action == "alert":  # Bíp: đứng khựng, rướn lên
        dy = 0.04 * _ease(u / 0.2)
        rot = -5 * _ease(u / 0.2)
        dx = 0.004 * sin(2 * pi * 20 * t) * (1 - _ease(u / 0.5))
    return dx, dy, rot, sc, flip_mid


def draw(c, cid, action, u, x, y, height_px, facing=1, t=0.0, shadow=True):
    spec = CAST[cid]
    s = surface(cid)
    w, h = s.get_width(), s.get_height()
    dx, dy, rot, sc, flip_mid = pose(cid, action, u, t)
    f = -facing if flip_mid else facing
    k = height_px / h * sc
    px = x + dx * height_px * facing
    py = y - dy * height_px
    if shadow and spec.get("shadow", True):  # bóng tiếp xúc co lại khi nhảy lên
        r = w * k * 0.38 * (1 - min(0.6, dy * 2.5))
        c.save(); c.translate(px, y); c.scale(1, 0.14)
        c.arc(0, 0, max(r, 1), 0, 2 * pi); c.set_source_rgba(0.04, 0.06, 0.1, 0.28 * (1 - min(0.5, dy * 2)))
        c.fill(); c.restore()
    c.save()
    c.translate(px, py)
    c.rotate(radians(rot) * f)  # xoay quanh điểm chạm đất
    c.scale(k * f, k)            # đồng tỷ lệ; f chỉ lật ngang
    ax = spec.get("anchor_x", 0.5) * w
    c.set_source_surface(s, -ax, -h)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    c.restore()
    return px, py
