"""Frame-locked score, location beds and prop sounds for short stories.

Use the studio/v8 directory on PYTHONPATH, as for score13. No input recordings.
The returned stereo signal is a premix. Measure and master after any speech.
"""

from math import tau
from hashlib import blake2s
import numpy as np
import score13, music17, score31
import speech18
import weather_audio19
import ambient20
import ambient21, color21
import foley13 as F

SR = F.SR
# The harmonic rhythm follows the script. Adjacent returns to a role get
# different inversions, or a related chord with the same top note.
PROGRESSIONS = {
    "rush": (
        (40, 55, 59, 64),
        (36, 55, 60, 64),
        (35, 54, 57, 63),
        (38, 54, 57, 62),
        (43, 55, 59, 62),
    ),
    "mystery": (
        (38, 57, 62, 65),
        (34, 57, 62, 65),
        (45, 55, 61, 64),
        (41, 57, 60, 64),
        (43, 58, 62, 65),
    ),
    "comedy": (
        (43, 55, 59, 62),
        (36, 55, 60, 64),
        (38, 54, 60, 62),
        (40, 55, 59, 64),
        (45, 57, 60, 64),
    ),
}
FUNCTIONS = {
    "hook": (0, 4),
    "setup": (1, 3, 4),
    "turn": (2, 4, 2),
    "detail": (3, 1, 4),
    "explain": (1, 4, 2, 3),
    "payoff": (0,),
}
LEADS = {
    "rail": ("pizz", "keys", "pizz", "reed"),
    "air": ("bell", "keys", "keys", "pizz"),
    "market": ("pizz", "reed", "keys", "pizz"),
}
GROOVES = {
    "rail": ("drive", "walk", "tick", "stall"),
    "air": ("open", "rise", "water", "thin"),
    "market": ("waltz", "wink", "walk", "tick"),
}
# Indices into a five-note chord ladder. The first three form a recurring call.
FIGURES = {
    "rush": (0, 2, 1, 2, 3, 2, 1, 0),
    "mystery": (1, 2, 4, 3, 1, 0, 2, 1),
    "comedy": (0, 2, 3, 1, 2, 0, 1, 3),
}


def _seed(*parts):
    return int.from_bytes(
        blake2s(str(parts).encode(), digest_size=4).digest(), "little"
    )


def _arrange(rows, mood, brisk):
    out = {}
    seen = {}
    for i, b in enumerate(rows):
        role, mat, e, d = b["role"], b["material"], b["energy"], b["seconds"]
        repeat = seen.get(role, 0)
        seen[role] = repeat + 1
        seq = FUNCTIONS[role]
        h = seq[repeat % len(seq)]
        root, *chord = PROGRESSIONS[mood][h]
        lead = LEADS[mat][(i + repeat) % 4]
        groove = GROOVES[mat][(i + repeat) % 4]
        if role == "turn":
            groove = {"rush": "stall", "comedy": "wink", "mystery": "suspense"}[mood]
            lead = "reed" if mood == "comedy" else "keys"
        elif role == "payoff":
            groove = "open" if mat == "air" else "wink"
            lead = "bell" if mat == "air" else "pizz"
        elif role == "explain" or e < 0.38:
            groove = "thin" if i % 2 else "heart"
            lead = "keys"
        elif e > 0.76 and mat == "rail":
            groove = "drive"
        elif e > 0.7 and mat == "air":
            groove = "rise" if i % 2 else "open"
        cycle = 3 if groove == "waltz" else 2
        density = (3.2 + 1.95 * e) * (0.84 if not brisk else 1)
        count = max(2, round(d * density / cycle)) * cycle
        scale = [*chord, chord[0] + 12, chord[1] + 12]
        shape = list(FIGURES[mood])
        if role in ("detail", "explain") and i % 2:
            shape.reverse()
        if role == "payoff":
            shape = [*shape[:3], 2, 1, 0, 2, 0]
        mel = []
        for k in range(count):
            sparse = role in ("detail", "explain") or e < 0.5
            quiet = k % 4 in (1, 3) if sparse else (k + repeat) % 4 == 3
            # Keep the lead out of the Foley transient. Percussion and strings
            # still trace the phrase, except during authored contrast rests.
            if (
                abs(k / count - b["hit"]) * d < 0.092
                or quiet
                or role == "payoff"
                and k >= count - 2
            ):
                mel.append(".")
            else:
                m = scale[shape[(k + repeat) % len(shape)]]
                mel.append(str(m + 12 if m < 64 and lead == "bell" else m))
        out[b["beat_id"]] = (
            role + " / " + b["sound"],
            root,
            chord,
            lead,
            " ".join(mel),
            groove,
        )
    return out


def _fx(name, rng, hz, energy, duration, brisk):
    """Material resonances, friction, airy transitions and cartoon foley."""

    def t(sec):
        return F.time(min(sec, duration))

    if name in ("coin", "bell", "ding", "chime", "glint"):
        f = hz * {"coin": 3.12, "bell": 2, "ding": 1.5, "chime": 2, "glint": 3}[name]
        x = t(
            {"coin": 0.38, "glint": 0.73, "chime": 1.26, "ding": 0.95, "bell": 0.82}[
                name
            ]
        )
        metal = F.modal(x, f, 4 / len(x) * SR, (1, 2.01, 2.73, 4.12))
        metal += 0.39 * F.modal(x, f * 1.006, 7, (1, 1.53, 3.17))
        if name == "coin":
            for at in (0, 0.076, 0.119, 0.15):
                F.layer(
                    metal,
                    at,
                    F.contact(0.073, rng.uniform(1700, 2400), rng, 0.9)
                    * np.exp(-13 * at),
                )
        elif name in ("chime", "glint"):
            for j in range(2):
                ping = F.modal(x, f * (1.5, 2)[j], 8) * F.taper(x, 0.026, 0.128)
                F.layer(metal, 0.097 * (j + 1), ping * 0.55)
        return metal
    if name == "till":
        x = t(0.684)
        y = 0.25 * F.band(x, rng, 510, 2400) * F.taper(x, 0.015, 0.42)
        for j, stamp in enumerate((0, 0.036, 0.094, 0.133, 0.176, 0.289)):
            F.layer(y, stamp, F.contact(0.092, 216 + 49 * j, rng, 0.72))
        F.layer(y, 0.174, 0.88 * F.modal(x, 2 * hz, 7.2))
        return y
    if name == "pop":
        x = t(0.166)
        return F.oscillator(F.contour(x, hz * 0.63, hz * 1.67, hz * 1.92)) * np.exp(
            -21 * x
        )
    if name in ("fabric", "paper"):
        x = t(0.355 if name == "fabric" else 0.472)
        y = F.rustle(x, rng)
        if name == "paper":
            for pos in (0.011, 0.047, 0.125, 0.207):
                F.layer(y, pos, F.contact(0.038, rng.uniform(1710, 2640), rng, 1.57))
            y += 0.31 * F.band(x, rng, 3700, 8260) * F.taper(x, 0.027, 0.338)
        else:
            y = y * 0.68 + 0.61 * F.rubber(x, rng)
        return y
    if name in ("train", "clack"):
        x = t(0.33 if name == "clack" else 1.41)
        y = 0.18 * F.band(x, rng, 76, 287) + 0.088 * F.band(x, rng, 788, 2641)
        y *= F.taper(x, 0.033, 0.201)
        for at in np.arange(0, x[-1] - 0.091, 0.321 - 0.083 * energy):
            F.layer(y, at, F.contact(0.093, 158, rng, 0.87))
            F.layer(y, at + 0.062, 0.6 * F.contact(0.113, 317, rng, 0.57))
        return y
    if name == "brake":
        x = t(1.03)
        squeal = F.oscillator(F.contour(x, 1372, 1222, 855, 774) + 32 * np.sin(74 * x))
        y = 0.52 * F.band(x, rng, 320, 1550) + 0.16 * F.band(x, rng, 1800, 4930)
        y += 0.5 * squeal * F.taper(x, 0.101, 0.54)
        y *= F.taper(x, 0.017, 0.37)
        F.layer(y, 0.728, F.contact(0.138, 109, rng, 0.52))
        return y
    if name == "slide":
        x = t(0.67)
        return (
            (F.band(x, rng, 288, 1230) + 0.23 * F.band(x, rng, 3200, 4800))
            * (0.77 + 0.23 * np.sin(73 * x))
            * F.taper(x, 0.027, 0.25)
        )
    if name == "thump":
        x = t(0.333)
        return F.oscillator(83 + 106 * np.exp(-36 * x)) * np.exp(
            -12 * x
        ) + 0.81 * F.contact(len(x) / SR, 182, rng, 0.82)
    if name in ("shadow", "reveal", "hush", "wind"):
        x = t({"shadow": 1.06, "reveal": 1.21, "hush": 0.55, "wind": 1.48}[name])
        u = x / x[-1]
        opening = name in ("reveal", "wind")
        z = u if opening else 1 - u
        y = F.band(x, rng, 105, 470) * (1 - z) + 0.52 * F.band(x, rng, 810, 3350) * z
        if name in ("shadow", "reveal"):
            y += 0.51 * F.oscillator(0.25 * hz * (1 + 0.496 * z))
        if name == "wind":
            y *= 0.67 + 0.17 * np.sin(13 * x) + 0.13 * np.cos(7 * x)
        return y * F.taper(x, 0.046, 0.29)
    if name == "swish":
        return F.sweep(
            min(duration, 0.224 if brisk else 0.289), rng, 321, 2360 + 840 * energy
        )
    raise ValueError("Unknown sound " + str(name))


def _bed(rows, n):
    # Build continuous environments over material runs, not one loop per shot.
    y = np.zeros((n, 2), np.float32)
    cues = []
    for row in rows:
        mat = row["material"]
        location = row.get("place", mat)
        if location in ("crater", "reef") or location in color21.SETS:
            continue
        if (
            cues
            and cues[-1]["end"] == row["start"]
            and cues[-1]["material"] == mat
            and cues[-1]["place"] == location
        ):
            cues[-1]["end"] = row["end"]
        else:
            cues.append(
                dict(material=mat, place=location, start=row["start"], end=row["end"])
            )
    for i, ev in enumerate(cues):
        mat = ev["material"]
        rng = np.random.default_rng(_seed("bed", mat, i))
        a = max(0, round((ev["start"] - 0.20) * SR))
        b = min(n, round((ev["end"] + 0.20) * SR))
        x = np.arange(b - a) / SR
        for ch in (0, 1):
            if mat == "rail":
                y0 = 0.6 * F.band(x, rng, 62, 270) + 0.32 * F.band(x, rng, 622, 1510)
                y0 *= 0.88 + 0.12 * np.sin(tau * 3.72 * x)
                y0 += 0.44 * np.sin(tau * 103 * x + 0.81 * np.cos(x))
                for brake in rows:
                    if (
                        brake["sound"] == "brake"
                        and ev["start"] <= brake["at"] < ev["end"]
                    ):
                        y0 *= 1 - 0.88 * np.clip((x + a / SR - brake["at"]) / 1.1, 0, 1)
            elif ev["place"] == "orbit":
                # Orbital diagrams carry only a soft, non-diegetic tonal bed.
                y0 = 0.34 * np.sin(tau * (146.83 + ch * 0.23) * x) + 0.16 * np.sin(
                    tau * 220 * x + 0.9 * ch
                )
            elif mat == "air":
                y0 = F.band(x, rng, 142, 540) + 0.28 * F.band(x, rng, 1900, 4100)
                y0 *= 0.53 + 0.25 * np.sin(1.87 * x) + 0.15 * np.cos(3.126 * x + ch)
            else:
                y0 = 0.66 * F.band(x, rng, 268, 963) + 0.22 * F.band(x, rng, 1336, 2113)
                for p in np.arange(0.7, x[-1], 1.28):
                    F.layer(y0, p, 1.68 * F.rustle(F.time(0.314), rng))
            y[a:b, ch] += y0 * F.taper(x, 0.4, 0.4) * 0.009
        ev.update(
            bus="ambience",
            timestamp=a / SR,
            duration=(b - a) / SR,
            fade_in=0.4,
            fade_out=0.4,
            asset_id="location_" + ev["place"],
            license="original",
        )
    return y, cues


def build(plan, fmt=None):
    if plan.get("quiet33"):
        import quiet33

        return quiet33.build(plan)
    fmt = fmt or plan.get("fmt", "short")
    fps = plan["fps"]
    mood = plan["mood"]
    if mood not in PROGRESSIONS or fps <= 0 or fmt not in ("short", "long"):
        raise ValueError("Invalid mood, fps or format")
    rows = []
    for row in plan["beats"]:
        a, b = row["start_frame"], row["end_exclusive"]
        if a != (rows[-1]["end_exclusive"] if rows else 0) or b <= a:
            raise ValueError("Noncontiguous timeline")
        if not (0 <= row["hit"] <= 1 and 0 <= row["energy"] <= 1):
            raise ValueError("Invalid energy or hit")
        at = min(b - 1, a + round((b - a) * row["hit"])) / fps
        rows.append(dict(row, start=a / fps, end=b / fps, seconds=(b - a) / fps, at=at))
    if not rows:
        raise ValueError("Empty timeline")
    brisk = fmt == "short"
    arrangement = _arrange(rows, mood, brisk)
    phrases = music17.arrange(rows, arrangement, brisk)
    adaptive = plan.get("edition32") is True
    gestures = score31.arrange(rows, arrangement, phrases, brisk) if adaptive else []
    music, mcues = score13.compose(fmt, plan, arrangement)
    (score31.play if adaptive else music17.perform)(music, rows, phrases, mcues, brisk)
    n = len(music)
    ambience, beds = _bed(rows, n)
    weather_audio19.apply(rows, ambience, SR)
    beds.extend(ambient20.apply(rows, ambience, SR))
    beds.extend(ambient21.apply(rows, ambience, SR))
    effects = np.zeros_like(music)
    cues = []
    automation = np.ones(n, np.float32)
    rests = []
    for i, b in enumerate(rows):
        key = b["beat_id"]
        name = b["sound"]
        at = b["at"]
        energy = b["energy"]
        role = b["role"]
        rng = np.random.default_rng(_seed(name, key, b["material"]))
        start, stop = round(b["start"] * SR), round(b["end"] * SR)
        shape = 0.68 + 0.41 * energy
        # Interpolate between levels instead of normalizing individual shots.
        automation[start:stop] = shape
        if i:
            w = min(round(0.065 * SR), start, (stop - start) // 2)
            automation[start - w : start + w] = np.linspace(
                automation[start - w], shape, 2 * w
            )
        comic = b.get("performance", {}).get("comic")
        if comic or role in ("turn", "payoff") or name == "hush":
            left = max(b["start"], at - (0.25 if role == "turn" else 0.17))
            right = min(b["end"], at + (0.236 if name == "hush" else 0.045))
            if comic:
                left = at - comic["rest_frames"] / fps
                right = max(right, min(b["end"], at + (0.11 if brisk else 0.16)))
            if b.get("still24"):
                right = max(right, b["still24"]["stop"] / fps)
            rests.append(dict(beat_id=key, start=left, end=right))
        chord = arrangement[key][2]
        hz = 440 * 2 ** ((chord[1] + 12 - 69) / 12)
        # Allow the room tail to ring beyond this beat. The episode end is a hard bound.
        dur = max(1.6, b["seconds"] * 0.61)
        signal = _fx(name, rng, hz, energy, dur, brisk)
        lead = len(signal) // 2 if name == "swish" else 0
        sample = round(at * SR)
        j = max(0, sample - lead)
        signal = signal[max(0, lead - sample) :][: n - j]
        t = np.arange(len(signal)) / SR
        edge = (
            0.0015
            if name in ("coin", "till", "pop", "thump", "clack", "ding")
            else 0.005
        )
        signal *= F.taper(t, edge, min(0.079, t[-1] * 0.28))
        moving = name in ("train", "swish", "slide", "wind", "paper")
        direction = -1 if "left" in b.get("motion", "") else 1
        pan = direction * (
            np.linspace(-0.59, 0.59, len(t)) if moving else 0.122 * (-1) ** i
        )
        level = (0.32 + 0.28 * energy) * (1 if brisk else 0.86)
        if name in ("hush", "wind", "shadow", "chime", "glint"):
            level *= 0.72
        if name in ("brake", "slide", "swish", "shadow", "wind", "reveal"):
            level *= 0.69
        if name == "hush":
            level *= 0.24
        stereo = np.column_stack((signal * np.sqrt(1 - pan), signal * np.sqrt(1 + pan)))
        stereo *= level / np.max(abs(stereo))
        power = np.sum(stereo**2, axis=1)
        index = (
            int(np.argmax(np.convolve(power, np.ones(480), "same")))
            if lead
            else int(np.flatnonzero(power > 0.0004 * max(power))[0])
        )
        measured_frame = round((j + index) * fps / SR)
        if abs(measured_frame - round(at * fps)) > 2:
            raise ValueError("Sound attack misses beat " + key)
        effects[j : j + len(t)] += stereo
        priority = (
            1
            if role in ("turn", "payoff", "hook")
            or name in ("thump", "brake", "reveal")
            else 2
        )
        cues.append(
            dict(
                beat_id=key,
                scene_id=b["scene_id"],
                bus="SFX",
                asset_id=name,
                at=at,
                timestamp=j / SR,
                duration=len(t) / SR,
                frame=round(at * fps),
                measured_frame=measured_frame,
                priority=priority,
                gain_db=round(float(20 * np.log10(level)), 3),
                semantic_reason=b.get("action", role)
                + " / "
                + b["material"]
                + " / "
                + name,
                fade_in=edge,
                fade_out=min(0.079, t[-1] * 0.28),
                license="original",
                sync="center" if lead else "attack",
            )
        )
    details = []
    for b in rows:
        accents = b.get("accents", [])
        for j, q in enumerate(accents):
            frame = b["start_frame"] + round(
                (b["end_exclusive"] - b["start_frame"]) * q
            )
            if not b["start_frame"] <= frame < b["end_exclusive"]:
                raise ValueError("Bad contact")
            rng = np.random.default_rng(_seed(b["beat_id"], j, "contact"))
            hz = [260, 328, 390, 520][j % 4] * (2 if b["sound"] == "coin" else 1)
            y = F.contact(0.17, hz, rng, 0.21)
            idx = frame * 1600
            y = y[: n - idx]
            effects[idx : idx + len(y)] += y[:, None] * np.array([0.089, 0.119])
            details.append(
                dict(
                    beat_id=b["beat_id"],
                    frame=frame,
                    hz=hz,
                    at=frame / fps,
                    bus="contact",
                )
            )
    if adaptive:
        score31.perform(gestures, music, effects)
    cuts = music17.transitions(rows, effects, brisk)
    contrast = music17.carve(music, effects)
    for r in rests:
        a, b = round(r["start"] * SR), round(r["end"] * SR)
        left = max(0, a - round(0.048 * SR))
        right = min(n, b + round(0.113 * SR))
        music[left:a] *= np.linspace(1, 0, a - left)[:, None]
        music[a:b] = 0
        music[b:right] *= np.linspace(0, 1, right - b)[:, None]
    for row in rows:
        hold = row.get("still24")
        if hold and np.any(
            music[round(hold["start"] * SR / fps) : round(hold["stop"] * SR / fps)]
        ):
            raise ValueError("Music leaked into freeze")
    # A tight secondary reflection behind the direct sound. Preserve dry attacks.
    for dt, g in ((0.023, 0.081), (0.067, 0.053), (0.113, 0.036)):
        h = round(dt * SR)
        effects[h:] += g * effects[:-h, ::-1]
    speech_samples = speech18.room(music, rows, SR)
    combined = score13.combine(music * automation[:, None], effects, cues) + ambience
    combined[-min(n, 4800) :] *= np.linspace(1, 0, min(n, 4800))[:, None]
    if not np.isfinite(combined).all():
        raise ValueError("Nonfinite premix")
    peak = float(np.max(abs(combined)))
    trim = min(1, 0.88 / max(peak, 1e-9))
    combined *= trim
    return combined.astype(np.float32, copy=False), dict(
        duration=n / SR,
        sample_rate=SR,
        channels=2,
        fps=fps,
        fmt=fmt,
        status="HOLD",
        voice=None,
        mood=mood,
        mastered=False,
        trim=trim,
        peak=float(np.max(abs(combined))),
        music=mcues,
        audio_edition=31 if adaptive else 17,
        **({"gestures31": gestures} if adaptive else {}),
        speech_duck_samples=speech_samples,
        phrases=phrases,
        transitions=cuts,
        contrast=contrast,
        rests=rests,
        events=cues,
        contacts=details,
        sfx=cues,
        ambience=beds,
        provenance="Original procedural instruments and effects. No speech or imported recordings.",
    )
