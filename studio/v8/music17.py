"""Story-aware orchestration on the existing 48 kHz clock."""

import numpy as np
import score13, foley13 as F

SR = F.SR


def arrange(rows, parts, fast):
    # Reserve space for a three-note call and its answer. A repeated turn
    # changes the direction of the answer instead of replaying the opening.
    phrases = []
    tension = 0
    for i, b in enumerate(rows):
        key = b["beat_id"]
        title, root, chord, lead, line, groove = parts[key]
        role = b["role"]
        notes = line.split()
        if role == "turn":
            tension += 1
        if role not in ("hook", "turn", "payoff"):
            continue
        step = 0.126 if fast else 0.174
        delay = 0.18 if role == "hook" else 0.245
        start = b["at"] + delay
        if b.get("still24"):
            start = max(start, b["still24"]["stop"] / 30 + 0.115)
        if start + 2 * step + 0.12 > b["end"]:
            continue
        low, mid, high = chord
        melody = {
            "hook": [low, high, mid],
            "turn": [high, mid, low] if tension % 2 else [mid, low, high],
            "payoff": [mid, high, root + 24],
        }[role]
        if role == "payoff":
            tension = 0
        voice = {"market": "pizz", "rail": "keys", "air": "bell"}[b["material"]]
        if role == "turn" and b["pose"] == "shock" and b["material"] == "market":
            voice = "reed"
        for j in range(len(notes)):
            at = b["start"] + j * b["seconds"] / len(notes)
            if start - 0.14 <= at < start + 2 * step + 0.24:
                notes[j] = "."
        parts[key] = (title, root, chord, lead, " ".join(notes), groove)
        phrases.append(
            dict(
                index=i,
                beat_id=key,
                role=role,
                start=start,
                step=step,
                voice=voice,
                pitches=melody,
            )
        )
    return phrases


def perform(music, rows, phrases, cues, fast):
    for p in phrases:
        i = p["index"]
        b = rows[i]
        for j, pitch in enumerate(p["pitches"]):
            at = p["start"] + j * p["step"]
            d = min(b["end"] - at, p["step"] * 1.38 if j < 2 else 0.47)
            gain = (0.094 + 0.054 * b["energy"]) * [0.88, 0.73, 1][j]
            pan = (j - 1) * 0.19
            sound = score13.solo(p["voice"], pitch, d, 17000 + 3 * i + j)
            k = round(at * SR)
            n = min(len(sound), round(b["end"] * SR) - k)
            fade = min(n, 720)
            sound = sound[:n].copy()
            sound[-fade:] *= np.linspace(1, 0, fade)[:, None]
            music[k : k + n] += sound * gain * np.sqrt([1 - pan, 1 + pan])
            cues[i]["notes"].append(
                [round(at, 5), p["voice"], pitch, round(d, 5), round(gain, 4), pan]
            )
        cues[i]["notes"].sort(key=lambda n: n[0])


def transitions(rows, effects, fast):
    log = []
    for i, b in enumerate(rows):
        kind = b["transition"]
        if not i or kind not in ("whip", "dive", "settle"):
            continue
        # Leave a clean attack when the prop already carries the cut.
        d, lo, hi = {
            "whip": (0.21, 410, 3500),
            "dive": (0.31, 145, 1620),
            "settle": (0.25, 230, 970),
        }[kind]
        d *= 1 if fast else 1.24
        if min(b["at"] - b["start"], b["start"] - rows[i - 1]["at"]) < d / 2 + 0.055:
            continue
        rng = np.random.default_rng(17000 + b["start_frame"])
        x = F.sweep(d, rng, lo, hi)
        if kind == "settle":
            x = x[::-1]
        pan = np.linspace(0.65, -0.65, len(x)) if kind == "whip" else np.zeros(len(x))
        k = round(b["start"] * SR) - len(x) // 2
        gain = (0.064 + 0.068 * b["energy"]) * (1 if fast else 0.76)
        effects[k : k + len(x)] += (
            np.column_stack((x * np.sqrt(1 - pan), x * np.sqrt(1 + pan)))
            * gain
            / max(abs(x))
        )
        log.append(
            dict(
                beat_id=b["beat_id"],
                frame=b["start_frame"],
                kind=kind,
                duration=d,
                peak=gain,
            )
        )
    return log


def carve(music, effects):
    # Follow the actual dry effects in 5 ms blocks, with 15 ms look-ahead.
    # This also protects secondary coin strikes outside the nominal hit.
    block = 240
    n = len(music)
    peaks = np.max(abs(effects), axis=1)
    a = np.maximum.reduceat(peaks, np.arange(0, n, block))
    target = np.clip((a - 0.045) / 0.34, 0, 1)
    for j in range(1, len(a)):
        target[j] = max(target[j], target[j - 1] * 0.948)
    for j in range(len(a) - 2, -1, -1):
        target[j] = max(target[j], target[j + 1] - 0.31)
    gain = np.interp(np.arange(n), np.arange(len(a)) * block, 1 - 0.31 * target)
    mask = peaks > 0.09
    before = np.sum(music[mask] ** 2, dtype=float)
    music *= gain[:, None]
    after = np.sum(music[mask] ** 2, dtype=float)
    return dict(
        samples=int(mask.sum()),
        music_change_db=round(
            float(10 * np.log10((after + 1e-12) / (before + 1e-12))), 3
        ),
    )
