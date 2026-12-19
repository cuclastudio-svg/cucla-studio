"""Nhạc, hiệu ứng và phối tiếng cho phim dài. Tất cả tự tổng hợp, không dùng mẫu ngoài. 48 kHz."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 48000
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda s: np.arange(int(s * SR)) / SR


def band(x, lo, hi, n=2):
    return sosfilt(butter(n, [max(20, lo), min(hi, SR / 2 - 100)], "band", fs=SR, output="sos"), x)


def low(x, f):
    return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)


def noise(s, seed):
    return np.random.default_rng(seed).standard_normal(int(s * SR))


def env(t, a, r):
    return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, np.maximum(0, (t[-1] - t)) / max(r, 1e-4))


def ring(f, s, d, parts=((1, 1), (2, .35), (3, .12))):
    t = T(s); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d * (1 + .35 * (k - 1))) for k, a in parts) * np.minimum(1, t / .004)


def reverb(x, s=1.6, wet=.3, seed=1):
    t = T(s); ir = noise(s, seed) * np.exp(-t * 6.9 / s); ir = band(ir, 180, 5200); ir /= np.sqrt((ir ** 2).sum()); return np.concatenate([x, np.zeros(len(ir))]) * (1 - wet) + wet * np.concatenate([fftconvolve(x, ir), [0]])[:len(x) + len(ir)]


# Giai điệu của tần số 47: mọi nốt là bội của 47 Hz nên tự hòa âm. 470–564–423 là ba nốt khắc trên tường; câu sau 376–423–470 bỏ lửng để muốn nghe lại.
SONG = ((10, .95), (12, .95), (9, 2.1), (8, .80), (9, .80), (10, 2.9))


def hum(notes, seed=0, oct_=.5, breath=.05):
    """Người ngân ‘ưm’ khép miệng: nốt nối liền nhau, rung nhẹ khi ngân dài, có hơi thở. notes: ((bội của 47, giây), ...)."""
    L = sum(d for _, d in notes) + .5; t = T(L); f = np.zeros(len(t)); p = 0; amp = np.zeros(len(t))
    for n, d in notes:
        a, b = int(p * SR), min(len(t), int((p + d) * SR)); f[a:] = 47 * n * oct_; u = t[a:b] - p; amp[a:b] = (.62 + .38 * np.sin(np.pi * np.minimum(1, u / d)) ** .6) * (1 - .45 * np.exp(-((u - d) / .05) ** 2)); p += d
    tail = int(p * SR); amp[tail:] = np.linspace(amp[tail - 1], 0, len(t) - tail) if tail < len(t) else 0
    k = int(.11 * SR); w = np.hanning(k); w /= w.sum(); f = np.convolve(np.pad(f, k, "edge"), w, "same")[k:-k]; amp = np.convolve(np.pad(amp, k), w, "same")[k:-k]      # luyến giữa các nốt
    f = f * (1 + .0055 * np.sin(2 * np.pi * 4.9 * t) * np.minimum(1, t / .7) + .002 * low(noise(L, seed + 3), 3) * 60 / 47); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(k_ * ph + .7 * k_) for k_, a in ((1, 1), (2, .42), (3, .16), (4, .07), (5, .03))); x = low(x, 1500) + .10 * band(x, 900, 1400)
    return (x * .30 + breath * band(noise(L, seed), 500, 2600) * .5) * amp * env(t, .16, .35)


def glass(n, s=3.6, g=1.0):
    """Một nốt thủy tinh: chuông mềm không gõ gắt, có bóng lấp lánh."""
    t = T(s); f = 47 * n; x = 0
    for k, a, d in ((1, 1, 1.1), (2, .30, 1.7), (3.0, .13, 2.6), (4.0, .06, 3.6), (6.0, .025, 5)):
        x = x + a * np.exp(-t * d) * (np.sin(2 * np.pi * f * k * 1.0012 * t) + np.sin(2 * np.pi * f * k * .9988 * t)) / 2
    return x * np.minimum(1, t / .022) ** 1.2 * g


def sea(s, seed=41, g=.05, per=5.2):
    t = T(s); return (band(noise(s, seed), 250, 2400) * (.35 + .65 * np.sin(np.pi * t / per) ** 2) + .8 * low(noise(s, seed + 1), 240)) * g * env(t, .8, 1.2)


def song(notes=SONG, far=0.0, tail=2.6):
    """Tiếng hát của tần số 47: thủy tinh trong veo, giọng ngân rất mỏng phía sau, hơi sóng biển bao quanh."""
    L = sum(d for _, d in notes) + tail; out = np.zeros(int(L * SR)); p = .15
    for n, d in notes:
        for x in (glass(2 * n, 3.4, .30), glass(n, 4.0, .34)):
            a = int(p * SR); m = min(len(x), len(out) - a); out[a:a + m] += x[:m]
        p += d
    v = hum(notes, 8, 1.0, .10) * .16; a = int(.15 * SR); m = min(len(v), len(out) - a); out[a:a + m] += v[:m]
    t = T(L)[:len(out)]; out += sum(g * np.sin(2 * np.pi * 47 * k * t + k) for k, g in ((4, .030), (6, .020), (8, .012))) * env(t, 1.2, 1.6)
    wet = reverb(out, 3.6, .42 + .3 * far)[:len(out) + SR]; return pad(wet * (1 - .35 * far) * env(T(len(wet) / SR + .001)[:len(wet)], .01, 1.2), sea(L, 41, .05)) * .9


THREE = SONG[:3]


def bip(seq, g=.30):
    out = []
    for f, d in seq:
        t = T(d); k = f * (1 + .10 * np.sin(np.pi * t / d)); p = 2 * np.pi * np.cumsum(k) / SR; out += [(np.sin(p) + .25 * np.sin(2 * p)) * env(t, .012, .05), np.zeros(int(.07 * SR))]
    return np.concatenate(out) * g


def wave_(s, seed, g=.5):
    t = T(s); x = band(noise(s, seed), 120, 2600) * np.sin(np.pi * np.minimum(1, t / s)) ** 1.6; return (x + .6 * low(noise(s, seed + 1), 260) * np.sin(np.pi * t / s) ** 3) * g


def steps(n=4, gap=.34, g=.22, seed=5):
    out = np.zeros(int((n * gap + .3) * SR))
    for i in range(n):
        x = low(noise(.12, seed + i), 420 if i % 2 else 520) * np.exp(-T(.12) * 38); a = int(i * gap * SR); out[a:a + len(x)] += x * g * 3
    return out


def clicks(times, f=2600, d=60, g=.3):
    out = np.zeros(int((max(times) + .3) * SR))
    for i, a in enumerate(times):
        x = ring(f * (1 + .06 * (i % 3)), .25, d); k = int(a * SR); out[k:k + len(x)] += x * g
    return out


def static(s, seed=9, g=.09):
    t = T(s); n = noise(s, seed); w = .55 + .45 * np.sin(2 * np.pi * .9 * t + 2 * np.sin(2.1 * t)); cr = np.where(np.random.default_rng(seed).random(len(t)) > .99985, 1, 0); return (band(n, 700, 5200) * w + 5 * band(cr * n, 900, 6000)) * g * env(t, .08, .2)


def pad(a, b):
    n = max(len(a), len(b)); return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))


SFX = {
    "deep": lambda: low(noise(6, 1), 160) * env(T(6), 1.5, 1.5) * .9,
    "chisel": lambda: reverb(clicks([.6, 1.35, 2.05, 3.0], 1500, 34, .16), 2.6, .7), "wave_big": lambda: wave_(2.6, 11, .9), "wave": lambda: wave_(3.2, 21, .38),
    "motif": lambda: reverb(hum(((10, .62), (12, .62), (9, 1.35)), 2, .5) * .95, 1.1, .16), "motif_tin": lambda: hum(((10, .55), (12, .55), (9, 1.2)), 5, .25) * 1.25,
    "song": lambda: song(), "song_far": lambda: song(THREE, 1.0) * .62, "tone47": lambda: song(((10, 2.2),), .5, 1.8) * .55,
    "sea_night": lambda: sea(7, 51, .16), "beam": lambda: band(noise(6.5, 52), 200, 900) * env(T(6.5), 2.6, 2.6) * (.4 + .6 * np.sin(np.pi * T(6.5) / 6.5) ** 2) * .16,
    "bowls": lambda: pad(np.concatenate([np.zeros(int(.5 * SR)), low(noise(.1, 61), 900) * np.exp(-T(.1) * 50) * .5, np.zeros(int(.35 * SR)), low(noise(.1, 62), 1000) * np.exp(-T(.1) * 50) * .5]), np.concatenate([np.zeros(int(.5 * SR)), ring(1320, .4, 16) * .07, np.zeros(int(.05 * SR)), ring(1480, .4, 16) * .06])),
    "lick": lambda: np.concatenate([np.zeros(int(.9 * SR))] + [np.concatenate([band(noise(.09, 63 + i), 500, 2600) * np.hanning(int(.09 * SR)) * .16, np.zeros(int(.12 * SR))]) for i in range(7)]),
    "cloth": lambda: np.concatenate([np.zeros(int(.3 * SR)), band(noise(.5, 64), 500, 3600) * np.hanning(int(.5 * SR)) * .13, np.zeros(int(.5 * SR)), band(noise(.45, 65), 500, 3200) * np.hanning(int(.45 * SR)) * .11]),
    "market": lambda: market(6.5), "cap_tap": lambda: clicks([.5 + i * .85 for i in range(8)], 2500, 60, .13), "caps_rattle": lambda: clicks([.35 + i * .052 + .004 * (i % 3) for i in range(30)], 2900, 90, .12),
    "drip": lambda: reverb(sum(np.pad(ring(900 + 260 * i, .12, 34) * .10, (int((.5 + 1.3 * i) * SR), int((4 - .5 - 1.3 * i) * SR)))[:int(4 * SR)] for i in range(3)), 2.2, .55),
    "creak": lambda: np.concatenate([np.zeros(int(.9 * SR)), band(noise(.8, 66) * (np.sin(2 * np.pi * (26 + 14 * T(.8)) * T(.8)) > .6), 300, 1500) * env(T(.8), .15, .3) * .30]), "bip_cry2": lambda: bip([(1120, .16), (1000, .26)], .22),
    "end_fx": lambda: end_fx(),
    "gulls": lambda: reverb(sum(np.pad(bip([(1500 + 200 * i, .16), (1250, .22)], .05), (int((.3 + i * 1.1) * SR), int((3 - i * 1.1) * SR)))[:int(3.4 * SR)] for i in range(2)), 1.6, .6),
    "bip1": lambda: bip([(880, .15)]), "bip2": lambda: bip([(860, .13), (1020, .17)]), "bip_cry": lambda: np.concatenate([np.zeros(int(.6 * SR)), bip([(1240, .16), (1120, .16), (1300, .30)], .34)]),
    "sneeze": lambda: np.concatenate([np.zeros(int(.3 * SR)), bip([(700, .18)], .14), band(noise(.22, 3), 900, 7000) * np.exp(-T(.22) * 14) * .34]),
    "steps": lambda: steps(), "steps_echo": lambda: reverb(steps(4, .46, .26), 2.2, .55), "static": lambda: static(3.4), "static_up": lambda: static(1.8, 4, .07) * np.linspace(.3, 2.2, int(1.8 * SR)),
    "cup": lambda: np.concatenate([np.zeros(int(.5 * SR)), band(noise(.7, 6), 500, 2400) * .07 * env(T(.7), .1, .1), ring(1900, .3, 22) * .16]), "knock": lambda: np.concatenate([np.zeros(int(.5 * SR)), low(clicks([0, .24, .48], 240, 46, 1.0), 900)]),
    "shutter": lambda: clicks([0, .07], 3400, 90, .4) + 0, "timer": lambda: clicks([0, .4, .8, 1.1, 1.3], 2100, 60, .12), "hum_low": lambda: sum(g * np.sin(2 * np.pi * 47 * k * T(3.6)) for k, g in ((2, .10), (3, .07), (4, .035))) * env(T(3.6), .9, 1.4),
    "fish": lambda: np.concatenate([np.zeros(int(.35 * SR)), low(noise(.2, 8), 900) * np.exp(-T(.2) * 26) * 1.2]), "roll": lambda: low(noise(1.1, 12), 500) * env(T(1.1), .1, .3) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 3 * T(1.1)))) * .45,
    "crab": lambda: clicks([.1 + .085 * i for i in range(16)], 3000, 120, .07), "caps": lambda: np.concatenate([np.zeros(int(.5 * SR)), clicks([0, .05, .11, .19, .30, .46], 2900, 36, .2)]),
    "glint": lambda: reverb(ring(2093, 1.2, 4) * .12 + np.pad(ring(3136, 1.0, 4) * .09, (int(.2 * SR), 0))[:int(1.2 * SR)], 1.4, .5), "key": lambda: clicks([.1, .22, .40, .52], 3600, 24, .16), "keydrop": lambda: reverb(clicks([.42, .60, .72, .80], 3300, 16, .34), 1.5, .35),
    "wipe": lambda: band(noise(1.7, 14), 900, 5200) * (.5 + .5 * np.sin(2 * np.pi * 1.75 * T(1.7))) * env(T(1.7), .1, .3) * .16, "hit": lambda: np.concatenate([np.zeros(int(1.5 * SR)), reverb(ring(55, 2.0, 2.4) * .9 + ring(110, 2.0, 3) * .3, 2.4, .4)]),
    "alarm": lambda: sum(np.pad(ring(1568, .16, 10) * .24, (int(a * SR), int((1.8 - a) * SR)))[:int(1.8 * SR)] for a in (0, .2, .4, .9, 1.1, 1.3)), "crash": lambda: np.concatenate([np.zeros(int(.42 * SR)), reverb(low(noise(.6, 15), 1300) * np.exp(-T(.6) * 9) * 1.5, 1.6, .35)]),
    "lamp_off": lambda: pad(np.concatenate([np.zeros(int(1.7 * SR)), low(clicks([0, .04], 280, 34, 1.0), 900)]), sea(3.4, 51, .10)), "lamp_set": lambda: np.concatenate([np.zeros(int(3.5 * SR)), low(clicks([0, .06], 360, 44, .8), 1200)]),
    "paper": lambda: np.concatenate([np.zeros(int(.1 * SR)), band(noise(.42, 81), 1600, 8200) * np.hanning(int(.42 * SR)) * .13, np.zeros(int(.12 * SR)), band(noise(.28, 82), 2000, 8600) * np.hanning(int(.28 * SR)) * .09]),
    "pencil": lambda: band(noise(2.4, 83), 2200, 7200) * (np.abs(np.sin(2 * np.pi * 2.6 * T(2.4))) ** 1.5) * env(T(2.4), .05, .2) * .055, "books": lambda: low(clicks([.35, .85, 1.3, 1.75], 260, 38, .55), 1100),
    "kettle": lambda: (lambda t: (np.sin(2 * np.pi * np.cumsum(1350 + 420 * np.minimum(1, t / .7) + 18 * np.sin(2 * np.pi * 11 * t)) / SR) * .10 + band(noise(2.2, 84), 1500, 5000) * .05) * env(t, .5, .25))(T(2.2)),
    "bip_motif": lambda: np.concatenate([np.zeros(int(.2 * SR)), bip([(940, .34), (1128, .34), (846, .72)], .20)]), "net": lambda: band(noise(1.2, 85), 700, 3000) * (np.sin(2 * np.pi * 3 * T(1.2)) > 0) * env(T(1.2), .05, .1) * .07,
    "rec": lambda: pad(np.concatenate([np.zeros(int(.55 * SR)), low(clicks([0, .05], 620, 60, .6), 2400)]), np.concatenate([np.zeros(int(.7 * SR)), band(noise(2.2, 86), 300, 2600) * env(T(2.2), .2, .5) * .018])),
    "hit_soft": lambda: np.concatenate([np.zeros(int(.4 * SR)), reverb(ring(94, 1.8, 2.6) * .42 + ring(188, 1.8, 3.4) * .14, 2.2, .45)]),
    "touch": lambda: pad(np.concatenate([np.zeros(int(.28 * SR)), reverb(glass(20, 3.0, .30) + glass(12, 3.0, .34), 3.4, .6)]), low(noise(2.2, 87), 300) * env(T(2.2), .25, 1.4) * .5),
    "mem_in": lambda: pad(reverb(glass(10, 3.4, .26), 3.6, .65), band(noise(2.8, 88), 160, 900) * env(T(2.8), 1.3, 1.3) * .20), "rain": lambda: (band(noise(7, 89), 900, 6000) * .030 + low(noise(7, 90), 260) * .09) * env(T(7), .5, .9),
    "mem_hum": lambda: sum(g * np.sin(2 * np.pi * 47 * k * T(4)) for k, g in ((4, .07), (6, .045), (8, .03))) * env(T(4), .5, 1.0), "mem_out": lambda: reverb(sum(np.pad(glass(n, 2.4, .16), (int(a * SR), int((4 - a) * SR)))[:int(5 * SR)] for a, n in ((1.4, 12), (2.2, 10), (3.0, 9), (3.8, 8))), 3.4, .7),
    "ticks": lambda: sum(np.pad(clicks([.2 + i * .5 + d for i in range(5)], f, 110, .09), (0, SR))[:int(2.7 * SR)] for d, f in ((0, 2400), (.13, 1900), (.29, 2900))), "end_boat": lambda: pad(pad(sea(11.5, 91, .13), np.concatenate([np.zeros(int(1.2 * SR)), band(noise(1.1, 92) * (np.sin(2 * np.pi * (20 + 9 * T(1.1)) * T(1.1)) > .6), 200, 1100) * env(T(1.1), .2, .4) * .20])), np.concatenate([np.zeros(int(4.4 * SR)), song(THREE, .3) * .85])),
    "plug": lambda: np.concatenate([np.zeros(int(.55 * SR)), clicks([0, .05], 700, 60, .6)]),
}

def market(s):
    """Tiếng chợ: nhiều giọng rì rầm không rõ chữ, lác đác tiếng sọt và nước."""
    t = T(s); out = np.zeros(len(t)); r = np.random.default_rng(70)
    for i in range(9):
        f0 = r.uniform(105, 235); sy = np.clip(low(noise(s, 71 + i), 4.2) * 90, 0, 1); ph = 2 * np.pi * np.cumsum(f0 * (1 + .10 * low(noise(s, 90 + i), 2.5) * 60)) / SR; v = sum(np.sin(k * ph) / k for k in range(1, 12)); c = r.uniform(420, 900); out += (band(v, c * .7, c * 1.4) + .5 * band(v, 1300, 2200)) * sy * r.uniform(.4, 1)
    out = low(out, 2400) * .11; k = clicks([.8, 2.1, 2.3, 4.4, 5.6], 420, 40, .10); n = min(len(k), len(out)); out[:n] += low(k, 1200)[:n]; return reverb(out, .9, .28)[:len(t)] * env(t, .5, 1.0)


def end_fx():
    """Cảnh kết 15 giây: rè nhỏ dần khi kim tiến tới 47, một nốt ngân, đèn tắt thì im, rồi giai điệu trở lại."""
    out = np.zeros(int(16.5 * SR))
    def put(x, a, g=1.0):
        i = int(a * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n] * g
    put(static(4.2, 77, .06) * np.linspace(1, .12, int(4.2 * SR)), 0); put(clicks([.6, 1.2, 1.7, 2.1, 2.5, 2.8, 3.05], 1900, 80, .10), .4); put(song(((10, 2.4),), .2, 1.6), 3.7, .8); put(low(clicks([0, .03], 300, 40, .9), 900), 6.2); put(song(SONG, .25), 7.4, .85); return out


CHORD = {"warm": ((55, 59, 62, 66), (52, 55, 59, 64), (48, 55, 60, 64), (50, 57, 62, 66)), "wonder": ((50, 57, 62, 66), (47, 54, 59, 62), (55, 59, 62, 69), (57, 61, 64, 69)), "calm": ((48, 55, 59, 64), (45, 52, 57, 60), (53, 57, 60, 64), (50, 57, 60, 65)),
         "mystery": ((45, 52, 57, 60), (41, 48, 56, 60), (45, 52, 57, 59), (40, 47, 55, 59)), "tension": ((40, 46, 52), (40, 47, 53), (41, 47, 53), (40, 46, 52)), "adventure": ((52, 59, 64, 67), (48, 55, 64, 67), (55, 62, 67, 71), (50, 57, 66, 69))}


def music(kind, s, seed=0):
    """Nền mỏng: đệm dài + vài nốt gảy; đủ không khí, không tranh chỗ với lời."""
    out = np.zeros((int(s * SR) + SR * 4, 2)); bar = {"adventure": 3.2, "tension": 4.0}.get(kind, 4.8); r = np.random.default_rng(seed + 17); t = T(bar + 1.2); p = i = 0
    while p < s:
        ch = CHORD[kind][i % 4]; x = np.zeros((len(t), 2))
        for j, m in enumerate(ch):
            for side, d in ((0, .9985), (1, 1.0015)):
                x[:, side] += np.sin(2 * np.pi * hz(m) * d * t + j) + .28 * np.sin(4 * np.pi * hz(m) * d * t)
        x *= env(t, 1.1, 1.3)[:, None] * (.030 if kind != "tension" else .045); a = int(p * SR); n = min(len(x), len(out) - a); out[a:a + n] += x[:n]
        n_ = {"warm": 4, "wonder": 5, "calm": 2, "mystery": 2, "tension": 0, "adventure": 8}[kind]
        for q in range(n_):
            if r.random() < .82:
                m = ch[int(r.integers(1, len(ch)))] + 12; y = ring(hz(m), 2.2, 2.4 if kind != "mystery" else 1.3) * (.055 if kind != "mystery" else .04); b = a + int((q * bar / n_ + r.random() * .03) * SR); k = min(len(y), len(out) - b); g = .35 + .3 * r.random(); out[b:b + k, 0] += y[:k] * g; out[b:b + k, 1] += y[:k] * (1 - g)
        if kind in ("adventure", "tension"):
            for q in range(4):
                y = ring(hz(ch[0] - 12), .5, 9) * (.10 if q == 0 or kind == "tension" else .05); b = a + int(q * bar / 4 * SR); k = min(len(y), len(out) - b); out[b:b + k] += y[:k, None]
        p += bar; i += 1
    out = out[:int(s * SR)]; e = env(T(s)[:len(out)], min(1.2, s / 3), min(1.6, s / 3)); return out * e[:, None]


def ambience(scene, when, s, seed):
    s = int(s * SR) / SR
    n = noise(s, seed)
    if scene in ("shore", "lookout", "pier", "sandbar", "shoal"):
        t = T(s); x = (band(n, 150, 1900) * (.5 + .5 * np.sin(2 * np.pi * t / 6.4 + seed) ** 2) * .032 + low(n, 220) * .05)
        if when == "day":
            x = x + birds(s, seed)[:len(x)]
        return x * env(t, .4, .4)
    if scene in ("station", "room"):                             # không nhạc nền nên giữ chút sống động: đồng hồ tích tắc, biển xa
        x = low(n, 170) * .024 + band(n, 200, 900) * (.5 + .5 * np.sin(2 * np.pi * T(s) / 7 + seed) ** 2) * .004
        if scene == "station":
            for i, a in enumerate(np.arange(.4, s - .2, 1.0)):
                y = ring(2350 if i % 2 else 1980, .05, 130) * .012; k = int(a * SR); x[k:k + len(y)] += y[:len(x) - k]
        return (x + (when == "night") * band(noise(s, seed + 2), 3900, 4300) * .004) * env(T(s), .4, .4)
    if scene == "black":
        return np.zeros(int(s * SR))
    return (low(n, 170) * (.03 if scene != "stairs" else .05) + (0 if when != "night" else 1) * band(noise(s, seed + 2), 3900, 4300) * .004) * env(T(s), .4, .4)


def level(x, db=-20.):
    a = np.abs(x); on = x[a > max(.01, a.max() * .06)]; r = np.sqrt((on ** 2).mean()) if len(on) else 1; return x * 10 ** (db / 20) / r


def voice_fx(x24, who, scene, gain):
    x = resample_poly(x24, 2, 1) * gain
    if who == "khiem":                                           # giọng Khiêm trong radio: giọng Tín trầm hơn, hẹp băng, chập chờn
        x = np.interp(np.arange(0, len(x), .93), np.arange(len(x)), x); t = np.arange(len(x)) / SR; x = np.tanh(band(x, 420, 2600) * 5) * .22 * (.62 + .38 * np.sign(np.sin(2 * np.pi * 3.1 * t + np.sin(7 * t)))); x = x + static(len(x) / SR + .01, 31, .05)[:len(x)]
    elif who in ("khiemxua", "hanhxua"):                                      # giọng trong ký ức: rõ lời, trầm ấm, vang xa
        x = np.interp(np.arange(0, len(x), .95), np.arange(len(x)), x); x = reverb(low(x, 5200), 2.4, .34) * 1.12
    elif scene == "memory":
        x = reverb(x, 2.0, .28)
    elif who == "hanh":                                          # tiếng ai đó dưới biển
        x = np.interp(np.arange(0, len(x), .86), np.arange(len(x)), x); x = reverb(low(x, 1700), 3.4, .72) * 1.2
    elif scene == "stairs":
        x = reverb(x, 1.5, .16)
    elif scene == "lamp":
        x = reverb(x, .9, .09)
    return x


def tape(x24, fade=False):
    """Giọng phát lại từ máy ghi âm; fade = ký ức đang mất, nhỏ và xa dần."""
    x = resample_poly(x24, 2, 1); x = np.tanh(band(x, 320, 3600) * 2.2) * .55 + band(noise(len(x) / SR + .001, 93), 400, 3000)[:len(x)] * .004
    if fade:
        n = len(x); x = reverb(x, 3.2, .55); x *= np.interp(np.arange(len(x)), [0, n * .35, n, len(x)], [1, .9, .16, 0])
    return x


def duck(bed, voice, db=7.0):
    """Hạ nền khi có lời: đường bao 10 ms, vào nhanh ra chậm."""
    h = SR // 100; e = np.sqrt(np.add.reduceat(voice.astype(np.float64) ** 2, np.arange(0, len(voice), h)) / h); on = (e > .01).astype(float); g = np.zeros_like(on); v = 0
    for i, o in enumerate(on):
        v += (o - v) * (.25 if o > v else .035); g[i] = v
    g = 10 ** (-db * g / 20); return bed * np.interp(np.arange(len(bed)) / h, np.arange(len(g)), g)[:, None]


def _sting(kind):
    from longform.score import sting
    return sting(kind).mean(1)


SFX["sting"] = lambda: _sting("reveal")
SFX["pop"] = lambda: _sting("pop")


def faster(x24, rate=1.15, sr=24000):
    """Đọc nhanh hơn mà giữ cao độ (WSOLA): khung 40 ms, chồng 50%, dò khớp ±12 ms. Không bỏ đoạn nào."""
    if rate == 1 or len(x24) < 4000:
        return x24
    x = np.asarray(x24, np.float64); N = int(.04 * sr); Hs = N // 2; Ha = int(Hs * rate); tol = int(.012 * sr); w = np.hanning(N)
    n_out = int(len(x) / rate) + N; y = np.zeros(n_out); ws = np.zeros(n_out); xp = np.pad(x, (tol, N + tol + Ha)); prev = None; k = 0; pos = 0
    while pos + N < len(x) and k * Hs + N < n_out:
        c = pos + tol
        if prev is None:
            d = 0
        else:
            seg = xp[c - tol:c + tol + N]; r = np.correlate(seg, prev, "valid"); d = int(np.argmax(r)) - tol
        fr = xp[c + d:c + d + N]; o = k * Hs; y[o:o + N] += fr * w; ws[o:o + N] += w
        prev = xp[c + d + Hs:c + d + Hs + N]; pos += Ha; k += 1
    ws[ws < 1e-3] = 1; return (y / ws)[:int(len(x) / rate)].astype(np.float32)


def whoosh(d=.5, seed=3):
    """Tiếng vút: ồn lọc dải quét lên rồi xuống (chạy, lia máy, vật bay)."""
    t = T(d); n = noise(d, seed); u = t / d; y = np.zeros_like(n); h = int(.02 * SR)
    for i in range(0, len(n), h):
        f0 = 600 + 3200 * np.sin(np.pi * min(1, i / len(n))) ** 2; seg = band(n[max(0, i - 4 * h):i + h], f0 * .7, f0 * 1.4); y[i:i + h] = seg[-len(y[i:i + h]):]
    return y * np.sin(np.pi * u) ** 1.5 * .5


def birds(s, seed=12, g=.02):
    """Chim hót xa, thưa (cảnh làng/bến ban ngày)."""
    out = np.zeros(int(s * SR)); r = np.random.default_rng(seed); a = r.uniform(.3, 2.0)
    while a < s - .5:
        for k in range(int(r.integers(2, 5))):
            d = r.uniform(.05, .12); t = T(d); f = r.uniform(2600, 4200) * (1 + .25 * np.sin(np.pi * t / d)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
            b = int((a + k * .14) * SR); n = min(len(x), len(out) - b); out[b:b + n] += x[:n] * g * r.uniform(.5, 1)
        a += r.uniform(1.5, 4.5)
    return out


SFX["whoosh"] = whoosh
