"""Four-act instrumental cut for Oxygen. Uses V7's score and nine original
Foley cues. Generate with python studio/v8/mix.py OUT. Requires numpy and FFmpeg.
No recordings, TTS calls or plug-ins. All event frame numbers are zero-based.
"""

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "oxygen_score", Path(__file__).resolve().parents[1] / "v7" / "score.py"
)
v7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v7)
SR, FPS, TAU = v7.RATE, v7.FPS, v7.TAU
axis, env, pitch, wind = v7.axis, v7.env, v7.pitch, v7.wind

# Each act enters on the first beat of its scene. The incoming texture enters
# 400 ms early and the outgoing chord is held for the other half of the overlap.
ACTS = [
    ("hook", "curiosity", 82, "Bm G D A Bm"),
    ("engine", "investigation", 104, "Bm Bm G A Bm Em F# Bm G D Em A"),
    ("sky", "tension", 122, "Bm A G F# Bm G Em F# Bm A"),
    ("limits", "resolution", 90, "G A Bm D D"),
]
# Transition instrument, duration, direction and intensity. At the candle
# match cuts use a narrow focus pull instead of a full stereo whip.
MOVES = {
    "fire": ("focus", 0.24, 0.10, 0.65),
    "engine": ("punch", 0.30, -0.70, 1),
    "pressure": ("whip", 0.31, 0.88, 0.84),
    "lungs": ("air", 0.32, -0.65, 0.72),
    "blood": ("punch", 0.28, 0.38, 0.89),
    "sky": ("lift", 0.34, -0.84, 0.98),
    "water": ("whip", 0.29, 0.85, 0.8),
    "return": ("lift", 0.34, -0.72, 1),
    "limits": ("focus", 0.30, 0.23, 0.81),
    "ending": ("focus", 0.26, -0.13, 0.57),
}


def place(track, at, y, pan=0):
    """Constant power at the stereo center, including continuous pan curves."""
    first = round(at * SR)
    i, j = max(0, first), min(len(track), first + len(y))
    if j <= i:
        return
    angle = (np.asarray(pan) + 1) * TAU / 8
    track[i:j, 0] += (y * np.cos(angle))[i - first : j - first]
    track[i:j, 1] += (y * np.sin(angle))[i - first : j - first]


def pad(track, start, notes, duration, act, rng):
    # Detuned, band-limited additive voices. Spread the upper voices but
    # always keep the fundamental of the bass drum and bass line centered.
    t = axis(duration + 0.8)
    shape = env(t, 0.8, 0.8) ** 0.5
    for i, note in enumerate(notes):
        a = TAU * pitch(note) * t
        pan = (-0.47, 0.10, 0.48)[i]
        detune = 0.0025 + 0.0007 * i
        y = np.sin(a * (1 - detune) + rng.uniform(0, TAU))
        y += 0.75 * np.sin(a * (1 + detune) + rng.uniform(0, TAU))
        y += (0.13 if act == 2 else 0.26) * np.sin(2 * a + 0.15 * np.cos(4 * t + i))
        y += 0.086 * np.sin(3 * a + i)
        y *= 0.91 + 0.09 * np.cos(TAU * 0.34 * t + i)
        place(track, start - 0.4, (0.034, 0.026, 0.029, 0.036)[act] * shape * y, pan)


def bass(note, dur):
    t = axis(dur)
    a = TAU * pitch(note) * t
    y = np.sin(a) + 0.33 * np.sin(2 * a) + 0.24 * np.sin(3 * a) * np.exp(-8 * t)
    return 0.118 * np.tanh(1.48 * y) * env(t, 0.012, 0.075) * np.exp(-0.82 * t / dur)


def kick(rng):
    t = axis(0.33)
    a = TAU * (53 * t + 2.55 * (1 - np.exp(-39 * t)))
    y = np.sin(a) + 0.31 * np.sin(2 * a) * np.exp(-31 * t)
    y += 0.17 * wind(t, rng, 3050, 1650) * np.exp(-135 * t)
    return 0.24 * np.tanh(1.48 * y) * env(t, 0.0016, 0.076) * np.exp(-9 * t)


def rim(rng):
    t = axis(0.22)
    y = 0.068 * wind(t, rng, 2900, 1630) * np.exp(-22 * t)
    y += (
        0.069 * np.sin(TAU * (183 * t + 0.48 * (1 - np.exp(-80 * t)))) * np.exp(-27 * t)
    )
    return y * env(t, 0.002, 0.08)


def pulse(note, dur, level):
    # Short FM envelope on the V7 pluck transient, avoiding a bell-like tail.
    t = axis(dur)
    a = TAU * pitch(note) * t
    y = np.sin(a + 0.96 * np.exp(-17 * t) * np.sin(2 * a))
    y *= np.exp(-3.3 * t / dur) * env(t, 0.003, 0.09)
    return level * (0.62 * y + 0.38 * v7.pluck(note, dur, True))


def section(index, start, stop, full, rng):
    _, _, bpm, progression = ACTS[index]
    chords = progression.split()
    beat = 60 / bpm
    length = stop - start
    music = np.zeros((round((length + 0.8) * SR), 2), np.float32)
    for bar in range(int(np.ceil(length / (4 * beat)))):
        pos = 0.4 + bar * 4 * beat
        span = min(4 * beat, length - (pos - 0.4))
        bass_note, *notes = v7.CHORDS[chords[bar % len(chords)]]
        pad(music, pos, notes, span, index, rng)
        # Resolve to a sustained D chord after the final puff.
        if index == 3 and bar >= 3:
            if bar == 3:
                place(music, pos, bass(38, 3.72) * 0.76)
                place(music, pos + 0.055, 0.074 * v7.pluck(74, 2.5, True), 0.18)
            continue
        if index in (0, 3):
            # Recurring, octave-displaced four-note question. Leave space for
            # the candle failure; let it resolve only as we return to the cake.
            motif = (
                ((0, 62), (1.5, 64), (2, 57), (3, 66))
                if bar == 0
                else (
                    ((0, notes[1]), (2.5, notes[2]))
                    if bar % 2
                    else ((0, notes[2]), (0.75, notes[1]), (2, notes[0]))
                )
            )
            for n, (step, note) in enumerate(motif):
                if step * beat >= span - 0.09:
                    continue
                stamp = pos + step * beat
                place(music, stamp, pulse(note, 1.03, 0.104), 0.26 * (-1) ** n)
                place(
                    music,
                    stamp + beat * 0.75,
                    0.19 * pulse(note, 0.58, 0.104),
                    -0.61 * (-1) ** n,
                )
            if index == 3:
                place(music, pos + 0.08, bass(bass_note, 1.6) * 0.68)
            continue
        # Offset the bass from the kick and open a pocket around the heartbeats.
        heavy = index == 2
        kicks = (0, 3, 6) if heavy else (0, 4)
        if heavy and bar >= 6:
            kicks = (0, 2, 4, 6) if bar % 2 else (0, 3, 5, 6)
        for k in range(8):
            stamp = pos + k * beat / 2
            if stamp >= length + 0.295:
                break
            absolute = start + stamp - 0.4
            if 32.92 < absolute < 34.41:
                continue
            if k in kicks:
                place(music, stamp, kick(rng) * (0.9 if heavy else 0.77))
            if k in ((2, 6) if not heavy else (4,)):
                place(music, stamp + 0.005, rim(rng) * 0.76, 0.13 * (-1) ** bar)
            if k % 2 or heavy:
                t = axis(0.102)
                hat = (
                    wind(t, rng, 7130, 1820)
                    * np.exp(-t * (48 if k != 7 else 25))
                    * env(t, 0.002, 0.045)
                )
                place(
                    music,
                    stamp + 0.003,
                    hat * (0.018 if k % 2 else 0.009),
                    rng.uniform(-0.47, 0.47),
                )
            if k in ((1, 4, 7) if heavy else (1, 5, 7)):
                note = bass_note + (7 if k == 7 and bar % 2 else 0)
                place(music, stamp, bass(note, beat * (0.48 if k == 7 else 0.82)))
            if k in ((1, 2, 5, 7) if heavy else (0, 3, 4, 6)):
                n = (0, 1, 2, 1, 0, 2, 1, 0)[k]
                note = notes[n] + (12 if bar % 4 == 3 and k >= 5 else 0)
                place(
                    music,
                    stamp,
                    pulse(note, 0.44, 0.071 if heavy else 0.081),
                    0.32 * (-1) ** (k + bar),
                )
            if k == 7 and bar % 4 == 3:
                place(music, stamp + beat * 0.25, rim(rng) * 0.36, -0.31)
    # Equal-power crossfade across 800 ms; discard pre-roll on the first bar.
    t = axis(length + 0.8)
    music *= np.sqrt(env(t, 0.8, 0.8))[:, None]
    left, right = round((start - 0.4) * SR), round((stop + 0.4) * SR)
    i, j = max(0, left), min(len(full), right)
    full[i:j] += music[i - left : j - left]


def transition(track, cut, scene, rng):
    kind, dur, direction, level = MOVES[scene]
    t = axis(dur)
    u = t / dur
    # Continuous noise-band crossfade, no filter resets or block clicks.
    center = np.sin(np.pi * u) ** 3
    high = {"focus": 940, "punch": 1660, "whip": 3150, "lift": 3750, "air": 2080}[kind]
    low = wind(t, rng, 410, 225)
    top = wind(t, rng, high, high * 0.45)
    whoosh = 0.046 * level * center * ((1 - center) * low + center * top)
    place(track, cut - dur / 2, whoosh, direction * np.tanh(4.9 * (u - 0.5)))
    if kind in ("punch", "focus", "lift"):
        # Centered pressure pulse gives the fast pan a precise impact.
        f = {"punch": 86, "focus": 138, "lift": 198}[kind]
        envelope = np.exp(-(((t - dur / 2) / 0.037) ** 2)) * center
        place(
            track,
            cut - dur / 2,
            0.103 * level * envelope * np.cos(TAU * (f * t - 74 * t * t)),
        )
    return dict(
        scene=scene,
        kind=kind,
        center=cut,
        frame=round(cut * FPS),
        center_sample=round(cut * SR),
        start=round(cut - dur / 2, 4),
        duration=dur,
        license="original",
    )


def write(path, y):
    if not np.isfinite(y).all() or np.abs(y).max() >= 1:
        raise ValueError("Invalid levels: " + path.name)
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, SR, 0, "NONE", ""))
        f.writeframes(np.rint(y * 32767).astype("<i2").tobytes())


def master(out, raw):
    # Allow AAC headroom and compensate the measured +0.42 LU on this cut.
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        src = Path(tmp) / "pre.wav"
        dst = Path(tmp) / "mix.wav"
        write(src, 0.83 * np.tanh(1.96 * raw))
        af = (
            "loudnorm=I=-15:TP=-2.55:LRA=11,aresample=48000,volume=-0.42dB,"
            f"apad=whole_len={len(raw)},atrim=end_sample={len(raw)}"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(src),
                "-af",
                af,
                "-ar",
                str(SR),
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                str(dst),
            ],
            check=True,
        )
        with wave.open(str(dst), "rb") as f:
            if (
                f.getnframes(),
                f.getframerate(),
                f.getnchannels(),
                f.getsampwidth(),
            ) != (len(raw), SR, 2, 2):
                raise ValueError("Unexpected mastered track format")
        dst.replace(out / "mix.wav")


def build(out):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    shots, starts, total = [], {}, 0
    for key, seconds, offset, *_ in v7.SCORE:
        starts[key] = total
        shots.append(
            dict(id=key, start=total, end=total + seconds, events={"beat": offset})
        )
        total += seconds
    plan = v7.arrange(dict(shots=shots, audio={}))
    if total != 70 or set(starts) - {"hook"} != set(MOVES):
        raise ValueError("Re-spot music for new edit")
    music = np.zeros((SR * total, 2), np.float32)
    sfx = np.zeros_like(music)
    duck = np.ones(len(music), np.float32)
    rng = np.random.default_rng(813)
    acts, transitions, cues = [], [], []
    for i, (scene, mood, bpm, _) in enumerate(ACTS):
        start = starts[scene]
        end = starts[ACTS[i + 1][0]] if i + 1 < len(ACTS) else total
        section(i, start, end, music, rng)
        acts.append(
            dict(
                start=start,
                end=end,
                mood=mood,
                bpm=bpm,
                kind="music",
                license="original",
            )
        )
    # A short stereo room confined to the music stem.
    dry = music.copy()
    for delay, gain in ((0.043, 0.097), (0.083, 0.057), (0.172, 0.044)):
        lag = round(delay * SR)
        music[lag:] += gain * dry[:-lag, ::-1]
    music[:960] *= np.linspace(0, 1, 960)[:, None]
    music[-SR:] *= np.cos(np.linspace(0, TAU / 4, SR))[:, None] ** 2
    for shot in shots:
        key = shot["id"]
        if key in MOVES:
            transitions.append(transition(sfx, shot["start"], key, rng))
        for c in shot["sfx"]:
            start = shot["start"] + c["at"]
            t = axis(c["duration"])
            y = v7.foley(c["kind"], t, rng) * env(t, 0.003, 0.014)
            y *= 1.92 if c["kind"] in ("pulse", "coast") else 1.36
            pan = 0.07 if key in ("water", "sky") else 0
            place(sfx, start, y, pan)
            v7.add(
                duck,
                start - 0.065,
                -0.38 * env(axis(c["duration"] + 0.32), 0.086, 0.27),
            )
            first = round(start * SR) + int(np.flatnonzero(np.abs(y) > 0.001)[0])
            frame = round(start * FPS)
            actual = round(first * FPS / SR)
            if abs(actual - frame) > 2 or start + c["duration"] > shot["end"]:
                raise ValueError("Foley alignment: " + key)
            cues.append(
                dict(c, scene=key, start=start, frame=frame, measured_frame=actual)
            )
    write(out / "music.wav", music)
    write(out / "sfx.wav", sfx)
    master(out, music * duck[:, None] + sfx)
    files = {
        f: hashlib.sha256((out / f).read_bytes()).hexdigest()
        for f in ("music.wav", "sfx.wav", "mix.wav")
    }
    plan["audio"].update(music=acts, crossfade_seconds=0.8, channels=2)
    report = dict(
        status="HOLD",
        duration=total,
        sample_rate=SR,
        fps=FPS,
        provenance="Original V7 synthesis and V8 arrangement. Instrumental editorial timing only.",
        files_sha256=files,
        audio=plan["audio"],
        sfx=cues,
        transitions=transitions,
    )
    (out / "events.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    build(sys.argv[1])
