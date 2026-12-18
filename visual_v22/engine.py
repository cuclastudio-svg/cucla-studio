"""Bộ dựng hình V2.2 (clip ngắn 9:16): ảnh pose tĩnh + chuyển động có lý do.

Luật chủ kênh 16/12/2026, kiểm bằng code:
- mỗi nhân vật cử động tối đa MỘT lần cho mỗi câu nói rồi giữ nguyên dáng; không thở/nhún/chớp mắt lặp;
- Cục Lạ không lật ảnh để giả góc (chỉ Bíp được lật ngang theo ASSET_MANIFEST của cast_v3);
- nhân vật phải có mặt, đứng đúng mặt tiếp xúc, lún thì bị cát che thật.
Không có cơ chế quay về rig cũ. Chữ, phụ đề, logo dùng chung road35.ui để giữ nhận diện kênh.
"""
from functools import lru_cache
from hashlib import blake2b
from math import pi, sin, cos, tau
from pathlib import Path
import json, random, re, sys

import cairocffi as ca
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "studio/v8")) if p not in sys.path]
SETUP = "cucla_v22"
INK = (11 / 255, 14 / 255, 22 / 255)
MOVES = {"hold", "hop", "enter_left", "enter_right", "sink", "rise", "shake", "lean_back", "pop"}
PROP_MOVES = {"hold", "rise", "drop", "pop", "enter_right"}
FX = {"rings", "tank", "density", "grains", "level", "uparrow", "water_in", "tide", "burst"}


@lru_cache(1)
def bank():
    m = json.loads((ROOT / "visual_v22/manifest.json").read_text(encoding="utf-8"))
    return {k: {r["id"]: r for r in m[k]} for k in ("poses", "backgrounds", "props")}


def is_v22(x):
    return x.get("visual_setup") == SETUP


def sentences(text):
    return max(1, len([s for s in re.split(r"[.!?…]+(?:\s|$)", text) if s.strip()]))


def require(ok, msg):
    if not ok:
        raise ValueError("HOLD V2.2: " + msg)


def validate(data):
    """Kiểm kế hoạch hình của mọi cảnh trước khi tốn giọng/dựng."""
    b_ = bank()
    require(data.get("format") != "longform", "bộ dựng mới hiện chỉ nhận clip ngắn 9:16")
    bip = 0
    for i, b in enumerate(data["beats"], 1):
        v, tag = b.get("v22"), b.get("beat_id") or f"b{i:02}"
        require(isinstance(v, dict), f"{tag} thiếu khối v22 (scene, actors)")
        bg = b_["backgrounds"].get(v.get("scene"))
        require(bg and bg["native_aspect"] == "9:16", f"{tag} cảnh '{v.get('scene')}' chưa có bản 9:16")
        require(b.get("scene_ids") == [v["scene"]], f"{tag} scene_ids phải trùng v22.scene")
        n = sentences(b["spoken"])
        ids = [a.get("id") for a in v.get("actors", [])]
        require(ids.count("cucla") == 1 and len(ids) == len(set(ids)) and set(ids) <= {"cucla", "bip"}, f"{tag} cần đúng một Cục Lạ, tối đa một Bíp")
        bip += "bip" in ids
        for a in v["actors"]:
            for p in (a.get("pose"), a.get("next")):
                if p is not None:
                    require(p in b_["poses"] and b_["poses"][p]["actor"] == a["id"], f"{tag} chưa có pose '{p}' của {a['id']}")
            require(a.get("move", "hold") in MOVES, f"{tag} động tác lạ {a.get('move')}")
            require(not (a["id"] == "cucla" and a.get("flip")), f"{tag} không lật ảnh Cục Lạ; dùng pose đúng góc")
            moves = (a.get("move", "hold") != "hold") + (a.get("next") is not None)
            require(moves <= n, f"{tag} {a['id']} cử động {moves} lần cho {n} câu (tối đa 1 lần/câu)")
        for p in v.get("props", []):
            require(p.get("id") in b_["props"] and p.get("move", "hold") in PROP_MOVES, f"{tag} đạo cụ lạ {p}")
        for f in v.get("fx", []):
            require(f.get("kind") in FX, f"{tag} hiệu ứng lạ {f}")
    require(bip * 2 >= len(data["beats"]) or data.get("bip_reason"), "clip ngắn cần Bíp ở ít nhất nửa số cảnh (hoặc ghi bip_reason)")
    return True


# ---------- ảnh
@lru_cache(160)
def sprite(kind, sid, height):
    r = bank()[kind][sid]
    im = Image.open(ROOT / r["file"]).convert("RGBA")
    w = max(1, round(im.width * height / im.height))
    im = im.resize((w, height), Image.LANCZOS)
    a = im.getchannel("A")
    bands = [Image.composite(c, Image.new("L", im.size), a) for c in im.split()[:3]]  # nhân alpha
    from PIL import ImageChops
    pre = [ImageChops.multiply(c, a) for c in bands]
    raw = bytearray(Image.merge("RGBA", (pre[2], pre[1], pre[0], a)).tobytes())
    return ca.ImageSurface.create_for_data(raw, ca.FORMAT_ARGB32, w, height, w * 4), w


@lru_cache(12)
def plate(sid):
    im = Image.open(ROOT / bank()["backgrounds"][sid]["file"]).convert("RGB")
    require(im.size == (1080, 1920), "nền phải 1080x1920 " + sid)
    b, g, r = im.getchannel("B"), im.getchannel("G"), im.getchannel("R")
    raw = bytearray(Image.merge("RGBA", (b, g, r, Image.new("L", im.size, 255))).tobytes())
    return ca.ImageSurface.create_for_data(raw, ca.FORMAT_RGB24, 1080, 1920, 4320)


def ease(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def stroke(c, pts, col, w, close=False):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    if close:
        c.close_path()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke()


def fill(c, pts, col, w=0, a=1):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path(); c.set_source_rgba(*col, a)
    if w:
        c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()
    else:
        c.fill()


def oval(c, x, y, rx, ry, col, w=0, a=1):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, tau); c.restore()
    c.set_source_rgba(*col, a)
    if w:
        c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()
    else:
        c.fill()


# ---------- nhân vật
DUR = {"hop": .42, "enter_left": .8, "enter_right": .8, "sink": .9, "rise": .8, "shake": .5, "lean_back": .7, "pop": .3}


def motion(a, sec, dur, h):
    """(dx, dy, xoay độ, scale, pose) tại giây sec; đúng một lần rồi đứng yên."""
    mv = a.get("move", "hold")
    t0 = a.get("at", .12) * dur
    k = (sec - t0) / min(DUR.get(mv, 1), max(.2, dur - t0))
    q = max(0.0, min(1.0, k)); e = ease(q)
    dx = dy = rot = 0.0; sc = 1.0
    if mv == "hop":
        dy = -.11 * h * sin(pi * q)
    elif mv == "enter_left":
        dx = -(a["x"] + .5 * h) * (1 - e)
    elif mv == "enter_right":
        dx = (1080 - a["x"] + .6 * h) * (1 - e)
    elif mv == "sink":
        dy = -a.get("by", .16) * h * (1 - e)
    elif mv == "rise":
        dy = a.get("by", .16) * h * (1 - e)
    elif mv == "shake":
        dx = .018 * h * sin(q * 6 * tau / 2) * (1 - q)
    elif mv == "lean_back":
        rot = -a.get("deg", 9) * e
    elif mv == "pop":
        sc = 1 + .07 * sin(pi * q)
    pose = a["pose"]
    if a.get("next") and sec >= a.get("next_at", .5) * dur:
        pose = a["next"]
    return dx, dy, rot, sc, pose


def actor(c, a, sec, dur):
    h = a.get("h", 620 if a["id"] == "cucla" else 330)
    dx, dy, rot, sc, pose = motion(a, sec, dur, h)
    r = bank()["poses"][pose]
    unit = h / (232 if a["id"] == "cucla" else 180)      # cùng thang đo cho mọi pose của nhân vật
    height = round(r["size"][1] / r["px_per_unit"] * unit)
    img, w = sprite("poses", pose, height)
    ax, ay = (v * height / r["size"][1] for v in r["contact_anchor_px"])
    x, y = a["x"] + dx, a["y"] + dy
    sand = a.get("sand")                                   # cao độ mặt cát khi bị lún
    f = -1 if a.get("flip") else 1
    if not sand and a.get("shadow", True):
        s = 1 - min(.5, abs(min(0, dy)) / h * 2) if a.get("move") == "hop" else 1
        oval(c, x, a["y"] - 2, w * .36 * s, 15 * s, (.10, .12, .18), a=.30 * s)
    if sand:
        rx = a.get("pit_w", .30 * h)
        oval(c, x, sand, rx, rx * .20, rgb("#6E5B40"), 5)
    c.save()
    if sand:                                               # cát che thật: cắt theo mép elip
        c.new_path(); c.rectangle(-400, -400, 1900, sand + 400)
        c.save(); c.translate(x, sand); c.scale(rx * .86, rx * .13); c.new_sub_path(); c.arc(0, 0, 1, 0, pi); c.restore()
        c.clip()
    c.translate(x, y); c.rotate(rot * pi / 180); c.scale(f * sc, sc)
    c.set_source_surface(img, -ax, -ay); c.get_source().set_filter(ca.FILTER_GOOD); c.paint()
    c.restore()
    if sand:
        c.save(); c.translate(x, sand); c.scale(1, .20); c.new_path(); c.arc(0, 0, rx, .12, pi - .12); c.restore()
        c.set_source_rgb(*rgb("#D9C7A2")); c.set_line_width(9); c.stroke()
    px0, py0 = (x - ax if f > 0 else x - (w - ax)), y - ay
    return dict(id=a["id"], pose=pose, box=[px0, py0, px0 + w, min(py0 + height, sand or 1e9)], vis=(min(py0 + height, sand or 1e9) - py0) / height)


def prop(c, p, sec, dur, reveal):
    if p.get("on_reveal") and sec < reveal:
        return
    t0 = reveal if p.get("on_reveal") else p.get("at", .15) * dur
    q = ease((sec - t0) / .55) if p.get("move", "hold") != "hold" else 1
    r = bank()["props"][p["id"]]
    hh = round(p["w"] * r["size"][1] / r["size"][0])
    img, w = sprite("props", p["id"], hh)
    x, y = p["x"], p["y"]
    mv = p.get("move")
    if mv == "rise":
        y += p.get("by", 160) * (1 - q)
    elif mv == "drop":
        y -= p.get("by", 400) * (1 - q)
    elif mv == "enter_right":
        x += (1080 - x + w) * (1 - q)
    c.save(); c.translate(x, y)
    if mv == "pop":
        c.scale(max(.01, q * (1 + .12 * sin(pi * q))), max(.01, q * (1 + .12 * sin(pi * q))))
    c.set_source_surface(img, -w / 2, -hh); c.paint(); c.restore()


# ---------- hiệu ứng minh họa (chạy một lần rồi giữ)
def effect(c, f, sec, dur, reveal):
    import ink
    k = f["kind"]; x, y = f.get("x", 540), f.get("y", 1000)
    if f.get("on_reveal") and sec < reveal:
        return
    t0 = reveal if f.get("on_reveal") else f.get("at", .1) * dur
    q = ease((sec - t0) / f.get("take", 1.0))
    if k == "rings":
        for i in range(3):
            g = q * 3 - i * .6
            if 0 < g:
                g = min(1, g); r = (60 + 85 * i) * (.5 + .5 * g)
                c.save(); c.translate(x, y); c.scale(1, f.get("flat", .28)); c.new_path(); c.arc(0, 0, r, 0, tau); c.restore()
                c.set_source_rgba(1, .80, 0, .95 - .22 * i); c.set_line_width(9 - 2 * i); c.stroke()
    elif k == "tank":          # bể cát + bi nhôm; level 0..1: bi chìm tới đâu
        w, h = 400, 330; a, z = f.get("from", 0), f.get("to", 0)
        fill(c, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], rgb("#DCECEF"), 0, .55)
        top = y - 205
        wob = 9 * sin(q * 5 * tau) * (1 - q) if f.get("shake") else 0
        fill(c, [(x - w / 2, top + wob), (x, top - wob), (x + w / 2, top + wob), (x + w / 2, y), (x - w / 2, y)], rgb("#C9B48D"))
        fill(c, [(x - w / 2, y - 60), (x + w / 2, y - 60), (x + w / 2, y), (x - w / 2, y)], rgb("#AF9870"))
        r_ = random.Random(3)
        for _ in range(70):
            oval(c, x - w / 2 + 14 + r_.random() * (w - 28), top + 22 + r_.random() * 170, 3.5, 3, rgb("#8B775C"))
        if f.get("beads"):
            for i in range(3):
                bx = x - 118 + i * 118
                s = a + (z - a) * q
                by = top - 38 + 72 * s - (260 * (1 - ease((sec - t0 - i * .12) / .5)) if f.get("drop") else 0)
                img, _ = sprite("props", "bead", 84)
                c.save(); c.rectangle(x - w / 2, y - h - 420, w, h + 420); c.clip()
                c.set_source_surface(img, bx - 42, by - 42); c.paint()
                c.rectangle(bx - 60, top, 120, 120); c.clip()
                fill(c, [(x - w / 2, top), (x + w / 2, top), (x + w / 2, y), (x - w / 2, y)], rgb("#C9B48D"), 0, .62); c.restore()
        stroke(c, [(x - w / 2, top + wob), (x, top - wob), (x + w / 2, top + wob)], INK, 5)
        stroke(c, [(x - w / 2, y - h), (x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h)], INK, 9)
        stroke(c, [(x - w / 2 + 22, y - h + 24), (x - w / 2 + 22, y - 90)], (1, 1, 1), 7)
    elif k == "density":       # hai khối cùng cỡ, sức nặng khác nhau trên cân đòn
        tip = 40 * q; w = 160
        for sx, col, lab, num, d in ((-1, "#D7DEEA", "CƠ THỂ", "1", -tip), (1, "#C9B48D", "CÁT LÚN", "2", tip)):
            cx = x + sx * 165; yy = y - 150 + d
            stroke(c, [(x, y - 190), (cx, yy + 12)], INK, 13)
            fill(c, [(cx - w / 2, yy - w), (cx + w / 2, yy - w), (cx + w / 2, yy), (cx - w / 2, yy)], rgb(col), 8)
            fill(c, [(cx + w / 2 - 34, yy - w + 4), (cx + w / 2 - 4, yy - w + 4), (cx + w / 2 - 4, yy - 4), (cx + w / 2 - 34, yy - 4)], (0, 0, 0), 0, .13)
            fill(c, [(cx - 95, yy), (cx + 95, yy), (cx + 78, yy + 18), (cx - 78, yy + 18)], rgb("#5B6672"), 6)
            ink.label(c, num, cx, yy - 98, 78, "0B0E16", "black", 180, "m"); ink.label(c, lab, cx, yy - 30, 25, "0B0E16", "black", 150, "m")
        fill(c, [(x - 22, y), (x - 12, y - 196), (x + 12, y - 196), (x + 22, y)], rgb("#5B6672"), 7); oval(c, x, y - 196, 20, 20, rgb("#FFC400"), 6)
        fill(c, [(x - 110, y + 22), (x - 80, y - 6), (x + 80, y - 6), (x + 110, y + 22)], rgb("#5B6672"), 7)
    elif k == "grains":        # hạt cát quanh chân: rời ra (loose) hoặc nén chặt (pack)
        r_ = random.Random(11); loose = f.get("state") == "loose"
        amt = q if loose else 1 - q
        for i in range(18):
            for j in range(10):
                bx = x - 298 + i * 35 + (17 if j % 2 else 0); by = y + j * 31
                jx, jy = r_.uniform(-1, 1), r_.uniform(-1, 1); tone = r_.choice(["#E3D2AE", "#C9B48D", "#AF9870"])
                if ((bx - x) / 300) ** 2 + ((by - y - 110) / 178) ** 2 > 1:
                    continue
                gx, gy = bx + jx * 26 * amt, by + jy * 20 * amt
                oval(c, gx, gy, 15.5 - 3.5 * amt, 14 - 3 * amt, rgb(tone), 3.2)
    elif k == "level":
        c.save(); c.set_dash([26, 16]); c.set_line_cap(0)
        stroke(c, [(x - 430 * q, y), (x + 430 * q, y)], (1, .78, 0), 10); c.restore()
    elif k == "uparrow":
        L = f.get("len", 230) * q
        if L > 50:
            p = [(x - 22, y), (x - 22, y - L + 52), (x - 56, y - L + 52), (x, y - L), (x + 56, y - L + 52), (x + 22, y - L + 52), (x + 22, y)]
            fill(c, p, rgb(f.get("color", "#FF4B4B")), 8)
    elif k == "water_in":      # nước len vào hai bên chân
        for s in (-1, 1):
            top, n = y, 24
            pts = [(x + s * (178 + 16 * sin(i * .55)), top + 235 * q * i / n) for i in range(n + 1)]
            if q > .03:
                fill(c, [(px - 30 + 18 * i / n, py) for i, (px, py) in enumerate(pts)] + [(px + 30 - 18 * i / n, py) for i, (px, py) in reversed(list(enumerate(pts)))], rgb("#6FB1C4"), 6)
    elif k == "tide":          # nước dâng: phủ dần mặt cát, mép bọt trắng
        yy = f.get("from", 1010) + (f.get("to", 1240) - f.get("from", 1010)) * q
        n = 12; edge = [(i * 1080 / n, yy + 9 * sin(i * 1.7)) for i in range(n + 1)]
        fill(c, [(0, f.get("top", 990))] + [(1080, f.get("top", 990))] + edge[::-1], rgb("#6C9EAB"), 0, .93)
        r_ = random.Random(5)
        for _ in range(16):
            gx, gy = r_.random() * 980, f.get("top", 990) + r_.random() * max(1, yy - f.get("top", 990) - 14)
            stroke(c, [(gx, gy), (gx + 34, gy - 5), (gx + 72, gy)], rgb("#E4EFEC"), 4)
        stroke(c, edge, rgb("#F5F7F2"), 15); stroke(c, [(a, b + 10) for a, b in edge], INK, 4)
    elif k == "burst":         # nét nhấn quanh một điểm
        for i in range(f.get("n", 7)):
            an = -pi * (.12 + .76 * i / max(1, f.get("n", 7) - 1)); r0, r1 = f.get("r", 190), f.get("r", 190) + 58 * q
            if q > .05:
                stroke(c, [(x + r0 * cos(an), y + r0 * sin(an)), (x + r1 * cos(an), y + r1 * sin(an))], rgb("#FFB400"), 13)


def scene(c, b, sec, dur, reveal, ui=True):
    v = b["v22"]
    z0, z1 = (v.get("zoom") or [1, 1])
    zt = z0 + (z1 - z0) * ease(sec / max(.6, min(1.6, dur * .6)))      # đẩy máy một lần rồi giữ
    cx, cy = v.get("focus", [540, 1000])
    c.save(); c.translate(cx, cy); c.scale(zt, zt); c.translate(-cx, -cy)
    c.set_source_surface(plate(v["scene"]), 0, 0); c.get_source().set_filter(ca.FILTER_GOOD); c.paint()
    rows = []
    layers = [("fx", f) for f in v.get("fx", [])] + [("props", p) for p in v.get("props", [])] + [("actors", a) for a in v["actors"]]
    base = {"fx": 0, "props": 1, "actors": 2}
    for kind, item in sorted(layers, key=lambda q: item_z(q, base)):
        if kind == "fx":
            effect(c, item, sec, dur, reveal)
        elif kind == "props":
            prop(c, item, sec, dur, reveal)
        else:
            rows.append(actor(c, item, sec, dur))
    m = c.get_matrix(); c.restore()
    for r in rows:
        (a0, b0), (a1, b1) = m.transform_point(*r["box"][:2]), m.transform_point(*r["box"][2:])
        r["box"] = [a0, b0, a1, b1]
    return rows, zt


def item_z(q, base):
    return q[1].get("z", base[q[0]])


def frame(plan, j, f):
    """Một khung hình đầy đủ; trả (surface, qa) tương thích creative_gate."""
    import road35, numpy as np
    b = plan["beats"][j]; a, z = b["start_frame"], b["end_exclusive"]
    require(a <= f < z, "khung ngoài cảnh"); require(plan["fmt"] == "short", "chỉ 9:16")
    sec, dur = (f - a) / 30, (z - a) / 30
    if b.get("set") and "subtitles" in b:
        from subtitles40 import at
        b = dict(b, caption=at(b, f))
    cut = b.get("reveal_frame")
    reveal = (cut - a) / 30 if cut is not None else .62 * dur
    if b.get("protected_reveal"):
        if sec >= reveal:
            b = dict(b, copy=b["reveal_copy"])
        elif "subtitles" not in b:
            b = dict(b, caption="")
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920); c = ca.Context(s)
    c.set_line_cap(1); c.set_line_join(1)
    rows, zoom = scene(c, b, sec, dur, reveal)
    s.flush()
    px = np.ndarray((1920, 1080, 4), np.uint8, buffer=s.get_data())[120:330, 80:960, :3]
    lum = float((.0722 * px[..., 0] + .7152 * px[..., 1] + .2126 * px[..., 2]).mean()) / 255
    boxes = road35.ui(c, dict(b, title_on_dark=lum < .5, film_progress=f / max(1, plan["frames"] - 1)), j, len(plan["beats"]), sec / dur)
    lead = next(r for r in rows if r["id"] == "cucla")
    x0, y0, x1, y1 = lead["box"]
    box = [max(0, x0), max(0, y0), min(1080, x1), min(1920, y1)]
    return s, dict(presence={"box": box}, boxes=boxes, camera=[zoom, 0, 0, 0], rendered_background=b["v22"]["scene"], actors=rows)


def check_settled(plan, j):
    """Sau động tác, nhân vật chính phải nằm gọn trong khung và không bị tiêu đề đè."""
    b = plan["beats"][j]; s, qa = frame(plan, j, b["end_exclusive"] - 1)
    x0, y0, x1, y1 = qa["presence"]["box"]; lead = next(r for r in qa["actors"] if r["id"] == "cucla")
    require(x1 - x0 > 130 and y1 - y0 > 130, b["beat_id"] + " Cục Lạ quá nhỏ hoặc ngoài khung")
    if not b["v22"].get("crop_ok"):
        for r in qa["actors"]:
            require(r["box"][0] >= -2 and r["box"][2] <= 1082, f"{b['beat_id']} {r['id']} bị cắt mép khung {[round(v) for v in r['box']]}")
    require(y0 >= 425, f"{b['beat_id']} đầu Cục Lạ chạm vùng tiêu đề (y={y0:.0f} < 425)")
    return s, qa


def visit(plan, j, sink=None):
    """Dựng cả cảnh, trả bằng chứng cho QC. Khung giống hệt nhau là chủ ý (giữ dáng)."""
    from presence15 import VERSION
    b = plan["beats"][j]; a, z = b["start_frame"], b["end_exclusive"]; mid = (a + z - 1) // 2
    check_settled(plan, j)
    zs, comp, first, last = [], None, None, None
    for f in range(a, z):
        s, qa = frame(plan, j, f); zs.append(qa["camera"][0])
        if f == mid:
            comp = {"frame": f, "box": qa["presence"]["box"]}
        if f in (a, z - 1):
            s.flush(); h = blake2b(bytes(s.get_data()), digest_size=16).hexdigest(); first, last = (h, last) if f == a else (first, h)
        if f == a and a == z - 1:
            last = first
        if sink is not None:
            sink.write(s.get_data())
    n = z - a
    return dict(policy=VERSION, engine=SETUP, beat_id=b["beat_id"], pose=b["pose"], frames=n, lead_frames=n, first27=first, last27=last, held_frames=0,
                composition_midpoint=comp, background_frames={b["v22"]["scene"]: n}, camera_usage={"intent": b.get("camera_intent"), "zoom_min": round(min(zs), 5), "zoom_max": round(max(zs), 5), "frames": n})


def validate_rows(plan, rows):
    cur = 0
    for b, r in zip(plan["beats"], rows, strict=True):
        n = b["end_exclusive"] - b["start_frame"]
        require(r.get("engine") == SETUP and r["beat_id"] == b["beat_id"] and r["frames"] == r["lead_frames"] == n and b["start_frame"] == cur, "bằng chứng hình lệch ở " + b["beat_id"])
        cur += n
    require(cur == plan["frames"], "sai tổng số khung")
    return cur
