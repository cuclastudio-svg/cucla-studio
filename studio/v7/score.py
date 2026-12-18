"""Oxygen V7.1 editorial score. Extends oxygen_pilot.mix_audio with original
per-shot arrangements, pluck and wood resonators, filtered Foley and soft
sidechain envelopes. All tones/noise are synthesized here. No external media.
This is the 70 s instrumental preview only. A changed cut requires re-spotting.
"""

from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys
import wave

import numpy as np

RATE, FPS = 48000, 30
TAU = math.tau
# ID, duration, V7 action offset, mood, three chords, lead (eighth-note grid,
# MIDI pitch). The question's four-note motif returns at the re-light.
SCORE = [
    (
        "hook",
        6,
        0.65,
        "curiosity",
        "D G A",
        [(0, 74), (2, 76), (3, 69), (5, 78), (10, 71), (13, 74), (17, 69), (20, 73)],
    ),
    (
        "fire",
        6,
        1.3,
        "mystery",
        "D Bm G",
        [(0, 74), (2, 76), (3, 69), (10, 66), (14, 61), (17, 59), (21, 62)],
    ),
    (
        "engine",
        6,
        1.3,
        "tension",
        "Bm Em F#",
        [(0, 66), (3, 62), (9, 59), (11, 64), (14, 67), (19, 66), (21, 61)],
    ),
    (
        "pressure",
        7,
        1.1,
        "tension",
        "Bm A F#",
        [(0, 62), (2, 66), (8, 64), (12, 61), (16, 58), (19, 61), (22, 64), (26, 66)],
    ),
    (
        "lungs",
        7,
        1.1,
        "tension",
        "Bm G A",
        [(0, 71), (9, 69), (12, 67), (17, 64), (20, 61), (25, 64)],
    ),
    (
        "blood",
        7,
        1.0,
        "explanation",
        "G D Em",
        [(0, 67), (10, 66), (12, 69), (15, 74), (18, 71), (22, 67), (26, 64)],
    ),
    (
        "sky",
        6,
        1.0,
        "discovery",
        "G A D",
        [(0, 71), (2, 74), (5, 78), (9, 76), (12, 73), (16, 74), (19, 69), (21, 66)],
    ),
    (
        "water",
        6,
        1.1,
        "discovery",
        "Em G A",
        [(0, 67), (2, 71), (9, 74), (11, 71), (14, 67), (16, 69), (19, 73), (22, 76)],
    ),
    (
        "return",
        7,
        1.1,
        "climax",
        "Bm G D",
        [
            (0, 66),
            (2, 69),
            (8, 71),
            (10, 74),
            (13, 79),
            (17, 78),
            (19, 74),
            (22, 69),
            (25, 66),
        ],
    ),
    (
        "limits",
        5,
        1.2,
        "mystery",
        "Em G A",
        [(0, 64), (3, 67), (8, 71), (11, 67), (16, 69)],
    ),
    (
        "ending",
        7,
        1.2,
        "resolution",
        "G A D",
        [
            (0, 71),
            (2, 74),
            (8, 73),
            (10, 76),
            (13, 69),
            (16, 74),
            (18, 76),
            (19, 69),
            (21, 78),
            (24, 74),
        ],
    ),
]
CHORDS = {
    "D": (38, 57, 62, 66),
    "G": (43, 55, 59, 62),
    "A": (45, 57, 61, 64),
    "Em": (40, 55, 59, 64),
    "Bm": (35, 54, 59, 62),
    "F#": (42, 58, 61, 64),
}
# Deliberate rests at hook, sky and limits. No breath at the first candle
# since it goes out on its own. Engine spin-down continues until the piston stops.
FX = {
    "fire": ("flame_dwindle", 1.34),
    "engine": ("coast", 1.34),
    "pressure": ("pressure_drop", 1.3),
    "lungs": ("inhale", 1.5),
    "blood": ("pulse", 1.45),
    "water": ("bubble", 0.55),
    "return": ("oxygen_swell", 1.34),
    "ending": ("kindle", 1.15),
}


def arrange(plan):
    """Spot the existing 11 shots in place. Never overwrite narration."""
    shots = plan["shots"]
    if len(shots) != len(SCORE) or plan["audio"].get("narration"):
        raise ValueError("Expected the 11-shot instrumental V7 cut")
    start, music = 0, []
    for shot, (key, seconds, offset, mood, _, _) in zip(shots, SCORE):
        if (shot["id"], shot["start"], shot["end"], shot["events"]["beat"]) != (
            key,
            start,
            start + seconds,
            offset,
        ):
            raise ValueError("Re-spot score for changed timing: " + key)
        shot["sfx"] = []
        if key in FX:
            kind, duration = FX[key]
            shot["sfx"].append(
                dict(
                    event="beat",
                    at=offset,
                    kind=kind,
                    duration=duration,
                    license="original",
                )
            )
        if key == "ending":
            shot["events"]["wish"] = 4.4
            shot["sfx"].append(
                dict(
                    event="wish", at=4.4, kind="puff", duration=0.58, license="original"
                )
            )
        music.append(
            dict(
                start=start,
                end=start + seconds,
                mood=mood,
                kind="music",
                license="original",
            )
        )
        start += seconds
    plan["audio"].update(
        music=music,
        separate_stems=True,
        target_lufs=-15,
        true_peak_max=-1.5,
        narration=False,
        ducking=False,
    )
    return plan


def axis(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def env(t, attack, release):
    return (
        np.sin(np.clip(t / attack, 0, 1) * TAU / 4) ** 2
        * np.sin(np.clip((t[-1] - t) / release, 0, 1) * TAU / 4) ** 2
    )


def add(track, at, samples):
    i = round(at * RATE)
    n = min(len(samples), len(track) - i)
    if i < 0 or n <= 0:
        raise ValueError("Invalid cue")
    track[i : i + n] += samples[:n]


def wind(t, rng, center, width):
    # Soft band-pass noise. Spectral taper at DC prevents subsonic pops.
    f = np.fft.rfftfreq(len(t), 1 / RATE)
    band = np.exp(-0.5 * ((f - center) / width) ** 2) * np.minimum(1, f / 120)
    out = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t))) * band, n=len(t))
    return out / out.std()


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def pluck(note, length, soft=False):
    t = axis(length)
    a = TAU * pitch(note) * t
    tone = (
        np.sin(a)
        + 0.21 * np.sin(2.001 * a) * np.exp(-t * 6)
        + 0.13 * np.sin(3.005 * a) * np.exp(-t * 9)
        + 0.07 * np.sin(4.18 * a) * np.exp(-t * 20)
    )
    return (
        tone
        * env(t, 0.009 if soft else 0.004, 0.18)
        * np.exp(-t * (2.6 if soft else 4.2))
    )


def score_scene(music, start, row, rng):
    key, seconds, _, mood, harmony, melody = row
    danger = mood == "tension"
    gentle = mood in ("explanation", "mystery")
    for j, chord in enumerate(harmony.split()):
        pos = start + 2 * j
        length = 2 if j < 2 else seconds - 4
        bass, *notes = CHORDS[chord]
        # Overlap pad tails across bars and scene boundaries.
        t = axis(length + 0.42)
        fade = env(t, 0.32, 0.54)
        for i, note in enumerate(notes):
            a = TAU * pitch(note) * t
            layer = np.sin(a + 0.055 * np.sin(TAU * (2 + i * 0.3) * t)) + 0.18 * np.sin(
                2 * a
            )
            add(
                music,
                pos,
                0.015 * fade * layer * (0.91 + 0.09 * np.sin(TAU * 0.54 * t + i)),
            )
        for beat in range(length):
            if beat and (gentle or (not danger and j != 1)):
                continue
            n = bass if beat % 2 == 0 else bass + 7
            add(music, pos + beat, 0.058 * pluck(n, 1.2, True))
        if not gentle and key != "ending":
            for beat in range(length):
                t = axis(0.115)
                brush = wind(t, rng, 5200, 1450) * env(t, 0.008, 0.09) * np.exp(-t * 23)
                add(music, pos + beat + 0.245 + rng.uniform(0, 0.015), 0.007 * brush)
                if danger or mood == "climax":
                    t = axis(0.28)
                    kick = np.sin(TAU * (69 * t + 1.7 * (1 - np.exp(-35 * t))))
                    add(
                        music,
                        pos + beat,
                        0.035 * env(t, 0.006, 0.08) * kick * np.exp(-t * 14),
                    )
        if not gentle and not danger and key != "ending":
            for b, n in ((0.5, notes[0]), (1.5, notes[1])):
                if b < length:
                    add(music, pos + b, 0.028 * pluck(n, 0.82))
    for tick, note in melody:
        vel = (0.054 if gentle else 0.073) * rng.uniform(0.86, 1.0)
        add(
            music,
            start + 0.04 + tick / 4,
            vel * pluck(note, 1.48, gentle or key == "ending"),
        )


def foley(kind, t, rng):
    sec = len(t) / RATE
    u = t / sec
    a = TAU * t
    if kind == "flame_dwindle":
        # Losing flame at 7.30s, a final soft puff near extinction at 8.50s.
        return 0.023 * wind(t, rng, 1160, 630) * env(t, 0.05, 0.78) + 0.048 * wind(
            t, rng, 410, 300
        ) * np.exp(-(((t - 1.19) / 0.07) ** 2))
    if kind == "coast":
        phase = a * (91 - 35 * u)
        return (
            0.065
            * env(t, 0.026, 0.39)
            * (
                np.sin(phase)
                + 0.55 * np.sin(2 * phase)
                + 0.25 * np.sin(4 * phase)
                + 0.2 * wind(t, rng, 510, 270)
            )
            * (0.8 + 0.2 * np.sin(0.5 * phase))
        )
    if kind == "pressure_drop":
        return env(t, 0.055, 0.69) * (
            0.028 * wind(t, rng, 550, 390)
            + 0.034 * np.sin(a * (350 - 145 * u)) * np.exp(-t * 1.4)
        )
    if kind == "puff":
        return 0.07 * wind(t, rng, 1500, 610) * env(t, 0.036, 0.48)
    if kind == "inhale":
        return (
            0.031
            * env(t, 0.26, 0.84)
            * (wind(t, rng, 980, 370) * (1 - u) + wind(t, rng, 1900, 650) * u)
        )
    if kind == "pulse":
        y = np.zeros_like(t)
        for pos, freq, level in (
            (0, 96, 0.105),
            (0.19, 125, 0.073),
            (0.90, 96, 0.09),
            (1.09, 125, 0.065),
        ):
            x = axis(0.28)
            add(
                y,
                pos,
                level
                * np.sin(TAU * x * (freq - 72 * x))
                * env(x, 0.012, 0.16)
                * np.exp(-x * 13),
            )
        return y
    if kind == "bubble":
        y = np.zeros_like(t)
        for pos, freq in ((0, 470), (0.17, 660)):
            x = axis(0.27)
            add(
                y,
                pos,
                0.084
                * np.sin(TAU * x * (freq + 1200 * x))
                * env(x, 0.009, 0.12)
                * np.exp(-x * 21),
            )
        return y
    if kind == "oxygen_swell":
        y = 0.016 * wind(t, rng, 2100, 1000) * env(t, 0.65, 0.55)
        for i, n in enumerate((66, 71, 74, 78)):
            add(y, 0.14 * i, 0.047 * pluck(n, 0.8))
        return y
    if kind == "kindle":
        return 0.037 * wind(t, rng, 3500, 1250) * env(t, 0.009, 0.8) * np.exp(
            -t * 14
        ) + 0.034 * wind(t, rng, 615, 390) * env(t, 0.10, 0.73) * np.exp(-t * 1.5)
    raise ValueError("Unknown effect: " + kind)


def write(path, samples):
    if not np.isfinite(samples).all() or np.max(np.abs(samples)) >= 1:
        raise ValueError("Invalid sample range for " + path.name)
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes(np.rint(samples * 32767).astype("<i2").tobytes())


def build(out):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    # Keep the offline score independent of the renderer and brand fonts.
    shots, start = [], 0
    for key, seconds, offset, *_ in SCORE:
        shots.append(
            dict(id=key, start=start, end=start + seconds, events={"beat": offset})
        )
        start += seconds
    plan = arrange(dict(shots=shots, audio={}))
    music = np.zeros(round(start * RATE), np.float32)
    sfx = np.zeros_like(music)
    duck = np.ones_like(music)
    rng = np.random.default_rng(71)
    cues = []
    for shot, row in zip(shots, SCORE):
        score_scene(music, shot["start"], row, rng)
        for c in shot["sfx"]:
            onset = shot["start"] + c["at"]
            t = axis(c["duration"])
            y = foley(c["kind"], t, rng) * env(t, 0.003, 0.014)
            actual = int(np.flatnonzero(abs(y) > 0.001)[0])
            i = round(onset * RATE)
            frame = round((i + actual) * FPS / RATE)
            if abs(frame - round(onset * FPS)) > 2 or i + len(y) > shot["end"] * RATE:
                raise ValueError("Effect misses action: " + shot["id"])
            cues.append(
                dict(
                    c,
                    scene=shot["id"],
                    start=onset,
                    frame=round(onset * FPS),
                    measured_frame=frame,
                    first_sample_above_minus60dB=i + actual,
                )
            )
            add(sfx, onset, y)
            add(
                duck,
                onset - 0.065,
                -0.29 * env(axis(c["duration"] + 0.32), 0.086, 0.27),
            )
    # Early room reflections on the music only. Preserve exact effect attack.
    dry = music.copy()
    for delay, gain in (
        (0.037, 0.11),
        (0.086, 0.08),
        (0.153, 0.065),
        (0.248, 0.053),
        (0.37, 0.038),
    ):
        add(music, delay, dry * gain)
    music[-RATE:] *= np.cos(np.linspace(0, TAU / 4, RATE)) ** 2
    write(out / "music.wav", music)
    write(out / "sfx.wav", sfx)
    write(out / "raw.wav", music * duck + sfx)
    filt = "loudnorm=I=-15:TP=-2.5:LRA=11,aresample=48000,apad=whole_len=%d,atrim=end_sample=%d"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(out / "raw.wav"),
            "-af",
            filt % (len(music), len(music)),
            "-ar",
            str(RATE),
            "-ac",
            "1",
            str(out / "mix.wav"),
        ],
        check=True,
    )
    files = {}
    for name in ("music", "sfx", "raw", "mix"):
        file = out / (name + ".wav")
        with wave.open(str(file), "rb") as f:
            if (
                f.getnframes(),
                f.getframerate(),
                f.getnchannels(),
                f.getsampwidth(),
            ) != (len(music), RATE, 1, 2):
                raise ValueError("Invalid WAV stem: " + name)
        files[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
    log = dict(
        status="HOLD",
        duration=start,
        fps=FPS,
        sample_rate=RATE,
        provenance="Original V7 pluck/noise synthesis extended in score.py. No imported recordings.",
        files_sha256=files,
        audio=plan["audio"],
        sfx=cues,
    )
    (out / "events.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return log


if __name__ == "__main__":
    build(Path(sys.argv[1]))
