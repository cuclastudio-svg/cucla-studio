"""Dựng phim dài từ kịch bản .txt: giọng → cắt câu → đường thời gian → hình → tiếng → kiểm → gửi Telegram duyệt riêng.

  python -m longform.build series/tan_so_47/phim/T01.txt [--until plan|audio|picture|film|deliver] [--no-voice] [--sheet]
--no-voice: ước lượng thời lượng, không tiếng (xem thử). --sheet: một khung mỗi đoạn để soi.
"""
import argparse, hashlib, json, multiprocessing, os, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "studio/v8")) if p not in sys.path]
import cairocffi as ca  # noqa: E402
import cv2  # noqa: E402
from longform import film as F, soundtrack as X, score as SC  # noqa: E402
from visual_v22 import engine as E, place as P, stage as S  # noqa: E402

FPS, W, H = 30, 1920, 1080
MOVE = 1.25                                                       # giây đi vào khung


# ---------- thời gian
def load_voices(film, bank, work, asr=True, partial=False):
    """{số thứ tự shot: mẫu 24 kHz}; thiếu người nào thì báo."""
    from engine import cast_voice as C
    from longform import cutvoice
    lines = F.voice_lines(film); missing, clips, report = [], {}, {}
    for who, q in lines.items():
        p = C.profile(who, q); d = C.take(bank, who, p)
        if not C.valid(d, p):
            missing.append(who)
    if missing and not partial:
        return None, missing
    for who, q in lines.items():
        if who in missing:
            continue
        p = C.profile(who, q); d = C.take(bank, who, p); parts, rep = cutvoice.cut(d / "voice.wav", q, work / f"asr_{who}_{C.digest(d / 'voice.wav')[:10]}.json", asr); report[who] = rep; g = [np.abs(x).max() for x in parts]; allv = np.concatenate(parts); k = S_gain(allv); it = iter(parts)
        for i, s in enumerate(film["shots"]):
            if s["text"] and F.SHARED.get(s["who"], s["who"]) == who:
                clips[i] = next(it) * k
    (work / "voice_cut.json").write_text(json.dumps(report, ensure_ascii=False, indent=1)); print("CẮT GIỌNG", {k: (v.get("matched"), len(v["odd"])) for k, v in report.items()}, flush=True)
    return clips, missing


def S_gain(x, db=-19.5):
    a = np.abs(x); on = x[a > max(.01, a.max() * .06)]; return 10 ** (db / 20) / np.sqrt((on ** 2).mean())


def timeline(film, clips=None):
    """Gắn khung đầu/cuối cho từng shot; lời bắt đầu sau 0,12–0,25 s, hết lời chờ thêm để thở."""
    f = 0; prev = None
    for i, s in enumerate(film["shots"]):
        new = prev is not None and prev["scene"]["id"] != s["scene"]["id"]; lead = .25 if new or s["first"] else .12; s["lead"] = lead
        if s["text"]:
            d = len(clips[i]) / 24000 if clips else max(.8, len(F.spoken(s["text"]).split()) / 3.0); s["speech"] = d; tail = (.42 if s["who"] != "dan" else .55) * (.7 if film.get("tight") else 1)
            if s["text"].rstrip().endswith("..."):
                tail += .35
            sec = lead + d + tail
            if "enter" in s["opt"]:
                sec = max(sec, MOVE + .3)
        else:
            sec = s["seconds"]; r = replayed(film, s); sec = max(sec, .5 + len(clips[r]) / 24000 + .6) if clips and r is not None else sec
        n = max(12, round(sec * FPS)); s["f0"], s["n"] = f, n; f += n; prev = s
        if s["first"] and s["scene"]["map"]:
            s["map_frames"] = round(P.SECONDS * FPS); s["n"] += s["map_frames"]; f += s["map_frames"]
    film["frames"] = f
    return film


def replayed(film, s):
    """Shot phát lại giọng đã thu (replay=ai:chữ_đầu_câu) → số thứ tự câu gốc."""
    if "replay" not in s["opt"]:
        return None
    who, _, head = s["opt"]["replay"].partition(":"); head = head.replace("_", " ")
    return next(i for i, q in enumerate(film["shots"]) if q["who"] == who and q["text"].startswith(head))


def base(s):
    """Khung thứ mấy của shot là lúc vào cảnh (sau bản đồ)."""
    return s.get("map_frames", 0)


# ---------- hình
def arr(surface):
    return np.frombuffer(surface.get_data(), np.uint8).reshape(surface.get_height(), surface.get_stride() // 4, 4)[:, :W]


class Painter:
    """Vẽ từng shot; lớp cảnh được nhớ theo trạng thái nên khung đứng gần như miễn phí."""

    def __init__(self, film, clips=None):
        self.film, self.clips, self.j, self.memo = film, clips, None, {}; from longform import inserts as I; I.META.update(no=int(film["title"].split()[-1]), name=film["name"], next=film.get("next", ""), **({"hook": film["hook"]} if film.get("hook") else {})); from visual_v22 import look; look.ON = film.get("look", True); self.look = look.ON

    def open(self, j):
        if j == self.j:
            return
        s = self.film["shots"][j]; self.j, self.memo, self.s = j, {}, s; self.cur = None; o = s["opt"]; sc = s["scene"]; cast = sc["cast"]; self.insert = o.get("insert"); self.over = {}
        from longform import inserts as I
        self.top = str(self.insert) in I.TOP
        self.push = (1 if j % 2 else -1) * (.028 if s["n"] < 150 else .04); self.mouth = None
        if s["text"] and self.clips:
            x = self.clips[j]; h = 24000 // 10; e = np.sqrt([(x[i:i + h] ** 2).mean() for i in range(0, max(1, len(x) - h), h)] or [0]); self.mouth = e > max(.02, np.percentile(e, 90) * .34)
        if self.insert or not cast:
            return
        self.v = dict(scene=sc["scene"], when=sc["when"], cast=cast, pose={k: v for k, v in s["pose"].items() if k in cast}, mood={k: v for k, v in s["mood"].items() if k in cast}, say=[])
        prev = next((q["who"] for q in reversed(self.film["shots"][:j]) if q["scene"]["id"] == sc["id"] and q["who"] in cast), None); self.who = o.get("focus") or (s["who"] if s["who"] in cast else None) or prev or cast[0]
        self.to = o.get("to") or s["to"] or (prev if prev != self.who else None) or next((k for k in cast if k != self.who and k != "bip"), next((k for k in cast if k != self.who), None)); self.kind = o.get("cam") or ("two" if s["text"] else "wide"); E.require(self.kind in S.CAMS, f"dòng {s['no']}: góc máy lạ {self.kind}")
        self.enter = dict(x.split(":") for x in str(o["enter"]).split(",")) if o.get("enter") else {}; w = str(o.get("walk", "")); self.walk, _, only = w.partition(":"); self.walkers = only.split(",") if only else cast

    def talking(self, t):
        s = self.s
        if not s["text"] or s["who"] not in s["scene"]["cast"]:
            return None
        u = t - s["lead"]
        if not 0 <= u < s["speech"]:
            return None
        if self.mouth is None:
            return s["who"] if int(u * 7) % 2 == 0 else None
        i = min(len(self.mouth) - 1, int(u * 10)); return s["who"] if self.mouth[i] and int(u * 10) % 3 != 2 else None

    def layer(self, t):
        """Ảnh nền BGRA của cảnh tại giây t (chưa có chữ)."""
        s = self.s; T = (s["n"] - base(s)) / FPS
        if self.insert or not s["scene"]["cast"]:
            return self.close_up(t, T)
        off, q = {}, round(t * 15) / 15
        if self.walk:
            for i, k in enumerate(self.v["cast"]):
                if k in self.walkers:
                    d = (q / T - .5) * min(420, 150 * T); ph = q * 2.1 + i * .37; off[k] = (d, ph, 0) if self.walk == "right" else (0, ph, d) if self.walk == "away" else (0, -ph, -d)
        for k, side in self.enter.items():
            i = list(self.enter).index(k); u = min(1, max(0, (q - .16 * i) / MOVE))
            if u < 1:
                off[k] = ((-1 if side.startswith("tr") else 1) * 620 * (1 - u) ** 1.4, (1 if side.startswith("tr") else -1) * (q * 2.3 + i * .4 + .01), 0)
        g = 0 if not s["glow"] else round((.72 + .28 * np.sin(q * 5)) * 5) / 5; m = self.talking(t)
        kind, who = self.kind, self.who
        if self.look and not off and T > 3.6 and t > T * .52 and self.kind in ("two", "wide", "ots") and not self.walk:      # câu dài: cắt vào cận mặt người nói giữa câu
            kind = "close"
        if kind != getattr(self, "cur", None):
            self.cur = kind; self.over = {k: v for k, v in self.over.items() if k in ("rows", "info")}; self.over.pop("rows", None)
        from visual_v22 import look, stage as S2
        bl = tuple(k for k in self.v["cast"] if self.look and (k in S2.PEOPLE or k == "cucla") and k != m and look.blink(k, t, self.j)); mood0 = self.v["mood"]
        key = (m, g, tuple(sorted(off.items())), kind, bl)
        if key not in self.memo:
            self.v["mood"] = dict(mood0, **{k: "closed" for k in bl if k != "cucla"})
            if len(self.memo) > 24:
                self.memo.clear()
            im, rows, info, cam = S.scene_layer(self.v, kind, who, self.to, "long", talk=m, spoke={s["who"]}, off=off, glow=g); self.v["mood"] = mood0; self.memo[key] = arr(im).copy()
            if self.look:
                pl = arr(S.scene_layer.bg)[..., :3]; L = self.memo[key]; cx = rows[who]["x"] / W if who in rows else .5
                if "cucla" in bl and "cucla" in rows:
                    L[..., :3] = look.eye_shut(np.ascontiguousarray(L[..., :3]), rows["cucla"]["box"])
                L[..., :3] = look.grade(np.ascontiguousarray(L[..., :3]), self.v["when"], self.v["scene"] in S.INDOOR, 1.0, cx); self.memo[key] = (L, look.bgmask(np.ascontiguousarray(L[..., :3]), look.grade(np.ascontiguousarray(pl), self.v["when"], self.v["scene"] in S.INDOOR)))
            if not off or "rows" not in self.over:
                self.over.update(rows=rows, info=info)
        out = self.memo[key]
        if not self.look:
            return out
        L, mk = out; L = L.copy(); L[..., :3] = look.ambient(L[..., :3], mk, t + self.j * 3.7, self.v["scene"], self.v["when"], self.v["scene"] in S.INDOOR, self.j)
        return L

    def close_up(self, t, T):
        from longform import inserts as I
        n = str(self.insert or "sea1")
        if n.startswith("overview"):
            return arr(P.overview(t, n.partition(":")[2] or None, "long", total=T)[0])
        live = n in I.LIVE; key = round(t * 15) if live else 0
        if key not in self.memo:
            self.memo.clear(); im = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1); I.REG[n](c, key / 15 if live else 1.0, min(1, t / T), n); self.memo[key] = arr(im).copy()
            if self.look and not n.startswith(("title", "end", "mem_", "forget", "touch2", "playback2", "strip")):
                from visual_v22 import look
                A = self.memo[key]; A[..., :3] = look.grade(np.ascontiguousarray(A[..., :3]), self.s["scene"]["when"], True, .6)
        return self.memo[key]

    def words(self, t):
        """Lớp chữ: ô thoại, phụ đề lời dẫn, dòng nơi chốn. Trả (BGRA nhân sẵn alpha, khung bao) hoặc None."""
        s = self.s; items = []; u = t - s["lead"] + .08
        if s["text"]:
            bits = S.chunks(F.shown(s["text"])); n = sum(len(b.split()) for b in bits); a = 0
            for b in bits:
                d = s["speech"] * len(b.split()) / n
                if a <= u < a + d + (.5 if b is bits[-1] else 0):
                    items.append((b, min(6, int((u - a) * FPS)))); break
                a += d
        tag = s["first"] and s["scene"]["tag"] and t < 2.2; key = (items[0] if items else None, round(t * 15) if tag else None)
        if not items and not tag:
            return None
        if key in self.over:
            return self.over[key]
        im = ca.ImageSurface(ca.FORMAT_ARGB32, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1)
        if items:
            b, k = items[0]; who = s["who"]; seen = not self.insert and who in self.over.get("rows", {})
            if who == "dan":
                self.caption(c, b, min(1, k / 4), [h for q in S.heads_of(self.over["rows"], self.over["info"], None) for h in q] if self.over.get("rows") and not self.insert else ((0, H - 260, W, H),) if self.top else ())
            elif seen:
                r = self.over["rows"][who]; S.bubble(c, who, b, (r["x"], r["top"]), "long", k / 6, *S.heads_of(self.over["rows"], self.over["info"], who))
            else:
                from longform import inserts as I
                spot = I.SPOT.get(str(self.insert)); S.bubble(c, who, b, spot or (W / 2, H - 40), "long", k / 6, tail=bool(spot))
        if tag:
            c.push_group(); P.plate_text(c, {"station": "Trạm radio của bác Tín", "lookout": "Đường cao trên đồi"}.get(s["scene"]["scene"], P.PLACES.get(s["scene"]["scene"], ("",))[0]), s["scene"]["tag"], 60, 48, min(1, t / .3), True); c.pop_group_to_source(); c.paint_with_alpha(min(1, (2.2 - t) / .3))
        im.flush(); a = arr(im).copy(); ys, xs = np.nonzero(a[..., 3].any(1))[0], np.nonzero(a[..., 3].any(0))[0]
        if not len(ys):
            return None
        box = (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1); self.over[key] = (a[box[0]:box[1], box[2]:box[3]], box); return self.over[key]

    def caption(self, c, t, k, heads=()):
        """Phụ đề lời dẫn ở đáy khung; nếu đáy đang có mặt nhân vật thì đưa lên trên."""
        import ink
        L = S.wrap(t, 40, 1500); h = 54 * len(L) + 30; w = max(ink.mask(x, 40, "inter")[1] for x in L) + 70; x0, y0 = (W - w) / 2, H - 56 - h
        hit = lambda y: any(x0 < q[2] and x0 + w > q[0] and y < q[3] and y + h > q[1] for q in heads)
        y0 = 130 if hit(y0) and not hit(130) else y0; c.push_group(); c.rectangle(x0, y0, w, h); c.set_source_rgba(.04, .06, .10, .74); c.fill(); c.rectangle(x0, y0, 9, h); c.set_source_rgb(*E.rgb("#FFC400")); c.fill()
        for i, x in enumerate(L):
            ink.label(c, x, W / 2, y0 + 15 + 54 * (i + .5), 40, "FFFFFF", "inter", 1560, "m")
        c.pop_group_to_source(); c.paint_with_alpha(k)

    def logo(self, night=False):
        if not hasattr(Painter, "_logo"):
            import wordmark
            Painter._logo = {}
            for k in (False, True):                               # nền tối thì chữ trắng
                im = ca.ImageSurface(ca.FORMAT_ARGB32, W, H); c = ca.Context(im); wordmark.draw(c, W - 300, 40, 240, dark=not k); im.flush(); a = arr(im).copy(); ys, xs = np.nonzero(a[..., 3].any(1))[0], np.nonzero(a[..., 3].any(0))[0]; Painter._logo[k] = (a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1))
        return Painter._logo[bool(night)]

    def frame(self, j, f, bare=False):
        """Khung BGR thứ f của shot j."""
        self.open(j); s = self.s; m = base(s)
        if f < m:                                                 # bản đồ mở cảnh, cuối bản đồ mở vòng tròn vào cảnh
            prev = None; p = dict(place=s["scene"]["map"], when=s["scene"]["when"], note=s["scene"]["note"]); im, at = P.frame(p, f / FPS, "long", prev); k = (f - (m - 11)) / 11
            if k > 0:
                z = self.frame(j, m, True); b = np.dstack([z, np.full(z.shape[:2], 255, np.uint8)]).copy(); sb = ca.ImageSurface.create_for_data(bytearray(b.tobytes()), ca.FORMAT_RGB24, W, H, W * 4); im = P.into(im, sb, at, k)
            out = arr(im)[..., :3].copy()
        else:
            t = (f - m) / FPS; T = (s["n"] - m) / FPS; a = self.layer(t)[..., :3]; still = self.insert and str(self.insert).startswith(("title", "end", "overview", "sea")); z = 1 if still else 1.02 + abs(self.push) / 2 + self.push * (t / T - .5)
            if self.look:
                from visual_v22 import look
                hit = t if set(str(s["opt"].get("sfx", "")).split(",")) & look.HIT and t < .5 else 0; a = look.cam_move(np.ascontiguousarray(a), t, T, getattr(self, "cur", None) or ("insert" if self.insert else self.kind), self.j, hit, bool(still)); z = 1
            if z != 1:
                cx, cy = W / 2, H * .46; a = cv2.warpAffine(a, np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            out = np.array(a, copy=True)
            if not bare:
                w = self.words(t); w and blend(out, *w)
        new = j == 0 or self.film["shots"][j - 1]["scene"]["id"] != s["scene"]["id"]; mem = {s["scene"]["scene"], self.film["shots"][j - 1]["scene"]["scene"] if j else ""} & {"memory"}; dark = 1 if mem and new else min(1, (f + 1) / 8) if new and j else min(1, (f + 1) / 20) if j == 0 else 1
        if not bare:
            last = j + 1 == len(self.film["shots"]); nxt = not last and self.film["shots"][j + 1]["scene"]["id"] != s["scene"]["id"] and "memory" not in (s["scene"]["scene"], self.film["shots"][j + 1]["scene"]["scene"]); left = s["n"] - 1 - f
            dark = min(dark, left / 8 if nxt else left / 24 if last else 1)
            if dark < 1:
                out = cv2.convertScaleAbs(out, alpha=max(0, dark))
            if not (s["scene"]["scene"] == "black"):
                blend(out, *self.logo(s["scene"]["when"] == "night" or str(self.insert) in ("end", "window_night", "bed", "bed_glow", "forget", "forget2", "playback2", "touch2")))
        return out


def blend(out, a, box):
    y0, y1, x0, x1 = box; r = out[y0:y1, x0:x1].astype(np.uint16); k = 255 - a[..., 3:4].astype(np.uint16); out[y0:y1, x0:x1] = np.minimum(255, a[..., :3] + (r * k + 127) // 255).astype(np.uint8)


def render_part(job):
    film, clips, js, path, crf = job; cv2.setNumThreads(1); p = Painter(film, clips); done = Path(path)
    if done.exists():
        return path
    tmp = done.with_suffix(".tmp.mp4"); ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "60", "-x264-params", "keyint=60:scenecut=40", "-threads", "1", "-video_track_timescale", "15360", str(tmp)], stdin=subprocess.PIPE)
    for j in js:
        for f in range(film["shots"][j]["n"]):
            ff.stdin.write(p.frame(j, f).tobytes())
    ff.stdin.close(); E.require(ff.wait() == 0, f"ffmpeg lỗi ở {path}"); tmp.replace(done); print("XONG PHẦN", done.name, js[0], "→", js[-1], flush=True); return path


def picture(film, clips, work, workers):
    """Chia phim thành nhiều phần dựng song song; phần nào xong thì lần sau dùng lại."""
    code = hashlib.sha256(b"".join(p.read_bytes() for p in sorted([*ROOT.glob("visual_v22/*.py"), ROOT / "visual_v22/manifest.json", ROOT / "longform/inserts.py", ROOT / "longform/inserts_b.py", ROOT / "longform/build.py", ROOT / "longform/film.py"]))).hexdigest(); parts, cur, n = [], [], 0; size = max(300, film["frames"] // max(8, workers * 5))
    for j, s in enumerate(film["shots"]):
        cur.append(j); n += s["n"]
        if n >= size:
            parts.append(cur); cur, n = [], 0
    parts += [cur] if cur else []; d = work / "parts"; d.mkdir(exist_ok=True); jobs = []
    for js in parts:
        k = hashlib.sha256((code + json.dumps([{a: b for a, b in film["shots"][j].items() if a != "f0"} for j in js], sort_keys=True, ensure_ascii=False)).encode() + (b"".join(clips[j].tobytes() for j in js if j in clips) if clips else b"")).hexdigest()[:16]; jobs.append((film, {j: clips[j] for j in js if j in clips} if clips else None, js, str(d / f"{js[0]:03d}_{k}.mp4"), 18))
    with ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn")) as pool:      # fork sau khi OpenCV đã mở luồng thì treo cứng
        out = list(pool.map(render_part, jobs))
    (work / "list.txt").write_text("".join(f"file '{p}'\n" for p in out)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", str(work / "silent.mp4")], check=True)
    n = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(work / "silent.mp4")])); E.require(n == film["frames"], f"hình {n} khung, cần {film['frames']}")


# ---------- tiếng
def sound(film, clips, work):
    N = film["frames"] * X.SR // FPS + X.SR * 4; vo = np.zeros(N, np.float32); bed = np.zeros((N, 2), np.float32); fx = np.zeros(N, np.float32)
    def put(bus, x, sec, g=1.0):
        a = int(sec * X.SR); n = min(len(x), N - a)
        if n > 0:
            bus[a:a + n] += (x[:n] * g).astype(np.float32)
    runs = []                                                     # nhạc: gộp các shot liền nhau cùng không khí
    for j, s in enumerate(film["shots"]):
        t = (s["f0"] + base(s)) / FPS; sc = s["scene"]
        if runs and runs[-1][0] == s["music"]:
            runs[-1][2] = s["f0"] + s["n"]
        else:
            runs.append([s["music"], s["f0"], s["f0"] + s["n"]])
        if s["text"] and clips:
            put(vo, X.voice_fx(clips[j], s["who"], sc["scene"], 1.0), t + s["lead"])
        r = replayed(film, s)
        if r is not None and clips:
            put(vo, X.tape(clips[r], fade="forget" in str(s["opt"].get("insert"))), t + .5)
        for i, n in enumerate(str(s["opt"].get("sfx", "")).split(",") if s["opt"].get("sfx") else []):
            put(fx, X.SFX[n](), t + .05, .9)
        if base(s):
            put(fx, X.SFX["glint"](), s["f0"] / FPS + 1.05, .7)
    mus = np.zeros((N, 2), np.float32)                             # nhạc bản 2 (longform/score.py): mỗi cảnh một đoạn quanh giai điệu ru
    for i, (k, a, b) in enumerate(runs):
        if k != "none" and film.get("music", True):
            x = SC.cue({"calm": "warm"}.get(k, k), (b - a) / FPS, i); n_ = min(len(x), N - int(a / FPS * X.SR)); mus[int(a / FPS * X.SR):int(a / FPS * X.SR) + n_] += x[:n_].astype(np.float32)
    seen = {}
    for s in film["shots"]:
        seen.setdefault(s["scene"]["id"], [s["scene"], s["f0"], 0])[2] = s["f0"] + s["n"]
    for i, (sc, a, b) in seen.items():
        put(fx, X.ambience(sc["scene"], sc["when"], (b - a) / FPS, i), a / FPS)
    n = film["frames"] * X.SR // FPS; mix = X.duck(bed + fx[:, None] * .8, vo)[:n] * .95 + X.duck(mus, vo, 11.0)[:n] + vo[:n, None]; mix = np.tanh(mix * .95) ; pk = np.abs(mix).max(); mix = mix / max(1, pk / .95)
    with wave.open(str(work / "mix.wav"), "wb") as w:
        w.setparams((2, 2, X.SR, 0, "NONE", "")); w.writeframes((mix * 32767).astype("<i2").tobytes())


def srt(film, path):
    out, i = [], 0; st = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
    for s in film["shots"]:
        if s["text"]:
            a = (s["f0"] + base(s)) / FPS + s["lead"]; bits = S.chunks(F.shown(s["text"])); n = sum(len(b.split()) for b in bits)
            for b in bits:
                d = s["speech"] * len(b.split()) / n; i += 1; name = S.NAMES.get(s["who"]); out.append(f"{i}\n{st(a)} --> {st(a + d)}\n{name + ': ' if name else ''}{b}\n"); a += d
    path.write_text("\n".join(out), encoding="utf-8")


def cover(meta, path):
    """Bìa 16:9. Có "thumb" trong T..json thì dựng theo style kênh (longform/thumb.py); không thì Cục Lạ trước bức tường có tên mình."""
    if meta.get("thumb"):
        from longform import thumb
        return thumb.make(meta["thumb"], path)
    from longform import inserts as I
    im = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1); I.wall(c); I.carve(c, "CỤC LẠ", 1330, 720, 250); I.notes(c, 1330, 890); I.glow(c, 1330, 720, 820, (1, .80, .32), .42); I.actor(c, "cucla", "surprise", 430, 1040, 880); I.actor(c, "bip", "bip_alert", 840, 1040, 330)
    for i, t in enumerate(meta["cover"]):
        import ink
        sz = 98; w = ink.mask(t, sz, "black")[1]; x, y = W - 60 - w, 80 + i * 134; E.fill(c, [(x - 30, y - 14), (W - 24, y - 14), (W - 24, y + 108), (x - 30, y + 108)], E.rgb("#0B0E16" if i else "#FFC400"), 0); ink.label(c, t, x, y + 47, sz, "FFC400" if i else "0B0E16", "black", 1700, "l")
    import wordmark
    wordmark.draw(c, 50, 40, 270, dark=True); cv2.imwrite(str(path), arr(im)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def sheet(film, path, clips=None, pick=None):
    p = Painter(film, clips); js = pick or range(len(film["shots"])); n = len(js); c = 8; o = np.zeros(((n + c - 1) // c * 180, c * 320, 3), np.uint8)
    for i, j in enumerate(js):
        s = film["shots"][j]
        try:
            z = p.frame(j, base(s) + int((s["n"] - base(s)) * .62))
        except Exception as e:
            raise RuntimeError(f"dòng {s['no']} {s['scene']['scene']} {s['opt']}: {e}") from e
        o[i // c * 180:i // c * 180 + 180, i % c * 320:i % c * 320 + 320] = cv2.resize(z, (320, 180), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(path), o, [cv2.IMWRITE_JPEG_QUALITY, 90])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script", type=Path); ap.add_argument("--until", default="deliver"); ap.add_argument("--no-voice", action="store_true"); ap.add_argument("--no-asr", action="store_true"); ap.add_argument("--check-voices", action="store_true"); ap.add_argument("--sheet", action="store_true"); ap.add_argument("--workers", type=int, default=os.cpu_count()); a = ap.parse_args()
    film = F.read(a.script); meta = json.loads(a.script.with_suffix(".json").read_text(encoding="utf-8")); work = ROOT / "work" / meta["slug"]; work.mkdir(parents=True, exist_ok=True); clips = None
    if a.check_voices:
        _, missing = load_voices(film, ROOT / "voice-bank", work, not a.no_asr, True); print("CÒN THIẾU", missing or "không", (work / "voice_cut.json").read_text(), flush=True); return
    if not a.no_voice:
        clips, missing = load_voices(film, ROOT / "voice-bank", work, not a.no_asr)
        if missing:
            print("CHỜ GIỌNG:", " ".join(missing), flush=True); sys.exit(3)
    film["tight"] = meta.get("tight", True)
    if clips and film["tight"]:                                     # gọn lời: bỏ lặng thừa trong file giọng (19/12/2026)
        clips = {k: X.tighten(v) for k, v in clips.items()}
    film["music"] = meta.get("music", True); film["look"] = meta.get("look", True); film["hook"] = meta.get("hook"); film["next"] = meta.get("next", ""); timeline(film, clips); (work / "plan.json").write_text(json.dumps(film, ensure_ascii=False, indent=1)); print("PHIM", len(film["shots"]), "đoạn", round(film["frames"] / FPS / 60, 2), "phút", flush=True)
    if a.sheet:
        sheet(film, work / "sheet.jpg", clips)
    if a.until == "plan":
        return
    E.require(480 <= film["frames"] / FPS <= 1200, "thời lượng ngoài 8–20 phút")
    sound(film, clips, work)
    if a.until == "audio":
        return
    picture(film, clips, work, a.workers)
    if a.until == "picture":
        return
    out = work / f"Cucla-{meta['slug']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(work / "silent.mp4"), "-i", str(work / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{film['frames'] / FPS:.6f}", "-movflags", "+faststart", str(out)], check=True)
    srt(film, work / f"Cucla-{meta['slug']}.srt"); cover(meta, work / "cover.jpg"); from longform.delivery import verify
    q = verify(out); E.require(q["frames"] == film["frames"], "số khung master"); (work / "qc.json").write_text(json.dumps(dict(status="HOLD", publish=False, technical=q), indent=1)); print("MASTER", q, flush=True)
    if a.until == "film":
        return
    from longform import route
    os.environ.setdefault("CUCLA_BACKEND_URL", "https://cucla-review.cucla-studio.workers.dev"); route.deliver(work, meta, out, work / f"Cucla-{meta['slug']}.srt", work / "cover.jpg", int(os.environ.get("GITHUB_RUN_ID", "1")), os.environ.get("GITHUB_SHA") or "0" * 40)


if __name__ == "__main__":
    main()
