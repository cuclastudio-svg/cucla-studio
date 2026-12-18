"""Cảnh nhiều nhân vật V2.2: tự xếp chỗ, tự chọn góc máy, tự quay người, tự đặt ô thoại. 16:9 và 9:16.

Kịch bản chỉ ghi ý, không ghi tọa độ:
  {"scene": "station", "cast": ["tin", "cucla", "bip"],
   "say": [{"who": "tin", "text": "Con tên gì?"}, {"who": "cucla", "text": "Con cũng không nhớ nữa.", "cam": "close"}],
   "mood": {"tin": "smile"}, "pose": {"tin": "hold"}}
cast theo thứ tự trái → phải. "cam" (ở câu hoặc ở cảnh) tùy chọn: wide, two, ots (qua vai), close, low, high, reverse;
không khai thì máy tự đổi góc theo từng câu. Bối cảnh 3D ở world.py.

Luật máy tự giữ:
- mọi người cùng thang đo thật, phối cảnh thật; nhân vật có 5 góc (chính diện, 3/4, ngang, chéo sau, lưng), tự chọn theo hướng nhìn và vị trí máy;
- máy luôn ở một phía của trục hội thoại (trừ reverse), người đang nói luôn thấy mặt;
- ai nói thì đổi sang dáng nói MỘT lần rồi giữ; người nghe quay về phía người nói;
- mỗi lúc một ô thoại, đặt ở chỗ trống gần người nói, không đè đầu ai; lời dài tự tách ≤ 22 chữ/ô; Bíp không có ô thoại;
- Cục Lạ không lật ảnh, chọn pose đúng hướng.
"""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
import json, re, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "studio/v8")) if p not in sys.path]
import cairocffi as ca  # noqa: E402
from visual_v22 import engine as E, world  # noqa: E402

NAMES = {"khiem": "Giọng trong radio", "khiemxua": "Bác Khiêm năm xưa", "hanhxua": "Cô Hạnh năm xưa", "hanh": "Tiếng ai đó", "cucla": "Cục Lạ", "bip": "Bíp", "tin": "Bác Tín", "lam": "Chị Lam", "dau": "Anh Dấu", "nhip": "Nhịp", "mam": "Bà Mầm", "vien": "Anh Viễn"}
COLOR = {"khiem": "#C9CED6", "khiemxua": "#9FC9F0", "hanhxua": "#F0B8D0", "hanh": "#9FD0DC", "cucla": "#FFC400", "bip": "#4C7BE8", "tin": "#F5751F", "lam": "#B592DC", "dau": "#FFC21A", "nhip": "#F4604C", "mam": "#A5B32E", "vien": "#62B4E4"}
HU = {"cucla": 232, "bip": 78, "tin": 327, "lam": 354, "dau": 348, "nhip": 331, "mam": 312, "vien": 384}   # cao, đơn vị; Bíp là thú cưng, chỉ gần nửa Cục Lạ
WU = {"cucla": 190, "bip": 120, "tin": 205, "lam": 200, "dau": 190, "nhip": 195, "mam": 190, "vien": 190}   # bề ngang cần chừa
PEOPLE = set(HU) - {"cucla", "bip"}
POSES = {"stand", "listen", "talk", "point", "think", "worry", "surprise", "hold"}
FACES = {"neutral", "talk", "smile", "worry", "surprise", "closed"}
VIEW_POSE = {"stand": "listen", "think": "worry", "surprise": "talk"}      # góc chính diện / ngang có 5 tư thế gốc
FMT = {"long": dict(W=1920, H=1080, band=312, low=1010, size=40, wrap=900), "short": dict(W=1080, H=1920, band=720, low=1480, size=44, wrap=800)}
CAMS = {"wide", "two", "ots", "close", "low", "high", "reverse"}
RATE = 3.0  # chữ/giây khi chưa có giọng thật


@lru_cache(1)
def bank():
    m = json.loads((ROOT / "visual_v22/manifest.json").read_text(encoding="utf-8"))
    return {r["id"]: r for r in m["people"]}


@lru_cache(200)
def piece(pid, ppu):
    from PIL import Image, ImageChops
    r = bank()[pid]; im = Image.open(ROOT / r["file"]).convert("RGBA")
    w, h = (max(1, round(v * ppu / 100)) for v in r["size_u"]); im = im.resize((w, h), Image.LANCZOS); a = im.getchannel("A")
    p = [ImageChops.multiply(c, a) for c in im.split()[:3]]
    return ca.ImageSurface.create_for_data(bytearray(Image.merge("RGBA", (p[2], p[1], p[0], a)).tobytes()), ca.FORMAT_ARGB32, w, h, w * 4)


def validate(v, tag="cảnh"):
    need = E.require; cast = v.get("cast") or []
    need(cast and len(cast) == len(set(cast)) and set(cast) <= set(HU), f"{tag}: cast không hợp lệ {cast}")
    need(len(cast) <= 8, f"{tag}: tối đa 8 nhân vật một khung")
    for s in v.get("say", []):
        need(s.get("who") in cast and s["who"] != "bip", f"{tag}: người nói phải có trong khung và không phải Bíp")
        need(s.get("text", "").strip(), f"{tag}: câu thoại trống")
    for k in [v.get("cam")] + [s.get("cam") for s in v.get("say", [])]:
        need(k is None or k in CAMS, f"{tag}: góc máy lạ {k}")
    for k, p in (v.get("pose") or {}).items():
        need(k in cast and (p in POSES if k in PEOPLE else p in E.bank()["poses"]), f"{tag}: tư thế lạ {k}={p}")
    for k, p in (v.get("mood") or {}).items():
        need(k in PEOPLE and p in FACES, f"{tag}: nét mặt lạ {k}={p}")
    return True


def chunks(text, most=22):
    """Lời dài tự tách thành nhiều ô nối tiếp: hết câu trước, rồi dấu phẩy, cuối cùng mới cắt theo số chữ."""
    out = []
    for part in re.split(r"(?<=[.!?…])\s+", text.strip()):
        bits = [part] if len(part.split()) <= most else re.split(r"(?<=[,;:])\s+", part)
        for b in bits:
            w = b.split()
            for i in range(0, len(w), most):
                x = " ".join(w[i:i + most])
                if out and len(out[-1].split()) + len(x.split()) <= most:
                    out[-1] += " " + x
                else:
                    out.append(x)
    return out


def read_md(path):
    """Bản đọc .md → danh sách cảnh nháp: ai có mặt (theo tên xuất hiện trong mục), ai nói gì. Chưa chọn bối cảnh/tư thế."""
    back = {n: k for k, n in NAMES.items()} | {"Bé Nhịp": "nhip"}; out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            out.append(dict(title=line[3:], cast=[], say=[], narration=[]))
        elif line.strip() and out:
            v = out[-1]; m = re.match(r"\*\*(.+?):\*\* (.+)", line); label = m[1] if m else ""
            who = next((k for n, k in back.items() if label.startswith(n)), None); off = "radio" in label or "hồi nhỏ" in label
            seen = [k for n, k in sorted(back.items(), key=lambda x: line.find(x[0])) if n in line] if not m else ([who] if who and not off else [])
            v["cast"] += [k for k in dict.fromkeys(seen) if k not in v["cast"]]
            v["say"].append(dict(who=who, text=m[2], off=off or not who, label=label)) if m else v["narration"].append(line)
    from visual_v22 import place
    where = json.loads((ROOT / "series/tan_so_47/noi_chon.json").read_text(encoding="utf-8")).get(Path(path).stem) or []
    E.require(len(where) == len(out), f"{Path(path).name}: noi_chon.json lệch số mục")
    for v, (p, w) in zip(out, where):
        v["place"], v["when"] = p, w
    for v, k in zip(out, place.plan(out)):
        v["opening"] = k
    return out


def timeline(v):
    """[(bắt đầu, kết thúc, câu)] theo số chữ; khi có giọng thật thì truyền 'at' [a, b] từng câu."""
    t, out = .35, []
    for n_, s in enumerate(v.get("say", [])):
        if s.get("at"):
            a, b = s["at"]
        else:
            a, b = t, t + max(1.1, len(s["text"].split()) / RATE)
        bits = chunks(s["text"]); n = sum(len(x.split()) for x in bits); p = a
        for x in bits:
            e = p + (b - a) * len(x.split()) / n; out.append((p, e, dict(s, text=x, n=n_))); p = e
        t = b + .35
    return out


def duration(v):
    tl = timeline(v); return max(v.get("seconds", 0), (tl[-1][1] + .5) if tl else 2.5)


def stand(v):
    """Chỗ đứng trên mặt sàn: cast trái → phải thành vòng cung, hai đầu gần máy, giữa lùi vào."""
    ids = v["cast"]; n = len(ids); cx, cz = world.CENTER[v["scene"]]
    if v["scene"] == "sandbar":                              # dải cát hẹp: đi thành đoàn so le, không ai đứng xuống nước
        return {k: (cx + (-1) ** i * (70 if k == "bip" else 150), cz - 150 + i * 105) for i, k in enumerate(ids)}
    R = max(120, 104 * n - 70) if n > 1 else 0; out = {}
    for i, k in enumerate(ids):
        a = pi * i / max(1, n - 1); out[k] = (cx - R * cos(a), cz + R * .5 * sin(a) - (0 if n < 3 else R * .2))
    if "bip" in out and n > 1 and 0 < ids.index("bip") < n - 1:     # Bíp thấp mà đứng giữa: nhích ra trước để không bị che
        x, z = out["bip"]; out["bip"] = (x, z - 90)
    return out


def shots(v):
    """Góc máy cho từng câu. Khai "cam" ở câu (hoặc ở cảnh) thì theo đó; không khai thì tự đổi: toàn cảnh → qua vai → cận → …"""
    n = len([c for c in v["cast"] if c != "bip"]); cyc = ["ots", "close", "two", "ots", "low", "close", "high"] if n > 1 else ["close", "two", "low", "high"]; out, j = [], 0
    for i, s in enumerate(v.get("say", [])):
        tense = (v.get("mood") or {}).get(s["who"]) in ("worry", "surprise")
        out.append(s.get("cam") or v.get("cam") or ("wide" if i == 0 else "close" if tense and out[-1] != "close" else cyc[j % len(cyc)])); j += i > 0
    return out


def target(v, s):
    """Người được nói với: 'to', hoặc người vừa nói câu trước, hoặc người đứng gần nhất."""
    if s.get("to") in v["cast"]:
        return s["to"]
    say = v["say"]; i = next((k for k, q in enumerate(say) if q is s or (q["who"] == s["who"] and s["text"] in q["text"])), 0)
    prev = next((q["who"] for q in reversed(say[:i]) if q["who"] != s["who"]), None) or next((q["who"] for q in say[i:] if q["who"] != s["who"]), None)
    if prev:
        return prev
    j = v["cast"].index(s["who"]); rest = [k for k in v["cast"] if k not in (s["who"], "bip")] or [k for k in v["cast"] if k != s["who"]]
    return min(rest, key=lambda k: abs(v["cast"].index(k) - j)) if rest else None


def camera(v, pos, kind, who, to, fmt, side=140, mirror=False):
    """Đặt máy quanh người nói rồi chỉnh tiêu cự để người cần thấy lọt khung, chừa dải trên cho ô thoại."""
    F = FMT[fmt]; A = pos[who] if who else list(pos.values())[0]; B = pos.get(to); h = HU.get(who, 300)
    M = [sum(p[i] for p in pos.values()) / len(pos) for i in (0, 1)]; spread = max([abs(p[0] - M[0]) for p in pos.values()] + [150])
    if kind == "ots" and (not B or to == "bip"):
        kind = "close"
    # luôn đứng phía trước (z nhỏ) của trục hội thoại nên người xem không bị lộn trái–phải
    d = world.norm((A[0] - B[0], 0, A[1] - B[1])) if B else (0, 0, 1); s = 1 if A[0] >= M[0] else -1
    s = -s if mirror else s
    if kind == "ots":
        px, pz = (d[2], -d[0]) if -d[0] < 0 else (-d[2], d[0]); hb = HU[to]
        cam = world.Cam((B[0] - d[0] * 300 + px * side, max(255, hb * 1.0), B[1] - d[2] * 300 + pz * side), (A[0], h * .72, A[1]))
        see, part, x0, x1 = [who], (.95 if who == "cucla" else .56), (.50 if A[0] > B[0] else .22), (.78 if A[0] > B[0] else .50)
    elif kind == "close":
        cam = world.Cam((A[0] - s * 360, h * .80, A[1] - 420), (A[0], h * .70, A[1])); see, part, x0, x1 = [who], (.92 if who == "cucla" else .52), .34, .66
    else:
        L = (M[0], 120, M[1]); k = 1 + spread / 700
        off = {"wide": (-s * 480, 330, -800), "two": (s * 40 if mirror else 0, 210, -840), "low": (-s * 330, 42, -640), "high": (-s * 430, 800, -640), "reverse": (-380, 300, 480)}[kind]
        cam = world.Cam((L[0] + off[0] * k, off[1] * (k if kind == "high" else 1), L[2] + off[2] * k), (L[0], 70 if kind == "high" else 190 if kind == "low" else 140, L[2]))
        see, part, x0, x1 = list(pos), 1.0, *((.10, .90) if fmt == "long" else (.05, .95))
    P = []
    for k in see:
        x, z = pos[k]; w = WU[k] / 2
        for y in (HU[k], HU[k] * (1 - part)):
            q = cam.raw((x, y, z)); P += [(q[0] - w / q[2], q[1]), (q[0] + w / q[2], q[1])]
    ax, bx, ay, by = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    if kind == "close" and who == "bip":
        part = 1; x0, x1 = .36, .64
    low = F["low"] - 60 if kind == "close" and who == "bip" else F["low"] if part == 1 else F["H"] * (1.0 if fmt == "long" else .86)
    cam.F = min((x1 - x0) * F["W"] / (bx - ax) if part == 1 else 9e9, (low - F["band"]) / (by - ay))
    cam.cx = (x0 + x1) / 2 * F["W"] - cam.F * (ax + bx) / 2
    cam.cy = (F["band"] - cam.F * ay) if part < 1 else max(F["band"] - cam.F * ay, (low + F["band"]) / 2 - cam.F * (ay + by) / 2)
    cam.kind, cam.see = kind, see
    if kind == "ots":                                         # người tiền cảnh không được che mặt người nói: lách máy sang bên, hết cách thì quay cận
        a, b = (cam.at((p[0], HU[k] * .75, p[1])) for k, p in ((who, A), (to, B))); ta, tb = cam.at((A[0], h * .5, A[1]))[1], cam.at((B[0], HU[to], B[1]))[1]
        wa, wb = WU[who] * a[2] / 2, WU[to] * b[2] * .46; hide = min(a[0] + wa, b[0] + wb) - max(a[0] - wa, b[0] - wb)
        if tb < ta and hide > wa * .35:
            return camera(v, pos, kind, who, to, fmt, side + 50) if side < 520 else camera(v, pos, "close", who, to, fmt)
    return cam


def turn(cam, p, q):
    """Hướng mặt so với máy: (phải trên khung, về phía máy), mỗi số −1..1."""
    f = world.norm((q[0] - p[0], 0, q[1] - p[1])); g = world.norm((cam.pos[0] - p[0], 0, cam.pos[2] - p[1]))
    return f[0] * cam.r[0] + f[2] * cam.r[2], f[0] * g[0] + f[2] * g[2]


CX = {"tin": 86, "lam": 98, "dau": 78, "nhip": 86, "mam": 64, "vien": 68}


def draw_person(c, who, p, pose, face, f, shadow=True, sy=1.0, hk=1.0):
    """sy: co chiều cao theo góc máy; hk: đầu to/nhỏ theo phối cảnh (máy cao → đầu to hơn, máy thấp → nhỏ hơn)."""
    u = p["ppu"]; q = round(u * 100); body, head = bank()[f"{who}_body_{pose}"], bank()[f"{who}_head_{face}"]
    cx, hu = CX[who], body["height_u"]; foot = body["offset_u"][1] + body["size_u"][1] if who != "mam" else 312
    if shadow:
        E.oval(c, p["x"], p["y"] - 2, 78 * u, 78 * u * p.get("flat", .17), (.10, .12, .18), a=.28)
    c.save(); c.translate(p["x"], p["y"]); c.scale(f, sy); neck = (hu - 96) * u
    for r, k in ((body, 1), (head, hk)):
        s = piece(r["id"], q); c.save(); c.translate(0, -neck if k != 1 else 0); c.scale(k, k / (sy if k != 1 and sy < .95 else 1) ** .5); c.translate(0, neck if k != 1 else 0)
        c.set_source_surface(s, (r["offset_u"][0] - cx) * u, (r["offset_u"][1] - foot) * u); c.get_source().set_filter(ca.FILTER_GOOD); c.paint(); c.restore()
    c.restore()
    top = p["y"] + (head["offset_u"][1] - foot) * u * sy - max(0, hk - 1) * 100 * u
    return dict(id=who, x=p["x"], top=top, mouth=(p["x"] + f * 34 * u, top + 78 * u), box=[p["x"] - WU[who] / 2 * u, top, p["x"] + WU[who] / 2 * u, p["y"]])


def cucla_pose(r, t, pitch, talking):
    if t > .25 and pitch > .62:
        return "high"
    if t > .25 and pitch < -.12:
        return "low"
    if t > .93:
        return "front"
    if t > .05:
        return ("explain" if talking else "three") if r > 0 else "three_left"
    if t > -.35:
        return "right90" if r > 0 else "three_left"
    return "rear135" if r > .55 else "rear180"


def wrap(text, size, limit):
    import ink
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and ink.mask(t, size, "inter")[1] > limit:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    if len(lines) > 1:                                        # cân hai dòng cho dễ đọc
        n = len(lines); best = None
        for lim in range(int(limit * .45), int(limit) + 1, 20):
            L, cur = [], ""
            for w in words:
                t = (cur + " " + w).strip()
                if cur and ink.mask(t, size, "inter")[1] > lim:
                    L.append(cur); cur = w
                else:
                    cur = t
            L.append(cur)
            if len(L) == n:
                best = L; break
        lines = best or lines
    return lines


def bubble(c, who, text, at, fmt, k=1.0, heads=(), soft=(), tail=True, wide=1.0):
    """Ô thoại đặt ở chỗ trống gần người nói nhất (không đè đầu ai), đuôi chỉ về người nói, nhãn tên theo màu nhân vật."""
    import ink
    F = FMT[fmt]; size = F["size"]; lines = wrap(text, size, F["wrap"] * wide); E.require(len(lines) <= 3, "ô thoại quá 3 dòng: " + text)
    tw = max(ink.mask(l, size, "inter")[1] for l in lines); lh = round(size * 1.32); name = NAMES[who]
    nw = ink.mask(name, 28, "black")[1]; w = max(tw + 72, nw + 90); h = lh * len(lines) + 44
    mx, top = at; edge = 60; ymin = 58 if fmt == "long" else 400; best = None
    for y0 in range(ymin, int(F["H"] * (.9 if wide < 1.5 else .97) - h), 12):
        for x0 in range(edge, int(F["W"] - edge - w) + 1, 20):
            box = (x0 - 14, y0 - 36, x0 + w + 14, y0 + h + 22)
            if any(box[0] < q[2] and box[2] > q[0] and box[1] < q[3] and box[3] > q[1] for q in heads) or (fmt == "long" and y0 < 110 and x0 + w > F["W"] - 320):
                continue
            over = sum(box[0] < q[2] and box[2] > q[0] and box[1] < q[3] and box[3] > q[1] for q in soft)      # che gáy người quay lưng: chỉ khi hết chỗ
            cost = 900 * over + abs(x0 + w / 2 - mx) + 1.6 * abs(y0 + h + 34 - top) + (400 if y0 + h > top + 10 else 0)
            if best is None or cost < best[0]:
                best = (cost, x0, y0)
    if best is None and wide < 1.9 and F["wrap"] * wide * 1.3 < F["W"] - 200:      # khung chật: ô dẹt và rộng hơn, vẫn không đè mặt ai
        return bubble(c, who, text, at, fmt, k, heads, soft, tail, wide * 1.3)
    E.require(best, "không còn chỗ trống cho ô thoại"); _, x0, y0 = best; y1 = y0 + h
    tail = tail and y0 < top + 200                                # ô nằm dưới thân thì bỏ đuôi, nhãn tên đã chỉ người nói
    r = 22; tx = max(x0 + 60, min(x0 + w - 60, mx)); ty = max(y1 + 26, min(top - 4, y1 + 52)); tip = (tx + max(-70, min(70, mx - tx)), ty)
    c.save(); c.translate(tx, y1); s = .86 + .14 * E.ease(k); c.scale(s, s); c.translate(-tx, -y1); c.push_group()
    c.new_path(); c.arc(x0 + r, y0 + r, r, 3.1416, 4.7124); c.arc(x0 + w - r, y0 + r, r, 4.7124, 6.2832); c.arc(x0 + w - r, y1 - r, r, 0, 1.5708)
    tail and (c.line_to(tx + 24, y1), c.line_to(*tip), c.line_to(tx - 20, y1)); c.arc(x0 + r, y1 - r, r, 1.5708, 3.1416); c.close_path()
    c.set_source_rgb(1, .995, .97); c.fill_preserve(); c.set_source_rgb(*E.INK); c.set_line_width(6); c.stroke()
    for i, l in enumerate(lines):
        ink.label(c, l, x0 + w / 2, y0 + 24 + lh * (i + .5), size, "102639", "inter", F["wrap"] * wide + 10, "m")
    tabx = max(x0 + 20, min(x0 + w - nw - 60, x0 + 26)); E.fill(c, [(tabx, y0 - 26), (tabx + nw + 34, y0 - 26), (tabx + nw + 34, y0 + 14), (tabx, y0 + 14)], E.rgb(COLOR[who]), 5)
    ink.label(c, name, tabx + 17, y0 - 6, 28, "0B0E16", "black", 400, "l")
    c.pop_group_to_source(); c.paint_with_alpha(min(1, max(0, k * 1.6))); c.restore()
    return [x0, y0 - 26, x0 + w, y1]


@lru_cache(12)
def plate(scene, key, fmt):
    """Nền đã vẽ cho một góc máy (máy đứng yên trong cả câu nên chỉ vẽ một lần). Trả (ảnh nền, vật che phía trước tính theo độ sâu)."""
    F = FMT[fmt]; cam = plate.cams[key]; s = ca.ImageSurface(ca.FORMAT_RGB24, F["W"], F["H"]); c = ca.Context(s); c.set_line_cap(1); c.set_line_join(1); c.set_source_rgb(.30, .35, .40); c.paint()
    pen = world.Pen(c, cam, F["W"], F["H"]); pen.when = key[-1]; objs = world.SETS[scene](pen)
    if pen.when == "night" and scene not in INDOOR:              # đêm ngoài trời thì có sao, vẽ trên nền trời trước mọi vật
        import random
        r, hy = random.Random(8), cam.horizon()
        g = ca.LinearGradient(0, 0, 0, max(1, hy)); g.add_color_stop_rgba(0, .03, .07, .22, .82); g.add_color_stop_rgba(1, .10, .20, .42, .58); c.set_source(g); c.rectangle(0, 0, F["W"], max(0, hy)); c.fill()
        for _ in range(130):
            x, y, z = r.random() * F["W"], r.random() * max(0, hy - 30), 2.4 + r.random() * 4; c.arc(x, y, z, 0, 2 * pi); c.set_source_rgb(1, 1, .96); c.fill()
    from visual_v22 import look
    import numpy as np
    if look.ON:                                                  # lớp 5 + chiều sâu: làm một lần cho mỗi nền
        a = np.frombuffer(s.get_data(), np.uint8).reshape(F["H"], F["W"], 4); a[..., :3] = look.plate_pass(np.ascontiguousarray(a[..., :3]), cam.kind, key[-1], scene); s.mark_dirty()
    objs = sorted(objs, key=lambda o: -o[0]); return s, pen, objs


plate.cams = {}


def tint(c, W, H, when, indoor):
    """Phủ màu theo buổi; trong nhà thì nhẹ hơn và có quầng đèn ấm."""
    if when == "day":
        return
    col = {"night": (.05, .08, .24, .50 if not indoor else .44), "dusk": (.95, .48, .28, .16 if not indoor else .13)}[when]; c.set_source_rgba(*col); c.paint()
    if when == "night" and indoor:
        g = ca.RadialGradient(W * .52, H * .46, 60, W * .52, H * .46, W * .46); g.add_color_stop_rgba(0, 1, .80, .42, .20); g.add_color_stop_rgba(1, 1, .80, .42, 0); c.set_source(g); c.paint()


INDOOR = {"station", "stairs", "lamp", "room"}


def scene_layer(v, kind, who, to, fmt="long", talk=None, spoke=(), off=None, glow=0.0):
    """Vẽ cảnh + nhân vật, chưa có ô thoại. talk: ai đang há miệng; spoke: ai đã nói (giữ dáng nói);
    off: {ai: (dịch ngang, pha bước, dịch sâu)} khi đang đi. Trả (ảnh, rows, info, cam)."""
    F = FMT[fmt]; E.require(v["scene"] in world.SETS, f"chưa có bối cảnh {v['scene']}"); pos = stand(v); cam = camera(v, pos, kind, who, to, fmt); off = off or {}; mir = False
    if who in pos and to in pos and who != to and turn(cam, pos[who], pos[to])[1] < -.15:      # người nói phải thấy mặt: đặt máy sang phía bên kia
        alt = camera(v, pos, kind, who, to, fmt, mirror=True); mir = turn(alt, pos[who], pos[to])[1] > turn(cam, pos[who], pos[to])[1]; cam = alt if mir else cam
    key = (v["scene"], tuple(v["cast"]), cam.kind, who, to, fmt, mir, v.get("when", "day")); plate.cams[key] = cam
    bg, pen0, objs = plate(v["scene"], key, fmt); scene_layer.bg = bg; s = ca.ImageSurface(ca.FORMAT_RGB24, F["W"], F["H"]); c = ca.Context(s); c.set_line_cap(1); c.set_line_join(1); c.set_source_surface(bg); c.paint()
    items = []; pen0.c = c; info = {}
    for k, (x, z) in pos.items():
        dx, phase, dz = off.get(k, (0, 0, 0)); x += dx; z += dz; X, Y, Z = cam.view((x, HU[k] / 2, z))
        if Z < 110:
            continue
        fx, fy, fu = cam.at((x, 0, z)); hx, hy, hu_ = cam.at((x, HU[k], z)); tgt = to if k == who else who; q = pos.get(tgt)
        r, t = turn(cam, (x, z), q) if q and tgt != k else (1 if cam.kind != "close" else .4, 1); g = world.norm((cam.pos[0] - x, cam.pos[1] - HU[k] * .6, cam.pos[2] - z)); u = cam.F / Z
        if k == who and k not in off and t < .12:                 # vẫn còn khuất mặt thì người nói xoay hẳn ra
            t = .3
        if k in off and dx:                                       # đang đi ngang: nhìn theo hướng bước
            r, t = turn(cam, (x, z), (x - dx if phase >= 0 else x + dx, z)); t = min(.2, max(-.3, t))
        elif k in off:                                            # đi vào sâu hoặc ra gần
            r, t = turn(cam, (x, z), (x, z + (100 if phase >= 0 else -100)))
        info[k] = dict(x=fx, y=fy - (abs(sin(phase * pi)) * 7 * u if k in off else 0), ppu=u, sy=max(.80, min(1.05, (fy - hy) / (HU[k] * u))), hk=max(.90, min(1.16, (hu_ / fu) ** .6)), r=r, t=t, pitch=g[1], z=Z, flat=max(.12, min(.6, abs(g[1]) * .8)))
    if cam.kind in ("ots", "close") and who in info:          # người không liên quan mà đứng chắn người nói thì cho ra ngoài khung
        a = info[who]
        for k in [k for k in info if k not in (who, to)] + ([to] if cam.kind == "close" and to in info else []):
            o = info[k]; gap = (WU[k] * o["ppu"] + WU[who] * a["ppu"]) * .42
            if (o["z"] < a["z"] + 40 and abs(o["x"] - a["x"]) < gap) or o["z"] < a["z"] * .82:      # đứng gần máy hơn hẳn người nói cũng bỏ
                del info[k]
    rows = {}
    def person(k):
        p = info[k]; had = k in spoke; want = (v.get("pose") or {}).get(k); f = 1 if p["r"] >= 0 else -1; going = k in off and off[k][0]
        if k in PEOPLE:
            t = p["t"]; mood = "talk" if k == talk else (v.get("mood") or {}).get(k, "neutral"); key = want or ("talk" if had else "listen")
            if going:
                pose, face = ("side_walk" if int(abs(off[k][1]) * 2) % 2 == 0 else "side_listen"), f"side_{mood}"
            elif t < -.35:
                view = "back" if t < -.86 else "rear34"; pose = face = view; f = -f if view == "back" else f
            elif t > .90 or t < .22:
                view = "front" if t > .90 else "side"; pose, face = f"{view}_{VIEW_POSE.get(key, key)}", f"{view}_{mood}"
            else:
                pose, face = key, mood
            rows[k] = draw_person(c, k, p, pose, face, f, sy=p["sy"], hk=p["hk"])
        else:
            if k == "cucla":
                free = want in ("sit", "crouch", "recline", "backlie", "sleep", "walk", "run", "strain", "rear135", "rear180")
                pose = want if want and (free or p["t"] > -.2) else cucla_pose(p["r"], p["t"], p["pitch"], had); flip, h = False, HU[k] * p["ppu"]
            else:
                pose = want or ("bip_back" if p["t"] < -.6 else "bip_sit"); pose = "bip_walk" if going else pose; flip, h = p["r"] > 0, HU[k] * p["ppu"] * 1.28
            r = E.actor(c, dict(id=k, pose=pose, x=p["x"], y=p["y"], h=h, flip=flip), 9, 9); rows[k] = dict(id=k, x=p["x"], top=r["box"][1], box=r["box"], flip=flip)
    Z0 = [z for z in (cam.view((x, HU[k] / 2, z))[2] for k, (x, z) in pos.items()) if z > 110] or [1e9]; front, far = min(Z0), max(Z0)      # đồ vật nằm giữa máy và chỗ đứng thì bỏ cho cả đoạn máy; không tính theo bước chân nên không chớp
    items += [(z, None, fn) for z, fn in objs if z > front + 40 + .5 * (far - front)] + [(p["z"], k, None) for k, p in info.items()]
    for z, k, fn in sorted(items, key=lambda o: -o[0]):
        person(k) if k else fn()
    tint(c, F["W"], F["H"], v.get("when", "day"), v["scene"] in INDOOR)
    if glow and "bip" in rows:                                # đuôi Bíp phát sáng
        b = rows["bip"]["box"]; x = b[0] + (b[2] - b[0]) * (.10 if rows["bip"]["flip"] else .90); y = b[1] + (b[3] - b[1]) * .52; R = (b[3] - b[1]) * 1.25; g = ca.RadialGradient(x, y, 0, x, y, R)
        g.add_color_stop_rgba(0, 1, .96, .55, .85 * glow); g.add_color_stop_rgba(.35, .55, .95, 1, .42 * glow); g.add_color_stop_rgba(1, .3, .8, 1, 0); c.set_source(g); c.arc(x, y, R, 0, 2 * pi); c.fill()
    for k in cam.see:
        if k not in off:
            o = rows.get(k); E.require(o and 40 < o["x"] < F["W"] - 40 and o["top"] > 40, f"{k} ra ngoài khung ({cam.kind})")
    return s, rows, info, cam


def heads_of(rows, info, spk):
    """(đầu người thấy mặt, đầu người quay lưng) để ô thoại tránh."""
    H = {k: (o["box"][0] + (o["box"][2] - o["box"][0]) * .12, o["top"], o["box"][2] - (o["box"][2] - o["box"][0]) * .12, o["top"] + (o["box"][3] - o["top"]) * (.42 if k != "cucla" else .55)) for k, o in rows.items()}
    away = {k for k in rows if info[k]["t"] < -.35 and k != spk}
    return [h for k, h in H.items() if k not in away], [h for k, h in H.items() if k in away]


def frame(v, sec, fmt="long", mark=True):
    """Một khung của cảnh có thoại. Trả (surface, qa)."""
    F = FMT[fmt]; tl = timeline(v); cams = shots(v)
    cur = next(((a, b, q) for a, b, q in tl if a - .12 <= sec < b + .2 and not any(a < a2 <= sec for a2, _, _ in tl)), None)
    last = next((q for a, b, q in reversed(tl) if sec >= a - .12), tl[0][2] if tl else None); spk = cur[2]["who"] if cur else None
    who = last["who"] if last else v["cast"][0]; to = target(v, last) if last else None
    s, rows, info, cam = scene_layer(v, cams[last["n"]] if last else v.get("cam", "wide"), who, to, fmt, talk=spk if int(sec * 7) % 2 == 0 else None, spoke={q["who"] for a, b, q in tl if sec >= a - .12})
    c = ca.Context(s); c.set_line_cap(1); c.set_line_join(1); box = None
    if cur:
        a, b, q = cur; r = rows[q["who"]]; box = bubble(c, q["who"], q["text"], (r["x"], r["top"]), fmt, (sec - a + .12) / .22, *heads_of(rows, info, spk))
    if mark:
        import wordmark
        wordmark.draw(c, F["W"] - 300 if fmt == "long" else 630, 40 if fmt == "long" else 135, 240 if fmt == "long" else 298, dark=True)
    return s, dict(actors=list(rows.values()), bubble=box, speaker=spk, cam=cam.kind)
