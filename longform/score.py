"""Nhạc nền phim dài (bản 2, 19/12/2026) — học cách phim hoạt hình kể chuyện dùng nhạc:
  · nhạc theo từng cảnh, đoạn ngắn, có khoảng nghỉ; không trải suốt phim
  · mọi bản đều xoay quanh giai điệu ru của cô Hạnh (SONG, bội số 47 Hz) chơi theo không khí khác nhau
  · nhỏ dưới lời, to lên khi không có thoại; im trước cú lật; kết phim vang lên đủ dàn.
Tự tổng hợp hoàn toàn, 48 kHz stereo."""
import numpy as np

from longform.soundtrack import SONG, SR, T, band, env, low, noise, reverb

F47 = 47.0
# hợp âm trong hệ bội số 47 Hz (luôn hòa với tiếng 47 Hz của phim)
PROG = {"major": ((8, 10, 12), (6, 8, 10), (9, 12, 15), (8, 10, 12)),
        "minor": ((10, 12, 15), (8, 10, 12), (9, 12, 15), (10, 12, 15)),
        "dark":  ((5, 6, 7.5), (4.5, 6, 7.5), (5, 6, 7.5), (4, 5, 6))}


def pan(x, p):
    return np.stack([x * np.sqrt(1 - p), x * np.sqrt(p)], 1)


def piano(f, d=2.4):
    t = T(d); x = sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * (1.6 + .9 * k)) for k, a in ((1, 1), (2, .45), (3, .2), (4, .08)))
    return x * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .2)


def pluck(f, d=1.6, seed=0):
    n = int(SR / f); buf = np.random.default_rng(seed).uniform(-1, 1, n); out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        out[i:i + n] = buf[:min(n, len(out) - i)]; buf = .996 * .5 * (buf + np.roll(buf, -1)); i += n
    return low(out, 3200) * np.minimum(1, (d - T(d)) / .15)


def bell(f, d=3.0):
    t = T(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dd) for k, a, dd in ((1, 1, 1.4), (2.76, .3, 3), (5.4, .12, 5))) * np.minimum(1, t / .003)


def strings(f, d, att=1.2):
    t = T(d); x = 0
    for det in (.996, 1.0, 1.004):
        ph = (f * det * t) % 1; x = x + (2 * ph - 1)
    x = low(low(x / 3, min(2400, f * 5)), 2600) * (1 + .04 * np.sin(2 * np.pi * 5.2 * t))
    return x * env(t, att, min(1.5, d / 2))


def bass(f, d=.5):
    t = T(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(1, t / .01)


def kick(d=.35):
    t = T(d); f = 50 + 70 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def shaker(d=.12, seed=0):
    t = T(d); return band(noise(d, seed), 4000, 9000) * np.exp(-t * 40)


def place(out, x, sec, g=1.0, p=.5):
    a = int(sec * SR)
    if a >= len(out): return
    y = pan(x, p) if x.ndim == 1 else x; n = min(len(y), len(out) - a); out[a:a + n] += y[:n] * g


def theme(out, start, inst, step, octv=1.0, g=1.0, p=.5, var=0):
    """Giai điệu ru (SONG). var đổi câu sau cho đỡ lặp: 0 nguyên bản, 1 đảo lên, 2 chỉ ba nốt đầu."""
    notes = list(SONG) if var != 2 else list(SONG[:3])
    if var == 1: notes = [(n + (2 if i >= 3 else 0), d) for i, (n, d) in enumerate(notes)]
    tt = start
    for n, d in notes:
        place(out, inst(F47 * n * octv), tt, g, p); tt += d * step
    return tt


def cue(kind, s, seed=0):
    """Một đoạn nhạc cho một cảnh. kind: warm wonder mystery tension sad adventure comic end."""
    out = np.zeros((int((s + 4) * SR), 2)); r = np.random.default_rng(seed + 101); var = seed % 3
    bar = {"warm": 2.2, "wonder": 2.3, "mystery": 2.6, "tension": 1.6, "sad": 2.8, "adventure": 1.8, "comic": 1.4, "end": 2.4}[kind]
    prog = PROG["minor" if kind in ("sad", "mystery") else "dark" if kind == "tension" else "major"]
    nb = int(np.ceil(s / bar))
    for b in range(nb):
        t0 = b * bar; ch = prog[(b + var) % 4]
        if kind in ("warm", "end", "sad", "wonder", "mystery"):                                   # lớp đệm dây
            for i, n in enumerate(ch):
                place(out, strings(F47 * n * (.5 if kind != "wonder" else 1), bar + .4, .35 if kind != "mystery" else .8), t0, (.07 if kind in ("end", "sad") else .04), .3 + .2 * i)
        arp = {"wonder": (bell, .06), "mystery": (lambda f: piano(f * .5, 1.2), .10), "sad": (lambda f: piano(f, 1.6), .12), "end": (lambda f: piano(f, 1.4), .13)}.get(kind)
        if arp:                                                                                 # rải nốt móc đơn cho nhạc luôn chạy
            inst, g = arp
            for q in range(8):
                place(out, inst(F47 * ch[(0, 1, 2, 1, 2, 1, 0, 1)[q]] * (2 if q in (3, 4) else 1)), t0 + q * bar / 8, g, .3 + .4 * (q % 2))
        if kind in ("warm", "end", "adventure"):                                                # trống nhẹ phách 1, 3 và lắc móc đơn
            for q in (0, 2):
                place(out, kick(), t0 + q * bar / 4, .30)
            for q in range(8):
                place(out, shaker(.08, b * 16 + q), t0 + q * bar / 8, .06 if q % 2 else .03, .65)
        if kind == "mystery":
            for q in range(4):
                place(out, shaker(.05, b * 4 + q), t0 + q * bar / 4 + bar / 8, .04, .7)
        if kind == "warm":                                                                      # guitar rải
            for q in range(8):
                n = ch[(0, 1, 2, 1, 0, 2, 1, 2)[q]]; place(out, pluck(F47 * n, 1.4, seed + q), t0 + q * bar / 8, .16, .35 + .3 * (q % 2))
                if q % 2: place(out, shaker(.1, b * 8 + q), t0 + q * bar / 8, .05, .65)
            place(out, bass(F47 * ch[0] / 4, .5), t0, .35)
        if kind == "adventure":
            for q in range(8):
                place(out, pluck(F47 * ch[q % 3] * (2 if q % 4 == 3 else 1), .9, q), t0 + q * bar / 8, .17, .3 + .4 * (q % 2)); place(out, shaker(.12, b * 8 + q), t0 + q * bar / 8, .10 if q % 2 else .05, .6)
            place(out, bass(F47 * ch[0] / 4, .6), t0, .5); place(out, bass(F47 * ch[0] / 4, .6), t0 + bar / 2, .4)
        if kind == "tension":                                                                   # nhịp trầm dồn
            for q in range(8):
                place(out, bass(F47 * ch[0] / 2, .3), t0 + q * bar / 8, .45 if q % 4 == 0 else .25)
            place(out, strings(F47 * ch[1] * (1 + .03 * b), bar + .3, .3), t0, .05, .7)
        if kind == "comic":
            for q, k in enumerate((0, 2, 1, 2)):
                place(out, pluck(F47 * ch[k] * 2, .3, q), t0 + q * bar / 4, .22, .3 + .4 * (q % 2))
        if kind == "mystery" and b % 2 == 1:                                                   # nốt piano thưa, trầm
            for q in range(3):
                if r.random() < .8: place(out, piano(F47 * ch[int(r.integers(0, 3))] * .5, 3.0), t0 + q * bar / 3 + r.random() * .2, .22, .3 + .4 * r.random())
        if kind == "wonder":
            for q in range(6):
                place(out, bell(F47 * ch[q % 3] * 2), t0 + q * bar / 6, .07, .2 + .6 * (q % 2))
    # giai điệu chủ đề, mỗi kiểu một nhạc cụ, vào sau 1 ô nhịp để có khoảng thở
    lead = {"warm": (piano, .42, 1.0, .32), "wonder": (bell, .38, 2.0, .16), "sad": (lambda f: strings(f, 1.8, .25), .55, 1.0, .16),
            "end": (piano, .45, 1.0, .36), "mystery": (piano, .6, .5, .22), "adventure": (lambda f: pluck(f, 1.0, 3), .3, 2.0, .2)}.get(kind)
    if lead and s > bar * 1.5:
        inst, step, oc, g = lead; tt = bar; k = 0
        while tt + 6 * step < s - 1.5:
            tt = theme(out, tt, inst, step, oc, g, .45, (var + k) % 3) + bar * (1.5 if kind != "end" else .6); k += 1
    if kind == "end":
        theme(out, bar * .5, lambda f: strings(f, 2.4, .4), .7, 2.0, .10, .6, 0)
    out = out[:int(s * SR)]
    wet = np.stack([reverb(out[:, i], 2.6 if kind in ("sad", "mystery", "end", "wonder") else 1.6, .32, 7 + i)[:len(out)] for i in range(2)], 1)
    e = env(T(s)[:len(wet)], min(1.8, s / 3), min(2.4, s / 3)); y = wet * e[:, None]
    rms = np.sqrt((y ** 2).mean()) + 1e-9; return y * (10 ** (-24 / 20) / rms) * {"tension": 1.1, "end": 1.25, "comic": .9}.get(kind, 1.0)


def sting(kind="reveal"):
    """Tiếng nhấn đúng mốc: reveal (trầm + lấp lánh), pop (vui, ngắn)."""
    if kind == "pop":
        return pan(np.concatenate([pluck(F47 * 12, .18, 1), pluck(F47 * 16, .5, 2)]), .5) * .5
    t = T(3.0); x = np.sin(2 * np.pi * 47 * t) * np.exp(-t * 2.2) * .9 + sum(bell(F47 * n * 2, 3.0) * .12 for n in (10, 12, 15))
    return np.stack([reverb(x, 2.8, .4, 3)[:len(t)], reverb(x, 2.8, .4, 4)[:len(t)]], 1) * .5
