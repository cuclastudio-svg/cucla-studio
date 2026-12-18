"""Compose to picture, from action windows rather than one project BPM.
Each phrase starts/ends on two editorial anchors. Short and long have their own
subdivision density, articulation and orchestration. No audio files are read.
"""

import numpy as np
from instruments10 import note, SR
from foley13 import SCENES, CUTS

# Absolute endpoints, dramatic intention, bass note, upper voicing, principal,
# melody (a dot indicates space), pulse. One score line per picture beat.
LINES = [
    (0, 0.4, "question", 38, [62, 65, 69], "pizz", "74 77", "tick"),
    (0.4, 1.6, "climb the wick", 38, [57, 65, 69], "pizz", "81 . 80 81 86 .", "walk"),
    (1.6, 3.7, "eyelids", 43, [58, 62, 69], "reed", "70 . 69 67 . . 62 65", "waltz"),
    (
        3.7,
        6,
        "back to cake",
        45,
        [55, 61, 64],
        "pizz",
        "69 73 76 . 79 77 76 73 69 .",
        "walk",
    ),
    (6, 7.3, "lose air", 38, [57, 62, 65], "keys", "74 . 77 76 74 .", "thin"),
    (
        7.3,
        8.6,
        "flame shrinking",
        37,
        [55, 61, 64],
        "pizz",
        "73 69 67 64 61 . . .",
        "stall",
    ),
    (8.6, 10.1, "smoke hangs", None, [], "bell", ". . . . 81 .", "rest"),
    (10.1, 12, "who blew it", 46, [57, 62, 65], "reed", "58 . 65 64 65 . . .", "wink"),
    (
        12,
        13.3,
        "cylinder",
        38,
        [53, 57, 62],
        "pizz",
        "62 69 65 69 62 69 65 69",
        "drive",
    ),
    (
        13.3,
        15,
        "misfire",
        36,
        [55, 60, 64],
        "pizz",
        "60 67 64 . 60 67 . 64 . .",
        "stall",
    ),
    (
        15,
        18,
        "tank still full",
        34,
        [53, 57, 62],
        "reed",
        "65 . 62 65 69 . 72 69 67 65 62 .",
        "walk",
    ),
    (18, 19.1, "needle lock", 45, [55, 61, 64], "keys", "69 76 79 .", "tick"),
    (
        19.1,
        602 / 30,
        "fall",
        45,
        [61, 64, 70],
        "pizz",
        "82 81 79 76 73 70 69 .",
        "drive",
    ),
    (
        602 / 30,
        22.4,
        "low answer",
        38,
        [53, 60, 64],
        "reed",
        "50 . . 57 60 . 62 .",
        "wink",
    ),
    (
        22.4,
        25,
        "ear ring",
        41,
        [57, 60, 67],
        "bell",
        ". . 81 79 . 77 76 . 72 .",
        "thin",
    ),
    (25, 26.1, "airway", 43, [58, 62, 65], "pizz", "67 70 74 77", "thin"),
    (
        26.1,
        29.3,
        "inhale",
        46,
        [57, 62, 65],
        "keys",
        "58 . 65 69 . 72 74 . 77 81 . .",
        "rise",
    ),
    (
        29.3,
        32,
        "exhale",
        45,
        [55, 62, 64],
        "reed",
        "79 . 76 74 . 72 69 . 67 64 62 .",
        "fall",
    ),
    (32, 33, "enter vessel", 38, [57, 62, 65], "pizz", "74 69 65 62", "drive"),
    (
        33,
        35.8,
        "heart replies",
        None,
        [57, 60, 65],
        "keys",
        ". . 65 69 . . 72 74 . . 76 77 . 76",
        "heart",
    ),
    (
        35.8,
        39,
        "follow cell",
        34,
        [57, 62, 65],
        "pizz",
        "70 . 74 77 81 . 79 77 74 . 70 72 74 77 79 .",
        "walk",
    ),
    (39, 40, "sunburst", 41, [57, 60, 67], "bell", "81 . 84 .", "open"),
    (40, 41.2, "pull to reveal", 36, [55, 60, 64], "keys", "79 76 72 67 64 .", "thin"),
    (
        41.2,
        45,
        "scatter",
        41,
        [57, 60, 64],
        "pizz",
        "65 69 72 . 76 77 . 81 79 76 72 69 . 67 69 .",
        "waltz",
    ),
    (45, 46.1, "rim of glass", 43, [58, 62, 65], "keys", "67 74 77 .", "thin"),
    (
        46.1,
        48.3,
        "magnifier",
        36,
        [58, 62, 64],
        "bell",
        "72 . 79 76 . 74 72 .",
        "water",
    ),
    (
        48.3,
        51,
        "bonds",
        41,
        [57, 60, 67],
        "pizz",
        "77 81 84 . 81 77 . 76 72 69 . .",
        "water",
    ),
    (51, 52.1, "blue orbit", 46, [57, 62, 65], "keys", "70 74 77 81", "open"),
    (
        52.1,
        54.7,
        "oxygen returns",
        43,
        [58, 62, 65],
        "reed",
        "79 . 77 74 70 . 69 70 74 . . .",
        "rise",
    ),
    (54.7, 58, "wait", 45, [55, 61, 64], "pizz", ". . 69 . 73 76 . . 79 . . .", "wink"),
    (58, 60.2, "still dark", 38, [57, 62, 65], "reed", "62 . . 65 69 . . .", "thin"),
    (
        60.2,
        63,
        "cold wick",
        None,
        [61, 64, 67],
        "keys",
        ". . . 73 . . 76 . . 79 . .",
        "suspense",
    ),
    (63, 64.2, "match", 45, [55, 61, 64], "pizz", "69 73 76 79 81 .", "drive"),
    (64.2, 65.1, "ignition", 38, [57, 62, 66], "bell", "86 . 81 .", "open"),
    (
        65.1,
        67.4,
        "second wish",
        43,
        [59, 62, 66],
        "pizz",
        "79 78 74 71 . 74 78 79 81 . . .",
        "waltz",
    ),
    (67.4, 2038 / 30, "puff", None, [], "pizz", ".", "rest"),
    (2038 / 30, 68.2, "look", None, [], "reed", "57", "rest"),
    (
        68.2,
        70,
        "two one catch",
        38,
        [57, 62, 66],
        "pizz",
        "74 . 78 . 81 85 . 86 . .",
        "wink",
    ),
]


def solo(kind, m, d, seed):
    # Additional acoustic colors. Reed has a delayed vibrato, odd partials
    # and breath. String uses the comb response of an offset pluck.
    if kind not in ("reed", "pizz"):
        return note(kind, m, d, seed, 0.86)
    rng = np.random.default_rng(seed)
    t = np.arange(round(SR * d)) / SR
    f = 440 * 2 ** ((m - 69) / 12)
    if kind == "reed":
        phase = (
            2
            * np.pi
            * f
            * np.cumsum(
                1
                - 0.021 * np.exp(-63 * t)
                + 0.004 * np.sin(32 * t) * np.minimum(1, 6 * t)
            )
            / SR
        )
        y = sum(
            a * np.sin(h * phase)
            for h, a in [(1, 1), (2, 0.24), (3, 0.52), (5, 0.18), (7, 0.11), (9, 0.055)]
        )
        y += rng.normal(0, 0.017, len(t))
        y *= np.minimum(1, t / 0.024) * (0.67 + 0.33 * np.exp(-14 * t))
    else:
        p = rng.uniform(0.15, 0.28)
        y = np.zeros(len(t))
        for h in range(1, min(22, int(14000 / f))):
            y += (
                np.sin(h * np.pi * p)
                / h**1.13
                * np.sin(2 * np.pi * f * h * (1 + 0.000034 * h * h) * t)
                * np.exp(-(6.3 + 0.9 * h + 0.17 * h * h) * t)
            )
        y += rng.normal(0, 0.08, len(t)) * np.exp(-118 * t)
        y *= np.minimum(1, t / 0.0019)
    y *= np.minimum(1, (d - t) / min(0.061, d * 0.32))
    return np.column_stack([y, y]) * 0.82 / max(1e-6, np.abs(y).max())


# Rests and stings are tied to a beat, so re-timing one beat does not
# shift an unrelated reaction. Seconds relative to its first frame.
RESTS = {"b07": (-0.09, 0.9), "b30": (-0.06, 0.52), "b36": (-0.10, None)}


def build(fmt, timeline=None):
    if timeline is None:
        timeline = dict(
            fps=30,
            beats=[
                dict(
                    beat_id=f"b{i+1:02}",
                    scene_id=SCENES[np.searchsorted(CUTS, row[0], "right") - 1],
                    start_frame=round(row[0] * 30),
                    end_exclusive=round(row[1] * 30),
                )
                for i, row in enumerate(LINES)
            ],
        )
    beats = timeline["beats"]
    if [b["beat_id"] for b in beats] != [f"b{i+1:02}" for i in range(len(LINES))]:
        raise ValueError("Review the Oxygen cue sheet")
    return compose(
        fmt,
        timeline,
        {b["beat_id"]: row[2:] for b, row in zip(beats, LINES)},
        RESTS,
        {"b38": 1.18},
    )


def compose(fmt, timeline, arrangement, rests=None, cadences=None):
    """Reusable per-story renderer. Map beat IDs to (action, root, chord,
    solo, space-delimited notes, groove). Windows are derived from frames.
    Optional rests and cadences are relative seconds indexed by beat ID.
    """
    beats = timeline["beats"]
    fps = timeline["fps"]
    if not beats or fps <= 0 or len({b["beat_id"] for b in beats}) != len(beats):
        raise ValueError("Beat IDs or fps")
    lines = [
        (b["start_frame"] / fps, b["end_exclusive"] / fps, *arrangement[b["beat_id"]])
        for b in beats
    ]
    total = lines[-1][1]
    if total <= 0:
        raise ValueError("duration")
    if fmt not in ("short", "long"):
        raise ValueError(fmt)
    fast = fmt == "short"
    bus = np.zeros((round(total * SR), 2), np.float32)
    plan = []
    for ix, (a, b, action, root, chord, lead, mel, groove) in enumerate(lines):
        if a != (lines[ix - 1][1] if ix else 0) or b <= a:
            raise ValueError(action)
        cue = dict(
            beat_id=beats[ix]["beat_id"],
            scene=beats[ix]["scene_id"],
            start=a,
            end=b,
            action=action,
            gesture=groove,
            notes=[],
        )
        plan.append(cue)

        def play(s, kind, pitch, length, gain, pan=0):
            length = min(length, b - s, total - s)
            if length < 0.035:
                return
            seed = 130000 + ix * 1000 + len(cue["notes"])
            x = solo(kind, pitch, length, seed)
            pos = round(s * SR)
            n = min(len(x), len(bus) - pos)
            bus[pos : pos + n] += x[:n] * np.sqrt([1 - pan, 1 + pan]) * gain
            cue["notes"].append(
                [
                    round(s, 5),
                    kind,
                    pitch,
                    round(length, 5),
                    round(gain, 4),
                    round(pan, 3),
                ]
            )

        notes = mel.split()
        step = (b - a) / len(notes)
        for j, m in enumerate(notes):
            if m == ".":
                continue
            s = a + j * step
            if (
                not fast
                and j % 2
                and step < 0.22
                and j + 1 < len(notes)
                and notes[j + 1] != "."
            ):
                continue
            dur = step * (1.06 if fast else 1.43) if lead != "bell" else 0.56
            if lead == "reed":
                dur = min(dur, step * 0.86)
            play(
                s,
                lead,
                int(m),
                dur,
                {"reed": 0.122, "bell": 0.134, "keys": 0.162, "pizz": 0.209}[lead]
                * (1 if j % 2 == 0 else 0.81),
                0.19 * np.cos(j * 2),
            )
            if j == 0 and groove in ("walk", "drive", "open", "waltz"):
                play(s, "keys", int(m) - 12, 0.43, 0.114, -0.25)
        if groove == "rest":
            continue
        d = b - a
        # Voicings shared with the melodic cue. Sustain inner voices across
        # the subdivisions and bow the offbeats rather than doubling the lead.
        if chord and groove not in (
            "suspense",
            "heart",
            "open",
            "rise",
            "fall",
            "thin",
        ):
            for k, m in enumerate(chord):
                play(
                    a + 0.012 * k,
                    "strings",
                    m - 12 if k == 0 else m,
                    d * (0.71 if groove in ("wink", "stall") else 1),
                    0.082 if k == 0 else 0.062,
                    (-0.48, 0.18, 0.57)[k],
                )
            if groove in ("waltz", "walk", "drive", "water"):
                for j in range(0, len(notes), 3 if groove == "waltz" else 4):
                    s = a + j * step
                    play(s, "tom", 45, 0.29, 0.103)
                    play(
                        s + 0.027,
                        "strings",
                        chord[1] + 12,
                        min(0.46, step * 1.95),
                        0.054,
                        -0.59,
                    )
                    play(s + step * 0.94, "hat", 64, 0.12, 0.041, 0.47)
                    if j % 8 == 0:
                        play(s + 0.014, "bass", root, 0.39, 0.118)
        if cue["beat_id"] in (cadences or {}):
            # Last two fingers, then land in D major together on the grab.
            for k, m in enumerate([50, 57, 66, 74, 78]):
                play(
                    a + cadences[cue["beat_id"]] + 0.009 * k,
                    "keys",
                    m,
                    0.59,
                    0.13,
                    -0.52 + 0.26 * k,
                )
        if groove == "thin":
            for j in range(1, len(notes), 2):
                play(
                    a + j * step,
                    "pizz",
                    chord[j % 3],
                    0.215,
                    0.125,
                    (-1) ** (j // 2) * 0.32,
                )
        if root is not None:
            play(
                a,
                "bass" if groove in ("drive", "walk", "stall") else "pizz",
                root,
                0.43,
                0.18,
            )
        if groove in ("rise", "fall", "thin", "open", "heart", "suspense", "water"):
            for k, m in enumerate(chord):
                play(
                    a + 0.018 * k,
                    (
                        "swell"
                        if groove in ("rise", "suspense")
                        else "strings" if groove in ("open", "fall", "heart") else "pad"
                    ),
                    m,
                    d,
                    0.096 if groove != "suspense" else 0.047,
                    (-0.62, 0, 0.62)[k],
                )
        elif groove == "wink":
            for j, m in enumerate(chord):
                play(a + min(d * 0.37, 0.52), "pizz", m, 0.2, 0.14, -0.5 + 0.5 * j)
        else:
            cycle = 3 if groove == "waltz" else 4
            for j in range(len(notes)):
                s = a + j * step
                if groove == "stall" and j >= len(notes) * 0.7:
                    break
                if j % cycle == 0 and j:
                    play(s, "pizz", root + (7 if j == cycle else 0), 0.31, 0.19)
                if j % cycle in ([1, 2] if cycle == 3 else [2]):
                    for k, m in enumerate(chord):
                        play(
                            s + 0.008 * k,
                            "pluck" if fast else "keys",
                            m,
                            0.16 if fast else 0.28,
                            0.105,
                            -0.48 + k * 0.47,
                        )
                if j % 2 == 1 and fast:
                    play(s, "shaker", 65, 0.10, 0.054, (-1) ** (j // 2) * 0.49)
                if j % cycle == 0:
                    play(
                        s,
                        "kick" if groove == "drive" else "rim",
                        48,
                        0.15,
                        0.135 if groove == "drive" else 0.082,
                    )
        if groove in ("water", "rise", "open", "fall", "thin"):
            for j in range(1, len(notes), 2):
                play(
                    a + j * step,
                    "pluck" if groove == "water" else "shaker",
                    chord[j % 3] + (12 if groove == "water" else 0),
                    0.21,
                    0.098 if groove == "water" else 0.048,
                    0.55 * (-1) ** (j // 2),
                )
    # Short stereo room, no delay across a deliberate dropout.
    dry = bus.copy()
    # Deterministic, diffuse small-room response, filtered at both extremes.
    from scipy.signal import fftconvolve, butter, sosfilt

    rng = np.random.default_rng(139)
    rt = np.arange(round(0.73 * SR)) / SR
    impulse = np.exp(-8.9 * rt) * rng.standard_normal((len(rt), 2)).T
    impulse[:, :980] = 0
    impulse = sosfilt(
        butter(2, [180, 7400], fs=SR, btype="bandpass", output="sos"), impulse
    )
    for side, h in enumerate(impulse):
        bus[:, side] += (
            0.28 * fftconvolve(dry.mean(axis=1), h / np.linalg.norm(h))[: len(dry)]
        )
    for ms, p in [(27, 0.11), (46, 0.085), (79, 0.069), (118, 0.038), (161, 0.025)]:
        n = round(ms * SR / 1000)
        bus[n:] += dry[:-n, ::-1] * p
    for cue in plan:
        if cue["beat_id"] not in (rests or {}):
            continue
        begin, stop = rests[cue["beat_id"]]
        start = max(0, cue["start"] + begin)
        end = cue["end"] if stop is None else min(cue["end"], cue["start"] + stop)
        if not start < end:
            raise ValueError("rest")
        cue["music_rest"] = [start, end]
        k = round(start * SR)
        fade = min(k, 2400)
        bus[k - fade : k] *= np.linspace(1, 0, fade)[:, None]
        bus[k : round(end * SR)] = 0
    fade = min(len(bus), 6200)
    bus[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return bus, plan


def combine(music, fx, log):
    gain = np.ones(len(music), np.float32)
    for e in log:
        n = round(e["at"] * SR)
        left = max(0, n - 2100)
        right = min(len(gain), n + 11200)
        env = np.interp(
            np.arange(left, right) - n, [-2100, 0, 2500, 11200], [1, 0.61, 0.70, 1]
        )
        if e["priority"] != 1:
            env = 0.52 + 0.48 * env
        gain[left:right] = np.minimum(gain[left:right], env)
    return music * gain[:, None] + fx * 0.52
