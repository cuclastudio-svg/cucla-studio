"""26 s sound-in-space instrumental sketch. Original synthesis only."""

import sys
import wave
from pathlib import Path
import numpy as np

if __package__:
    from . import mix
else:
    import mix

SR, TAU = mix.SR, mix.TAU
axis, env, wind, place = mix.axis, mix.env, mix.wind, mix.place
QUIET = ((0.61, 2.88), (10.4, 13.8))


def clapper(rng):
    t = axis(0.29)
    knock = sum(
        np.sin(TAU * t * f) * np.exp(-t * d) * a
        for f, d, a in ((488, 33, 0.15), (792, 57, 0.09), (1480, 75, 0.074))
    )
    snap = 0.13 * wind(t, rng, 3400, 2000) * np.exp(-t * 76)
    return (knock + snap) * env(t, 0.0007, 0.04)


def cinema(track, rng):
    t = axis(2.24)
    a = TAU * (45 * t + 5.2 * (1 - np.exp(-16 * t)))
    sub = (np.sin(a) + 0.33 * np.sin(2 * a) + 0.16 * np.sin(3 * a)) * np.exp(-3.7 * t)
    rumble = wind(t, rng, 118, 64) * np.exp(-1.95 * t)
    place(track, 21.15, (0.32 * sub + 0.125 * rumble) * env(t, 0.004, 0.45))
    for side in (-1, 1):
        blast = wind(t, rng, 880, 630) * np.exp(-5 * t)
        snap = wind(t, rng, 3200, 1500) * np.exp(-35 * t)
        place(
            track,
            21.15,
            (0.086 * blast + 0.088 * snap) * env(t, 0.001, 0.2),
            side * 0.69,
        )
        for delay in rng.uniform(0.08, 1.85, 35):
            x = axis(rng.uniform(0.016, 0.068))
            debris = wind(x, rng, rng.uniform(1300, 5300), 950)
            place(
                track,
                21.15 + delay,
                0.038 * debris * env(x, 0.001, 0.015) * np.exp(-65 * x - 1.42 * delay),
                side * rng.uniform(0.15, 0.9),
            )


def duck(rng, seconds, freq):
    t = axis(seconds)
    u = t / seconds
    # Rapid upward bend as the squeeze starts. Reed falls in pitch on release.
    f = freq * np.interp(u, [0, 0.12, 0.31, 0.7, 1], [0.74, 1.13, 1.08, 0.93, 0.56])
    a = TAU * np.cumsum(f * (1 + 0.019 * np.sin(TAU * 32 * t))) / SR
    reed = np.sin(a) + 0.7 * np.sin(2 * a) + 0.52 * np.sin(3 * a) + 0.21 * np.sin(5 * a)
    rubber = 0.075 * wind(t, rng, 1540, 790)
    return 0.132 * (np.tanh(1.65 * reed) + rubber) * env(t, 0.012, seconds * 0.35)


def score(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(830)
    y = np.zeros((26 * SR, 2), np.float32)
    # The first flash intentionally has no sound at all.
    for i, n in enumerate((62, 69, 74)):
        place(y, 0.11 * i, mix.pulse(n, 0.25, 0.129), 0.25 * (i - 1))
    mix.transition(y, 3, "fire", rng)
    mix.pad(y, 3.25, [57, 62, 66], 2.45, 0, rng)
    t = axis(0.235)
    place(
        y, 3.60, 0.097 * np.sin(TAU * t * (290 + 950 * t)) * env(t, 0.017, 0.118), -0.16
    )
    for stamp, n, pan in ((4.6, 74, -0.27), (4.92, 81, 0.27)):
        place(y, stamp, 0.124 * mix.v7.pluck(n, 0.82, True), pan)
        place(y, stamp + 0.09, 0.023 * mix.v7.pluck(n, 0.48), -pan)
    mix.transition(y, 6, "lungs", rng)
    mix.pad(y, 6.13, [55, 59, 62], 2, 0, rng)
    mix.pad(y, 8.13, [57, 61, 64], 2.13, 0, rng)
    for i, n in enumerate(
        (55, 62, 67, 71, 62, 67, 59, 62, 57, 64, 69, 73, 64, 69, 61, 64)
    ):
        stamp = 6 + i * 0.25
        place(y, stamp, mix.pulse(n, 0.48, 0.077 if i % 2 else 0.115), -0.34)
        place(y, stamp + 0.078, mix.pulse(n, 0.44, 0.047), 0.49)
    # From here to the demonstration of light the air is absent.
    mix.transition(y, 14, "sky", rng)
    mix.section(3, 14, 17.5, y, rng)
    for i, n in enumerate((74, 78, 81)):
        place(y, 14.11 + i * 0.083, 0.051 * mix.v7.pluck(n, 1.24, True), 0.4 * (i - 1))
    mix.transition(y, 17.5, "water", rng)
    mix.pad(y, 17.7, [54, 59, 62], 2.8, 2, rng)
    wood = clapper(rng)
    for delay, gain, pan in (
        (0, 1, 0),
        (0.013, 0.4, 0.4),
        (0.043, 0.17, -0.54),
        (0.081, 0.08, 0.71),
    ):
        place(y, 18.30 + delay, wood * gain, pan)
    for i, n in enumerate((47, 54, 59, 62, 66)):
        place(y, 18.66 + 0.375 * i, mix.pulse(n, 0.48, 0.09), 0.25 * (-1) ** i)
    mix.transition(y, 20.5, "engine", rng)
    cinema(y, rng)
    mix.transition(y, 23.5, "blood", rng)
    t = axis(0.25)
    place(
        y, 23.63, 0.109 * np.sin(TAU * t * (462 + 617 * t)) * env(t, 0.009, 0.175), -0.2
    )
    place(y, 24.45, duck(rng, 0.195, 515), 0.22)
    place(y, 24.70, duck(rng, 0.287, 401), 0.17)
    for i, n in enumerate((50, 57, 66, 74)):
        place(
            y, 25.1 + 0.047 * i, 0.077 * mix.v7.pluck(n, 0.72, True), 0.26 * (-1) ** i
        )
    # Guard bands also isolate the silent span from AAC frame overlap.
    for a, b in QUIET:
        left, right = round((a - 0.032) * SR), round((b + 0.032) * SR)
        size = round(0.19 * SR)
        y[left - size : left] *= np.cos(np.linspace(0, TAU / 4, size))[:, None] ** 2
        y[left:right] = 0
    mix.master(root, 0.206 * np.tanh(6.55 * y))
    with wave.open(str(root / "mix.wav"), "rb") as f:
        pcm = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
    # AAC priming can overshoot the initial pluck. Attenuate the intro
    # during its isolated phrase, restoring full gain in digital silence.
    gain = pcm.astype(float) / 32768 * 1.04
    gain[:SR] *= 0.63
    mix.write(root / "mix.wav", gain)
    for a, b in QUIET:
        if pcm[round(a * SR) : round(b * SR)].any():
            raise ValueError("Silence gate failed")
    return root / "mix.wav"


if __name__ == "__main__":
    score(sys.argv[1])
