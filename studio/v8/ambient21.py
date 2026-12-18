"""Six continuous stereo location beds. All sounds are synthesized locally.
Cave lights and aurora are artistic sonifications, not field recordings.
"""

from math import tau
import numpy as np

if __package__:
    from .weather_audio19 import _band, _wander
else:
    from weather_audio19 import _band, _wander

PLACES = ("desert", "ice", "jungle", "city", "cave", "planet")


def _details(y, rng, sr, strength, place):
    """Wind-carried sand, drops on foliage, neon contacts or crystal overtones."""
    rates = {"desert": 39, "jungle": 26, "city": 3.2, "cave": 1.15}
    durations = {"desert": 0.024, "jungle": 0.092, "city": 0.047, "cave": 1.35}
    pos = 0
    while True:
        pos += max(1, round(rng.exponential(sr / rates[place])))
        if pos >= len(y):
            return
        if rng.random() > 0.23 + 0.77 * strength[pos]:
            continue
        d = durations[place] * rng.uniform(0.65, 1.26)
        n = min(round(d * sr), len(y) - pos)
        if n < 4:
            continue
        t = np.arange(n) / sr
        u = t / d
        if place == "desert":
            x = 0.018 * rng.standard_normal(n) * np.exp(-7 * u)
        elif place == "jungle":
            f = rng.uniform(315, 1070)
            x = (
                0.029
                * (np.sin(tau * f * t * (1 - 0.15 * u)) + 0.62 * rng.standard_normal(n))
                * np.exp(-6 * u)
            )
        elif place == "city":
            x = (
                0.014
                * (np.sin(tau * 1240 * t) + rng.standard_normal(n))
                * np.exp(-9 * u)
            )
        else:
            f = rng.choice((440, 659.255, 880, 1108.73)) * rng.uniform(0.996, 1.004)
            x = (
                0.022
                * (
                    np.sin(tau * f * t)
                    + 0.31 * np.sin(tau * f * 2.014 * t) * np.exp(-8 * t)
                )
                * np.exp(-4.5 * u)
            )
        x *= np.minimum(1, u * 36) * np.minimum(1, (t[-1] - t) / 0.012)
        p = rng.uniform(-0.91, 0.91)
        y[pos : pos + n] += x[:, None] * np.sqrt([1 - p, 1 + p])


def _run(place, ranges, bus, sr, offset):
    n = len(bus)
    if n < 4:
        return
    rng = np.random.default_rng([21061, PLACES.index(place), offset])
    level = np.zeros(n, np.float32)
    for a, b, start, end in ranges:
        u = np.linspace(0, 1, b - a, dtype=np.float32)
        level[a - offset : b - offset] = start + (end - start) * (u * u * (3 - 2 * u))
    if not level.any():
        return
    y = np.zeros((n, 2), np.float32)
    t = np.arange(n) / sr
    drift = _wander(rng, n, sr, 1.17)

    def band(lo, hi):
        return _band(rng, n, sr, lo, hi)

    if place == "desert":
        gust = 0.93 + 0.27 * drift + 0.19 * _wander(rng, n, sr, 0.24)
        low = 0.008 * band(78, 297) * gust
        for ch in (0, 1):
            grit = band(1550, 6340) * (0.003 + 0.0028 * level)
            y[:, ch] = low + gust * (grit + 0.005 * band(305, 930))
    elif place == "ice":
        air = 0.0067 * band(115, 463)
        whistle = (
            tau
            * np.cumsum(392 + 41 * drift + 7 * _wander(rng, n, sr, 0.24), dtype=float)
            / sr
        )
        for ch in (0, 1):
            howl = np.sin(whistle + ch * 0.49) * (0.55 + 0.41 * drift)
            powder = band(790, 3840) * (0.75 + 0.25 * _wander(rng, n, sr, 0.44))
            y[:, ch] = air + 0.0078 * howl + 0.0076 * powder
    elif place == "jungle":
        canopy = 0.006 * band(168, 797)
        for ch in (0, 1):
            rain = band(1450, 7800) * (0.0068 + 0.0019 * drift)
            leaves = band(344, 2050) * (0.0047 + 0.0024 * _wander(rng, n, sr, 0.18))
            y[:, ch] = canopy + rain + leaves
    elif place == "city":
        hum = 0.008 * np.sin(tau * 100 * t) + 0.0035 * np.sin(tau * 200 * t + 0.23)
        road = band(117, 395) * (0.0041 + 0.0019 * drift)
        for ch in (0, 1):
            buzz = band(1700, 4880) * (0.0027 + 0.002 * _wander(rng, n, sr, 0.076))
            y[:, ch] = road + hum + buzz + 0.002 * band(450, 1560)
    elif place == "cave":
        chamber = 0.006 * band(89, 297)
        for ch in (0, 1):
            y[:, ch] = chamber + 0.004 * band(411, 913)
    else:
        # Slow spectral ribbons. Slightly different upper partials across
        # channels keep the underlying pitch stationary in a mono fold-down.
        core = 0.0062 * np.sin(tau * 110 * t + 0.41 * drift)
        for ch in (0, 1):
            phase = tau * t * (164.813 + ch * 0.21) + drift
            arc = 0.62 + 0.34 * _wander(rng, n, sr, 0.94)
            y[:, ch] = (
                core
                + arc * (0.009 * np.sin(phase) + 0.0032 * np.sin(phase * 3.003))
                + 0.003 * band(396, 1600)
            )
    if place in ("desert", "jungle", "city", "cave"):
        _details(y, rng, sr, level, place)
    edge = min(n // 2, round(0.085 * sr))
    if edge:
        fade = np.sin(np.linspace(0, np.pi / 2, edge)) ** 2
        level[:edge] *= fade
        level[-edge:] *= fade[::-1]
    bus += y * level[:, None]


def apply(rows, ambience, sr):
    """Add only V21 locations in place. Keep contiguous shots on one clock."""
    runs = []
    cues = []
    for row in rows:
        place = row.get("place")
        if place not in PLACES:
            continue
        a, b = (round(row[k] * sr) for k in ("start", "end"))
        start, end = float(row["level_from"]), float(row["level"])
        if not (0 <= a < b <= len(ambience) and 0 <= start <= 1 and 0 <= end <= 1):
            raise ValueError("Invalid location sound interval or strength")
        if not runs or runs[-1][0] != place or runs[-1][1][-1][1] != a:
            runs.append((place, []))
        runs[-1][1].append((a, b, start, end))
        cues.append(
            dict(
                asset_id=place + "_bed",
                place=place,
                bus="ambience",
                timestamp=a / sr,
                duration=(b - a) / sr,
                beat_id=row.get("beat_id"),
                level_from=start,
                level=end,
                license="original",
            )
        )
    for place, ranges in runs:
        a, b = ranges[0][0], ranges[-1][1]
        _run(place, ranges, ambience[a:b], sr, a)
    return cues
