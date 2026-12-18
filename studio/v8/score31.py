"""A short chord-relative call, developed through the action and resolved at payoff."""

import numpy as np
import foley13 as F

SR = F.SR


def arrange(rows, parts, phrases, fast):
    """Reuse the V17 player and V13 instrument pool. Reserve melodic space first."""
    gestures = []
    jumps = 0
    for i, b in enumerate(rows):
        key = b["beat_id"]
        title, root, chord, lead, line, groove = parts[key]
        low, mid, high = chord
        move = b.get("move")
        act = b.get("act")
        step = b.get("step")
        at = b["at"]
        end = b["end"]
        voice = "pizz"
        spacing = 0.12 if fast else 0.165
        start = at + 0.235
        pitches = []
        # Leave the storyteller space between the opening and the proof.
        if act == "problem":
            groove = "heart"
            lead = "keys"
        if move == "jump":
            jumps += 1
            flight = min(0.64, (at - b["start"]) * 0.8)
            start = at - flight
            spacing = flight / 4
            # Third note lands at the apex. Replay uses a different register.
            pitches = (
                [low, high, low + 12, mid]
                if jumps % 2
                else [mid, low + 12, mid + 12, high]
            )
            voice = "keys" if jumps % 2 else "pluck"
            groove = "rise"
        elif b["role"] == "hook":
            pitches = [low, high, low + 12, mid]
            groove = "drive" if fast else "walk"
        elif step == "insight":
            pitches = [low, high, mid]
            spacing *= 1.48
            voice = "keys"
            groove = "thin"
        elif b["role"] == "payoff":
            pitches = [low, high, low + 12, root + 24]
            voice = "bell"
            groove = "open"
        elif move == "run":
            groove = "drive"
        if b.get("still24"):
            start = max(start, b["still24"]["stop"] / 30 + 0.135)
        notes = line.split()
        if act == "problem" or step == "insight":
            notes = [v if j % 4 == 0 else "." for j, v in enumerate(notes)]
        if pitches and start + (len(pitches) - 1) * spacing + 0.14 < end:
            phrases[:] = [p for p in phrases if p["beat_id"] != key]
            phrases.append(
                dict(
                    index=i,
                    beat_id=key,
                    role=b["role"],
                    start=start,
                    step=spacing,
                    voice=voice,
                    pitches=pitches,
                )
            )
            for j in range(len(notes)):
                t = b["start"] + j * b["seconds"] / len(notes)
                if start - 0.14 <= t < start + len(pitches) * spacing + 0.26:
                    notes[j] = "."
        parts[key] = (title, root, chord, lead, " ".join(notes), groove)
        if move == "jump":
            gestures.append(
                dict(
                    beat_id=key,
                    launch=at - flight,
                    apex=at - flight / 2,
                    landing=at,
                    place=b["place"],
                    end=end,
                )
            )
    phrases.sort(key=lambda phrase: phrase["start"])
    return gestures


def perform(gestures, music, effects):
    """Keep dry action sounds separate from the music and its automatic rests."""
    for q in gestures:
        left, right = [round(q[k] * SR) for k in ("launch", "landing")]
        rng = np.random.default_rng(31000 + right)
        t = np.arange(right - left) / SR
        arc = np.sin(np.pi * np.arange(len(t)) / (len(t) - 1))
        # Motion thins the accompaniment mid-flight and restores it at the impact.
        music[left:right] *= (1 - 0.52 * arc**2)[:, None]
        pan = np.linspace(-0.4, 0.4, len(t))
        air = 0.027 * arc**2 * F.band(t, rng, 430, 2200)
        effects[left:right] += air[:, None] * np.sqrt(
            np.column_stack([1 - pan, 1 + pan])
        )
        if q["place"] == "ice":
            # Frozen crust fractures in three decreasing, spatially scattered ticks.
            for delta, hz, pan in [
                (0, 1220, 0.24),
                (0.037, 1630, -0.15),
                (0.074, 940, 0.32),
            ]:
                d = min(0.14, q["end"] - q["landing"] - delta)
                if d < 0.04:
                    continue
                tick = F.contact(d, hz, rng, 0.38)
                k = right + round(delta * SR)
                n = min(len(effects) - k, len(tick))
                effects[k : k + n] += (
                    tick[:n, None]
                    * np.sqrt([1 - pan, 1 + pan])
                    * (0.078 - 0.52 * delta)
                )


def play(music, rows, phrases, cues, fast):
    """V17 uses a fixed three-note articulation. Render extended calls separately."""
    import music17, score13

    music17.perform(
        music, rows, [p for p in phrases if len(p["pitches"]) == 3], cues, fast
    )
    for p in phrases:
        if len(p["pitches"]) == 3:
            continue
        i = p["index"]
        b = rows[i]
        for j, pitch in enumerate(p["pitches"]):
            at = p["start"] + j * p["step"]
            sustain = 0.45 if j == 3 and b.get("move") != "jump" else 1.14 * p["step"]
            d = min(sustain, b["end"] - at)
            tone = score13.solo(p["voice"], pitch, d, 31000 + 4 * i + j)
            gain = (0.095 + 0.047 * b["energy"]) * (0.91, 0.72, 1, 0.84)[j]
            pan = (-0.27, -0.11, 0.14, 0.26)[j]
            k = round(at * SR)
            n = min(len(tone), round(b["end"] * SR) - k)
            fade = min(n, 720)
            tone[n - fade : n] *= np.linspace(1, 0, fade)[:, None]
            music[k : k + n] += tone[:n] * gain * np.sqrt([1 - pan, 1 + pan])
            cues[i]["notes"].append(
                [round(at, 5), p["voice"], pitch, round(d, 5), round(gain, 4), pan]
            )
        cues[i]["notes"].sort(key=lambda row: row[0])
