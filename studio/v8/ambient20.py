"""Continuous crater and reef Foley on the location bus. No sample assets."""

import numpy as np

if __package__:
    from .weather_audio19 import _band, _wander
else:
    from weather_audio19 import _band, _wander


def _grains(audio, sr, rng, level, reef):
    """A stream of asymmetric bubbles or tightly damped crackles."""
    i = 0
    while True:
        i += max(1, round(rng.exponential(sr / (11 if reef else 32))))
        if i >= len(audio):
            break
        if rng.random() > 0.12 + 0.88 * level[i]:
            continue
        duration = rng.uniform(0.041, 0.156) if reef else rng.uniform(0.009, 0.076)
        n = min(len(audio) - i, round(duration * sr))
        if n < 4:
            continue
        t = np.arange(n) / sr
        u = t / duration
        if reef:
            # A small rising pitch chirp and the initial splash.
            hz = min(sr * 0.22, rng.uniform(310, 1530))
            a = 2 * np.pi * hz * t * (1 + 0.30 * u)
            y = (np.sin(a) + 0.25 * np.sin(2.07 * a)) * np.exp(-5.2 * u)
            y += 0.14 * rng.standard_normal(n) * np.exp(-26 * u)
            y *= np.minimum(1, t / 0.0035) * rng.uniform(0.017, 0.048)
        else:
            dry = _band(rng, n, sr, 1100, 6900)
            stone = np.sin(2 * np.pi * rng.uniform(313, 954) * t)
            y = (0.56 * dry + 0.54 * stone) * np.exp(-6.4 * u)
            y *= np.minimum(1, t / 0.0009) * rng.uniform(0.017, 0.044)
        y *= np.minimum(1, (t[-1] - t) / 0.004)
        pan = rng.uniform(-0.84, 0.84)
        audio[i : i + n] += y[:, None] * np.sqrt([1 - pan, 1 + pan])


def _run(place, rows, ambience, sr, offset):
    """Share one evolving sound field across contiguous shots at this place."""
    n = len(ambience)
    if n < 3:
        return
    level = np.zeros(n, dtype=np.float32)
    for a, b, initial, target in rows:
        u = np.linspace(0, 1, b - a, dtype=np.float32)
        level[a - offset : b - offset] = initial + (target - initial) * u * u * (
            3 - 2 * u
        )
    if not level.any():
        return
    reef = place == "reef"
    rng = np.random.default_rng([20021 if reef else 20022, offset])
    sound = np.zeros((n, 2), dtype=np.float32)
    # Keep the deep component centered for mono playback on a phone.
    if reef:
        current = _band(rng, n, sr, 95, 372) * (
            0.007 + 0.0029 * _wander(rng, n, sr, 1.3)
        )
        for ch in (0, 1):
            foam = _band(rng, n, sr, 430, 1410)
            sound[:, ch] = current + foam * (
                0.0048 + 0.0022 * _wander(rng, n, sr, 0.37)
            )
    else:
        tremor = _band(rng, n, sr, 43, 128) * (
            0.009 + 0.0035 * _wander(rng, n, sr, 0.48)
        )
        body = _band(rng, n, sr, 145, 390) * (
            0.0046 + 0.0012 * _wander(rng, n, sr, 0.19)
        )
        for ch in (0, 1):
            hiss = _band(rng, n, sr, 630, 3900)
            sound[:, ch] = tremor + body + hiss * level * 0.0039
    _grains(sound, sr, rng, level, reef)
    # Fade only at location boundaries. Never reset the sound on a camera cut.
    edge = min(n // 2, round(0.066 * sr))
    if edge:
        ramp = np.sin(np.linspace(0, np.pi / 2, edge)) ** 2
        level[:edge] *= ramp
        level[-edge:] *= ramp[::-1]
    ambience += sound * level[:, None]


def apply(rows, ambience, sr):
    """Add procedural beds in place. All times in seconds, levels in [0, 1]."""
    runs = []
    cues = []
    for row in rows:
        place = row.get("place")
        if place not in ("crater", "reef"):
            continue
        a, b = (round(row[k] * sr) for k in ("start", "end"))
        initial, target = float(row["level_from"]), float(row["level"])
        if not (0 <= a < b <= len(ambience) and 0 <= initial <= 1 and 0 <= target <= 1):
            raise ValueError("Invalid location sound interval or strength")
        if not runs or runs[-1][0] != place or runs[-1][1][-1][1] != a:
            runs.append((place, []))
        runs[-1][1].append((a, b, initial, target))
        cues.append(
            dict(
                asset_id=place + "_bed",
                place=place,
                bus="ambience",
                timestamp=a / sr,
                duration=(b - a) / sr,
                beat_id=row.get("beat_id"),
                level_from=initial,
                level=target,
                license="original",
            )
        )
    for place, group in runs:
        a, b = group[0][0], group[-1][1]
        _run(place, group, ambience[a:b], sr, a)
    return cues
