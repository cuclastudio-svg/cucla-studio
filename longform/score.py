"""Nhạc nền phim dài (bản 3, 19/12/2026) — dựng theo số đo phim mẫu "Bụi Đời Vườn Chuối":
nốt chuẩn 12 cung (không dùng bội số 47 Hz cho nhạc nữa), cảnh vui 104–117 nhịp/phút giọng trưởng, cảnh buồn 80 nhịp/phút giọng thứ,
mật độ 3–5 nốt/giây, mỗi bản chỉ 3–4 lớp sạch: bè trầm + hợp âm + giai điệu (+ gõ nhẹ ở cảnh vui).
Giai điệu ru của cô Hạnh chuyển sang nốt chuẩn: bậc 3-5-2-1-2-3 của giọng. Tự tổng hợp, 48 kHz stereo."""
import numpy as np

from longform.soundtrack import SR, T, band, env, low, noise, reverb

NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def midi(name, octv):
    return 12 * (octv + 1) + NOTE[name]


def pan(x, p):
    return np.stack([x * np.sqrt(1 - p), x * np.sqrt(p)], 1)


def place(out, x, sec, g=1.0, p=.5):
    a = int(sec * SR)
    if a >= len(out) or a < 0: return
    y = pan(x, p) if x.ndim == 1 else x; n = min(len(y), len(out) - a); out[a:a + n] += y[:n] * g


# ---------- nhạc cụ (tiếng gọn, ít vang)
def uke(f, d=.9):
    """Đàn dây gảy sáng, tắt nhanh (kiểu ukulele/guitar mộc)."""
    n = max(2, int(SR / f)); buf = np.random.default_rng(int(f)).uniform(-1, 1, n); out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        out[i:i + n] = buf[:min(n, len(out) - i)]; buf = .993 * .5 * (buf + np.roll(buf, -1)); i += n
    return low(out, 4200) * np.minimum(1, (d - T(d)) / .08)


def marimba(f, d=.8):
    """Gõ gỗ ấm, tròn tiếng: tiếng vui sạch thay cho đàn gảy."""
    t = T(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .18 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)) * np.minimum(1, t / .003)


def piano(f, d=1.6):
    t = T(d); x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.2 + 1.1 * k)) for k, a in ((1, 1), (2, .4), (3, .15), (4, .05)))
    return x * np.minimum(1, t / .005) * np.minimum(1, (d - t) / .15)


def glock(f, d=1.2):
    t = T(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) + .25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * np.minimum(1, t / .002)


def pizz(f, d=.35):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 14) * np.minimum(1, t / .003)


def strings(f, d, att=.35):
    t = T(d); x = sum(np.sin(2 * np.pi * f * det * t + k) + .35 * np.sin(4 * np.pi * f * det * t) for k, det in enumerate((.997, 1.0, 1.003)))
    return low(x / 3, 3000) * env(t, att, min(.6, d / 3))


def bassn(f, d=.4):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .05)


def kick(d=.3):
    t = T(d); return np.sin(2 * np.pi * np.cumsum(48 + 60 * np.exp(-t * 35)) / SR) * np.exp(-t * 12)


def shaker(d=.06, seed=0):
    t = T(d); return band(noise(d, seed), 5000, 10000) * np.exp(-t * 60)


# ---------- các bản (giọng, nhịp/phút, vòng hợp âm theo bậc)
KEYS = {  # tên: (chủ âm, trưởng/thứ, bpm, vòng hợp âm bậc)
    "warm": ("C", 1, 104, (1, 5, 6, 4)), "adventure": ("D", 1, 116, (1, 4, 5, 4)), "comic": ("F", 1, 117, (1, 5, 1, 5)),
    "wonder": ("F", 1, 100, (1, 3, 4, 5)), "sad": ("G", 0, 80, (1, 6, 3, 7)), "mystery": ("D", 0, 90, (1, 6, 1, 7)),
    "tension": ("D", 0, 100, (1, 1, 6, 7)), "end": ("G", 1, 117, (1, 5, 6, 4))}
MAJ, MIN = (0, 2, 4, 5, 7, 9, 11), (0, 2, 3, 5, 7, 8, 10)


def degree(root, major, d, octv=4):
    sc = MAJ if major else MIN; d -= 1; return midi(root, octv) + sc[d % 7] + 12 * (d // 7)


def chord(root, major, d, octv=3):
    return [degree(root, major, d + k, octv) for k in (0, 2, 4)]


LULLABY = ((3, 1), (5, 1), (2, 2), (1, 1), (2, 1), (3, 2))          # bậc, số phách — giai điệu ru cô Hạnh trên nốt chuẩn


def cue(kind, s, seed=0):
    root, major, bpm, prog = KEYS.get(kind, KEYS["warm"]); beat = 60 / bpm; bar = 4 * beat
    out = np.zeros((int((s + 3) * SR), 2)); nb = int(np.ceil(s / bar)); var = seed % 2
    for b in range(nb):
        t0 = b * bar; d = prog[(b + var * 2) % 4]; ch = chord(root, major, d, 3); bn = degree(root, major, d, 2)
        if kind in ("warm", "adventure"):                     # gõ gỗ rải nốt móc đơn + bè trầm pizz + lắc khẽ phách lẻ
            pat = (0, 2, 1, 2, 0, 2, 1, 2) if kind == "warm" else (0, 1, 2, 1, 0, 2, 1, 2)
            for q, k in enumerate(pat):
                place(out, marimba(hz(ch[k] + 12)), t0 + q * beat / 2, .20 if q % 2 == 0 else .13, .4 + .2 * (q % 2))
            for q in range(4 if kind == "adventure" else 2):
                place(out, pizz(hz(bn + (7 if q % 2 else 0)), .4), t0 + q * beat * (1 if kind == "adventure" else 2), .38, .5)
            for q in range(4):
                place(out, shaker(.04, b * 8 + q), t0 + q * beat + beat / 2, .025, .65)
            if kind == "adventure":
                for q in (0, 2): place(out, kick(), t0 + q * beat, .25)
        elif kind == "comic":
            for q in range(4):
                place(out, pizz(hz(bn if q % 2 == 0 else bn + 7)), t0 + q * beat, .4, .4)
                place(out, pizz(hz(ch[(q + 1) % 3] + 12)), t0 + q * beat + beat / 2, .25, .6)
        elif kind in ("sad", "end", "wonder"):                # piano/chuông rải móc đơn + dây nền nhẹ
            inst = glock if kind == "wonder" else piano
            for q in range(8):
                m = ch[(0, 1, 2, 1, 2, 1, 0, 1)[q]] + 12 + (12 if q in (3, 4) and kind == "wonder" else 0)
                place(out, inst(hz(m), 1.4), t0 + q * beat / 2, .16 if kind != "wonder" else .10, .35 + .3 * (q % 2))
            for m in ch:
                place(out, strings(hz(m), bar + .2), t0, .035 if kind != "end" else .05, .5)
            place(out, bassn(hz(bn), bar * .9), t0, .22)
            if kind == "end":
                for q in (0, 2): place(out, kick(), t0 + q * beat, .22)
        elif kind == "mystery":                               # nốt trầm piano móc đơn nhẹ + chuông thưa
            for q in range(8):
                place(out, piano(hz(bn + 12 + (12 if q % 2 else 0)), .6), t0 + q * beat / 2, .14 if q % 2 else .2, .45)
            if b % 2: place(out, glock(hz(ch[2] + 24), 2.0), t0 + beat * 2.5, .06, .7)
        elif kind == "tension":                               # nhịp móc kép trầm + dây đi lên
            for q in range(16):
                place(out, piano(hz(bn + 12), beat / 4 * .95), t0 + q * beat / 4, .22 if q % 4 == 0 else .12); place(out, bassn(hz(bn), beat * .9), t0 + q * beat / 4, .12) if q % 4 == 0 else None
            place(out, strings(hz(ch[2] + 12 + (b % 4)), bar + .1, .2), t0, .04, .6)
            for q in (0, 2): place(out, kick(), t0 + q * beat, .18)
    lead = {"warm": (glock, 12, .18), "adventure": (glock, 12, .16), "end": (piano, 12, .26), "sad": (piano, 12, .2), "wonder": (glock, 24, .14)}.get(kind)
    if lead and s > bar * 2:                                   # giai điệu ru vào từ ô nhịp 2, nghỉ 2 ô rồi lặp
        inst, up, g = lead; tt = bar
        while tt + 8 * beat < s - 1:
            for dg, n in LULLABY:
                place(out, inst(hz(degree(root, major, dg, 4) + up - 12), n * beat * 1.1), tt, g, .5); tt += n * beat
            tt += bar * 2
    out = out[:int(s * SR)]
    wet = np.stack([reverb(out[:, i], 1.2, .12, 7 + i)[:len(out)] for i in range(2)], 1)
    e = env(T(s)[:len(wet)], min(1.0, s / 4), min(1.6, s / 3)); y = wet * e[:, None]
    rms = np.sqrt((y ** 2).mean()) + 1e-9; return y * (10 ** (-24 / 20) / rms)


def sting(kind="reveal"):
    """Tiếng nhấn: reveal (một hợp âm piano trầm + chuông), pop (hai nốt pizz vui)."""
    if kind == "pop":
        return pan(np.concatenate([pizz(hz(77), .12), pizz(hz(84), .4)]), .5) * .6
    x = sum(piano(hz(m), 2.5) for m in (38, 50, 57, 62)) * .3 + glock(hz(86), 2.5)[:int(2.5 * SR)] * .15
    return pan(x, .5) * .8
