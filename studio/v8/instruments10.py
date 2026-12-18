"""Original note synthesizers for offline composition. No samples or external assets.

note(kind, midi, dur, seed, vel=1.0) -> stereo float32 PCM, 48 kHz.
Duration includes the release. MIDI pitch can be fractional. The seed varies
the playing touch, tuning spread, noise and space, never the position on the grid.
Velocity controls both level and timbre. Leave mix headroom when summing notes.
"""

from functools import lru_cache
from hashlib import blake2s
from math import isfinite, tau

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
KINDS = (
    "kick",
    "snare",
    "hat",
    "shaker",
    "rim",
    "tom",
    "bass",
    "pluck",
    "keys",
    "pad",
    "strings",
    "bell",
    "swell",
)


@lru_cache(maxsize=48)
def _filter(lo, hi):
    if hi == 0:
        return butter(2, lo, btype="highpass", fs=SR, output="sos")
    return butter(2, (lo, hi), btype="bandpass", fs=SR, output="sos")


def _noise(t, rng, lo, hi):
    y = sosfilt(_filter(lo, hi), rng.standard_normal(len(t)))
    return y / max(1e-9, np.sqrt(np.mean(y * y)))


def _shape(t, attack, release):
    """Cosine ramps, with a real zero at either end even for short gates."""
    x = np.ones_like(t)
    a = min(len(t), max(2, round(attack * SR)))
    r = min(len(t), max(2, round(release * SR)))
    x[:a] *= np.sin(np.linspace(0, tau * 0.25, a)) ** 2
    x[-r:] *= np.cos(np.linspace(0, tau * 0.25, r)) ** 2
    x[0] = x[-1] = 0
    return x


def _fold(f, base):
    """Put percussion into its physical register while keeping the pitch class."""
    return base * 2 ** (np.log2(f / base) % 1)


def _shell(kind, t, f, rng, v):
    # Analytically integrate the short tension change following the strike.
    if kind == "kick":
        f = _fold(f, 40.0) if f >= 20 else 52.0
        a = tau * (
            f * t
            + (2.05 + 0.55 * v) * (1 - np.exp(-37 * t))
            + 0.49 * (1 - np.exp(-195 * t))
        )
        shell = np.sin(a) + 0.29 * np.sin(2 * a + 0.24) * np.exp(-14 * t)
        shell += 0.105 * np.sin(3 * a) * np.exp(-8 * t)
        shell = np.tanh((1.22 + 0.24 * v) * shell) * np.exp(-8.4 * t)
        head = _noise(t, rng, 1270, 5820) * np.exp(-155 * t)
        return shell + 0.19 * v * head, 0.045 * head, 0.0011, 0.06
    if kind == "tom":
        root = _fold(f, 84.0) if not 68 < f < 245 else f
        a = tau * (root * t + 0.92 * (1 - np.exp(-26 * t)))
        skin = np.sin(a) + 0.31 * np.sin(1.584 * a + 0.7) * np.exp(-12 * t)
        edge = 0.18 * np.sin(2.134 * a - 0.42) * np.exp(-9 * t)
        skin += v * 0.17 * _noise(t, rng, 430, 3570) * np.exp(-106 * t)
        return (skin + edge) * np.exp(-7.7 * t), 0.43 * edge, 0.0014, 0.08
    if kind == "snare":
        f = rng.uniform(182, 194)
        a = tau * (f * t + 0.47 * (1 - np.exp(-77 * t)))
        body = (np.sin(a) + 0.41 * np.sin(1.664 * a + 0.3)) * np.exp(-25 * t)
        # Tight flams on the wires. Slightly different timing for each stroke.
        wires = np.exp(-18 * t) + 0.56 * np.exp(
            -(((t - rng.uniform(0.009, 0.013)) / 0.0032) ** 2)
        )
        wires += 0.27 * np.exp(-(((t - 0.022) / 0.004) ** 2))
        skin = _noise(t, rng, 450, 1700) * np.exp(-90 * t)
        fizz = _noise(t, rng, 2100, 9700) * wires
        side = _noise(t, rng, 3500, 10600) * wires
        return (
            body + 0.36 * skin + (0.29 + 0.24 * v) * fizz,
            0.18 * side,
            0.00085,
            0.048,
        )
    f = rng.uniform(475, 512)
    a = tau * f * t
    wood = np.sin(a) * np.exp(-54 * t) + 0.61 * np.sin(1.823 * a) * np.exp(-69 * t)
    ring = np.sin(3.86 * a) * np.exp(-87 * t)
    stick = _noise(t, rng, 980, 5580) * np.exp(-133 * t)
    return wood + 0.38 * ring + 0.24 * v * stick, 0.17 * ring, 0.0007, 0.028


def _fine(kind, t, rng, v):
    if kind == "hat":
        # A small group of non-harmonic modes under a very short noise band.
        # Duration controls the pedal, from a closed tick to an open release.
        decay = np.clip(3.75 / max(0.01, t[-1]), 8.5, 68)
        tail = np.exp(-t * decay)
        metal = np.zeros_like(t)
        for hz in (4157, 5622, 6846, 7911, 9437, 10818, 12759):
            metal += np.sin(
                t * tau * hz * rng.uniform(0.986, 1.014) + rng.uniform(0, tau)
            )
        metal *= 0.12 * np.exp(-8 * t)
        grit = _noise(t, rng, 6100, 14100)
        hiss = _noise(t, rng, 7900, 15900)
        edge = (0.52 + 0.29 * v) * grit + 0.23 * hiss + metal
        air = _noise(t, rng, 5400, 11500)
        return edge * tail, 0.32 * air * tail, 0.0009, 0.044
    # A shaker is a cloud of grains spread across the stroke.
    stride = np.clip(t[-1] * 0.84, 0.02, 0.17)
    envelope = np.zeros_like(t)
    for peak, width in zip(
        rng.uniform(0.006, stride * 0.77, 11), rng.uniform(0.0019, 0.0086, 11)
    ):
        i = max(0, round((peak - 3 * width) * SR))
        j = min(len(t), round((peak + 3 * width) * SR))
        envelope[i:j] += np.exp(-(((t[i:j] - peak) / width) ** 2))
    brush = np.exp(-(((t - 0.44 * stride) / (0.41 * stride)) ** 2)) * (
        0.66 + 0.31 * envelope
    )
    grains = 0.8 * _noise(t, rng, 3520, 8980) + 0.42 * v * _noise(t, rng, 8800, 13800)
    side = _noise(t, rng, 4500, 10100)
    return brush * grains, brush * 0.36 * side, 0.006, 0.026


def _bass(t, f, rng, v):
    # Short filter sweep via independently damped harmonics. Retain the octave
    # for small speakers and keep the entire sub band centered.
    a = tau * f * (t + 0.00031 * (1 - np.exp(-81 * t)))
    soft = 0.59 + 0.41 * v
    over = 0.38 * np.sin(2 * a + 0.11) * np.exp(-4 * t)
    over += 0.24 * np.sin(3 * a + 0.21) * np.exp(-7 * t)
    bite = np.zeros_like(t)
    for k in (4, 5, 7, 9, 11):
        if k * f < 7800:
            bite += (
                np.sin(k * a + rng.uniform(-0.43, 0.43)) * np.exp(-(8 + 2 * k) * t) / k
            )
    body = np.tanh((1.18 + 0.34 * v) * (np.sin(a) + soft * over + 0.76 * v * bite))
    snap = _noise(t, rng, 400, 1700) * np.exp(-71 * t)
    return (
        (body + 0.045 * v * snap) * (0.31 + 0.69 * np.exp(-4.1 * t)),
        0.096 * bite,
        0.0045,
        0.052,
    )


def _pitched(kind, t, f, rng, v):
    a = tau * f * t
    bright = 0.45 + 0.55 * v
    if kind == "pluck":
        # Slightly stiff string, plucked off center. Moving the picking point
        # changes the missing upper partials without detuning the fundamental.
        p = rng.uniform(0.17, 0.27)
        body = np.zeros_like(t)
        side = np.zeros_like(t)
        for k in range(1, min(14, int(13700 / f) + 1)):
            amp = np.sin(np.pi * k * p) / (k**1.43)
            phase = k * (1 + 0.000075 * (k * k - 1)) * a
            y = np.sin(phase) * np.exp(-(3.65 + 1.22 * k + 0.19 * k * k) * t)
            body += amp * (1 if k == 1 else bright) * y
            if k > 1:
                side += 0.28 * amp * y * (-1) ** k
        pick = _noise(t, rng, 1500, 6180) * np.exp(-124 * t)
        return body + 0.048 * bright * pick, side, 0.0023, 0.075
    if kind == "keys":
        # Muted electric tines. Fast hammer, slower pickup, drifting upper tine.
        trem = 0.935 + 0.065 * np.sin(tau * t * rng.uniform(3.5, 4.5))
        index = (0.34 + 0.92 * v) * np.exp(-10 * t) if f < 3800 else 0
        tine = np.sin(a + index * np.sin(2.006 * a))
        tine += 0.21 * np.sin(2.001 * a + 0.3) * np.exp(-3.6 * t)
        pickup = 0.28 * np.sin(0.9982 * a + 0.7)
        felt = 0.052 * bright * _noise(t, rng, 410, 2870) * np.exp(-76 * t)
        y = (tine + pickup) * trem * np.exp(-1.83 * t) + felt
        return y, 0.57 * pickup * np.exp(-1.97 * t), 0.004, 0.16
    # Bell modes with successively shorter sustain, and a weak second casting.
    body = np.zeros_like(t)
    side = np.zeros_like(t)
    for ratio, level, life in (
        (1, 1, 1.15),
        (1.996, 0.39, 0.62),
        (2.718, 0.255, 0.34),
        (4.047, 0.133, 0.22),
        (5.447, 0.091, 0.119),
        (7.15, 0.053, 0.074),
    ):
        if ratio * f >= 15400:
            continue
        amp = level * np.exp(-t / life) * (bright if ratio > 1 else 1)
        body += amp * np.sin(ratio * a)
        side += 0.23 * amp * np.sin(ratio * a * 1.0027 + rng.uniform(0, tau))
    return body, side, 0.0028, 0.16


def _air(kind, t, f, rng, v):
    # A stable center plus two differently bowed voices. Move the overtones
    # in the stereo field rather than delaying one channel of the entire note.
    bowed = kind == "strings"
    rise = kind == "swell"
    duration = t[-1] + 1 / SR
    u = t / duration
    phase = rng.uniform(0, tau)
    a = tau * f * t
    if rise:
        a += tau * f * duration * 0.003 * (u * u - u)
    vibrato = (
        (0.00067 if bowed else 0.00028)
        * f
        * np.sin(t * tau * rng.uniform(4.1, 5.3) + phase)
    )
    vibrato *= 1 - np.exp(-5 * t)
    detune = rng.uniform(0.0021, 0.0037)
    body = np.sin(a + vibrato)
    side = np.zeros_like(t)
    # Soft saw ensemble, with an evolving spectral envelope.
    movement = 0.88 + 0.12 * np.sin(tau * 0.43 * t + phase)
    spread = 0.5 + 0.5 * np.sin(tau * 0.27 * t + phase)
    n = 10 if bowed else 6
    for k in range(1, min(n + 1, int(11500 / f) + 1)):
        amp = 1 / (k ** (1.19 if bowed else 1.58))
        if k > 1:
            amp = amp * (0.61 + 0.39 * v) * movement
        left = np.sin(k * (a * (1 - detune) + vibrato) + 0.19 * k)
        right = np.sin(k * (a * (1 + detune) - vibrato) - 0.28 * k)
        body += 0.31 * amp * (left + right)
        if k * f > 145:
            side += 0.27 * amp * (left - right)
        if k > 1:
            body += 0.69 * amp * np.sin(k * (a + vibrato) + 0.14 * k)
    side *= 0.78 + 0.22 * spread
    breath = _noise(t, rng, 680, 4150)
    if rise:
        arc = u**1.53
        air = breath * (0.024 + 0.16 * u**4)
        return (body + air) * arc, side * arc, 0.03, min(0.17, duration * 0.21)
    if bowed:
        body += breath * (0.019 + 0.068 * np.exp(-15 * t))
    else:
        body += 0.012 * breath
    return (
        body * movement,
        side,
        min(0.103 if bowed else 0.31, duration * 0.27),
        min(0.36, duration * 0.31),
    )


def note(kind, midi, dur, seed, vel=1.0):
    """Make one deterministic note. Peak about 0.84 for velocity 1, no mix limiter."""
    if kind not in KINDS:
        raise ValueError("Unknown voice: " + str(kind))
    dur = float(dur)
    vel = float(vel)
    midi = float(midi)
    if (
        not isfinite(dur)
        or dur < 0
        or not isfinite(vel)
        or vel < 0
        or not 0 <= midi <= 127
    ):
        raise ValueError("Check note duration, MIDI pitch and velocity")
    n = round(dur * SR)
    if n < 3 or vel == 0:
        return np.zeros((n, 2), np.float32)
    # Stable across interpreter processes, unlike Python's randomized hash.
    digest = blake2s((kind + ":" + str(seed)).encode(), digest_size=8).digest()
    rng = np.random.default_rng(int.from_bytes(digest, "little"))
    t = np.arange(n) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    v = min(vel, 1)
    if kind in ("kick", "snare", "rim", "tom"):
        mid, side, a, r = _shell(kind, t, f, rng, v)
    elif kind in ("hat", "shaker"):
        mid, side, a, r = _fine(kind, t, rng, v)
    elif kind == "bass":
        mid, side, a, r = _bass(t, f, rng, v)
    elif kind in ("keys", "pluck", "bell"):
        mid, side, a, r = _pitched(kind, t, f, rng, v)
    else:
        mid, side, a, r = _air(kind, t, f, rng, v)
    if kind in ("pluck", "keys", "pad", "strings", "bell", "swell"):
        # Filtered early reflections, complementary in stereo. No sub smear.
        high = sosfilt(_filter(370, 0), mid)
        for ms, amount in ((13, 0.124), (23, -0.086), (41, 0.067), (64, -0.039)):
            lag = round((ms + rng.uniform(-0.9, 0.9)) * SR / 1000)
            if n > lag:
                side[lag:] += amount * high[:-lag]
    envelope = _shape(t, min(a, dur * 0.3), min(r, dur * 0.42))
    mid *= envelope
    side *= envelope
    # Keep the mid channel dominant, including a short or very low note.
    side *= min(1, 0.53 * np.sqrt(np.sum(mid * mid) / max(1e-16, np.sum(side * side))))
    stereo = np.column_stack((mid + side, mid - side))
    peak = np.max(np.abs(stereo))
    if peak > 1e-14:
        stereo *= min(0.93, 0.84 * vel) / peak
    return stereo.astype(np.float32)
