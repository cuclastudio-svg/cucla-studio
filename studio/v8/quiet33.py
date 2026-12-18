"""A single flowing 6/8 score for the dinosaur story. All sound is synthesized."""

from math import tau
import numpy as np
import foley13 as F
import speech18

SR = F.SR
# Bass, two sustained inner voices, and a restrained felt-key answer in D.
# A three-note rising question is answered by its inversion in the last phrase.
THEME = (
    (38, 57, 66, (62, 64, 69)),
    (35, 54, 62, (71, 69)),
    (43, 59, 66, (66, 64, 62)),
    (45, 57, 64, (62, 61)),
    (42, 57, 62, (69, 66)),
    (40, 55, 62, (64, 66, 67)),
    (43, 59, 62, (71, 69, 67)),
    (45, 57, 64, (64, 61)),
)
HOME = (38, 57, 66, (69, 64, 62))


def instrument(midi, duration, keys):
    t = F.time(duration)
    f = 440 * 2 ** ((midi - 69) / 12)
    p = tau * f * t
    if keys:
        # A soft detuned double string with a quicker overtone decay.
        y = (0.72 * np.sin(p) + 0.28 * np.sin(1.0015 * p)) * np.exp(-1.85 * t)
        y += 0.26 * np.sin(2.0008 * p) * np.exp(-3.9 * t) + 0.11 * np.sin(
            3.003 * p
        ) * np.exp(-6 * t)
        return y * F.taper(t, 0.018, 0.35)
    y = (
        0.71 * np.sin(p)
        + 0.23 * np.sin(0.9988 * p)
        + 0.2 * np.sin(2 * p)
        + 0.06 * np.sin(3 * p)
    )
    return y * F.taper(t, 0.53, 0.7) * (0.89 + 0.11 * np.cos(3.7 * t))


def place(dst, start, y, pan):
    n = min(len(dst) - start, len(y))
    if n > 0:
        dst[start : start + n] += y[:n, None] * np.sqrt([1 - pan, 1 + pan])


def score(n):
    music = np.zeros((n, 2), np.float32)
    # Maintain one pulse across all cuts. Give the ending a full cadence.
    duration = n / SR
    bars = max(1, round(duration / 3.24))
    span = duration / bars
    notes = []
    for i in range(bars):
        last = i == bars - 1
        bass, left, right, melody = HOME if last else THEME[i % len(THEME)]
        gain = 0.92 + 0.09 * np.sin(i * 0.77)

        def add(pitch, offset, length, level, pan, keys=False):
            onset = i * span + offset
            if onset >= duration:
                return
            y = instrument(pitch, length, keys) * gain * level
            place(music, round(onset * SR), y, pan)
            notes.append(
                [
                    onset,
                    "felt" if keys else "bow",
                    pitch,
                    min(length, duration - onset),
                    float(gain * level),
                    pan,
                ]
            )

        add(bass, 0, span + 0.59, 0.068, 0)
        add(left, 0.04, span + 0.58, 0.029, -0.35)
        if i % 5 != 2 or last:
            add(right, 0.11, span + 0.52, 0.021, 0.38)
        rhythm = (0.05, 0.30, 0.50) if i % 2 == 0 or last else (0.22, 0.63, 0.79)
        if i % 8 == 3 and not last:
            continue
        for j, pitch in enumerate(melody):
            add(
                pitch,
                rhythm[j] * span,
                2.15,
                (0.094, 0.066, 0.084)[j],
                (-0.14, 0.19, 0.07)[j],
                True,
            )
    # A small stereo room. All tails precede the dramatic mute.
    for delay, gain in ((0.047, 0.105), (0.081, 0.068), (0.137, 0.047)):
        k = round(SR * delay)
        if k < n:
            music[k:] += gain * music[:-k, ::-1]
    return music, notes


def effect(kind, seed):
    rng = np.random.default_rng(seed)
    t = F.time(0.78)
    if kind == "step":
        y = F.oscillator(62 + 57 * np.exp(-34 * t)) + 0.28 * np.sin(tau * 129 * t)
        y += F.band(t, rng, 115, 460) * 0.19
        return y * F.taper(t, 0.011, 0.13) * np.exp(-6.7 * t) * 0.19
    if kind == "chirp":
        hz = F.contour(t, 1110, 1660, 1480, 1210, 1390, 1790, 1220, 1080)
        env = np.exp(-(((t - 0.077) / 0.06) ** 2)) + 0.72 * np.exp(
            -(((t - 0.326) / 0.049) ** 2)
        )
        return F.oscillator(hz) * env * F.taper(t, 0.009, 0.08) * 0.036
    if kind == "leaf":
        env = 0.6 * np.exp(-(((t - 0.072) / 0.054) ** 2)) + 0.43 * np.exp(
            -(((t - 0.24) / 0.08) ** 2)
        )
        return F.band(t, rng, 550, 3300) * env * F.taper(t, 0.014, 0.15) * 0.032
    return F.band(t, rng, 180, 850) * F.taper(t, 0.057, 0.38) * np.exp(-2 * t) * 0.009


def build(plan):
    if plan["fps"] != 30:
        raise ValueError("V33 requires the 30 fps picture clock")
    rows = plan["beats"]
    n = plan["frames"] * 1600
    music, notes = score(n)
    room = np.empty_like(music)
    rng = np.random.default_rng(330)
    for ch in range(2):
        room[:, ch] = 0.0025 * F.band(room, rng, 115, 560)
    events = []
    rests = []
    mcues = []
    for i, b in enumerate(rows):
        key = b["beat_id"]
        first, last = b["start_frame"] / 30, b["end_exclusive"] / 30
        hit = b["hit_frame"]
        kind = b["sound"]
        if kind not in ("step", "leaf", "air", "chirp"):
            kind = {
                "walk": "step",
                "cross": "step",
                "eat": "leaf",
                "bird": "chirp",
                "flock": "chirp",
            }.get(b.get("dino"), "air")
        y = effect(kind, 3300 + i)[: n - hit * 1600]
        place(room, hit * 1600, y, 0.12 * (-1) ** i)
        attack = int(np.flatnonzero(abs(y) > 0.02 * max(abs(y)))[0])
        events.append(
            dict(
                beat_id=key,
                scene_id=b["scene_id"],
                asset_id=b["sound"],
                rendered=kind,
                at=hit / 30,
                frame=hit,
                measured_frame=hit + round(attack / 1600),
                duration=len(y) / SR,
                bus="SFX",
            )
        )
        mcues.append(
            dict(
                beat_id=key,
                scene=b["scene_id"],
                start=first,
                end=last,
                notes=[v for v in notes if v[0] < last and v[0] + v[3] > first],
            )
        )
        hold = b.get("still24")
        if hold:
            a, z = hold["start"] * 1600, hold["stop"] * 1600
            left = max(0, a - round(0.14 * SR))
            right = min(n, z + round(0.41 * SR))
            music[left:a] *= np.linspace(1, 0, a - left)[:, None]
            music[a:z] = 0
            music[z:right] *= np.linspace(0, 1, right - z)[:, None]
            if np.any(music[a:z]):
                raise ValueError("V33 music in dramatic rest")
            rests.append(dict(beat_id=key, start=a / SR, end=z / SR))
    duck = speech18.room(music, rows, SR)
    mix = music + room
    k = min(round(0.6 * SR), n)
    mix[-k:] *= np.linspace(1, 0, k)[:, None]
    mix[:480] *= np.linspace(0, 1, 480)[:, None]
    return mix, dict(
        duration=n / SR,
        sample_rate=SR,
        channels=2,
        fps=30,
        fmt=plan["fmt"],
        status="HOLD",
        voice=None,
        mood=plan["mood"],
        mastered=False,
        peak=float(np.max(abs(mix))),
        music=mcues,
        audio_edition=33,
        speech_duck_samples=duck,
        phrases=[],
        transitions=[],
        rests=rests,
        events=events,
        contacts=[],
        sfx=events,
        provenance="V33 original chamber score and procedural Foley",
    )
