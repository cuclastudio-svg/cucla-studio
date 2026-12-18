"""Original, deterministic weather layers for the stereo location bus.

Targets are reached at beat ends. A shared continuous clock carries the storm
across edits, with wet-surface drips independent of falling rain.
"""

from math import tau

import numpy as np
from scipy.signal import butter, sosfilt


def _band(rng, n, sr, lo, hi):
    hi = min(hi, 0.46 * sr)
    sos = butter(2, (min(lo, 0.72 * hi), hi), btype="bandpass", fs=sr, output="sos")
    y = sosfilt(sos, rng.standard_normal(n, dtype=np.float32))
    return (y / max(1e-8, np.sqrt(np.mean(y * y)))).astype(np.float32)


def _wander(rng, n, sr, step):
    # Random gusts with a new endpoint at each interval, never a tiled loop.
    span = max(2, round(step * sr))
    knots = np.arange(0, n + span, span)
    return np.interp(np.arange(n), knots, rng.uniform(-1, 1, len(knots))).astype(
        np.float32
    )


def _drops(y, sr, rng, rain, wet):
    # Thinned Poisson arrivals. Nearby rain is denser and brighter; residual
    # water means fewer, larger droplets splashing from eaves into puddles.
    n = len(y)
    p = 0
    while True:
        p += max(1, round(rng.exponential(sr / 69)))
        if p >= n:
            return
        r, w = float(rain[p]), float(wet[p])
        density = 55 * r**1.5
        drip = (1 - r) * 5.6 * w
        pick = rng.uniform(0, 69)
        if pick >= density + drip:
            continue
        residual = pick >= density
        d = rng.uniform(0.047, 0.117) if residual else rng.uniform(0.012, 0.047)
        count = min(n - p, round(sr * d))
        if count < 3:
            continue
        x = np.arange(count) / sr
        hz = min(
            sr * 0.21, rng.uniform(440, 1020) if residual else rng.uniform(870, 2730)
        )
        bubble = np.sin(tau * hz * x * (1 + 0.23 * x / d))
        grit = rng.standard_normal(count) * np.exp(-14 * x / d)
        s = bubble * np.exp(-5 * x / d) * (0.86 if residual else 0.45) + 0.33 * grit
        s *= np.minimum(1, x / 0.001) * np.minimum(1, (x[-1] - x) / 0.004)
        s *= rng.uniform(0.029, 0.063) * (w if residual else 0.52 + 0.48 * r)
        pan = rng.uniform(-0.89, 0.89)
        y[p : p + count] += s[:, None] * np.sqrt([1 - pan, 1 + pan])


def _render(rows, ambience, sr, offset, seed):
    n = len(ambience)
    if n < 3:
        return
    rng = np.random.default_rng(seed)
    targets = np.zeros((3, n), dtype=np.float32)
    previous = np.zeros(3)
    for row in rows:
        exp = row["experience"]
        mode = exp["weather"]
        intensity, wet = float(exp.get("intensity", 0)), float(exp.get("wetness", 0))
        if (
            mode not in ("rain", "clear", "heat")
            or not 0 <= intensity <= 1
            or not 0 <= wet <= 1
        ):
            raise ValueError("Invalid weather target")
        end = np.array(
            [
                intensity if mode == "rain" else 0,
                intensity if mode == "heat" else 0,
                wet,
            ]
        )
        a, b = (round(row[k] * sr) - offset for k in ("start", "end"))
        if not 0 <= a < b <= n:
            raise ValueError("Weather beat outside ambience")
        u = np.linspace(0, 1, b - a, dtype=np.float32)
        smooth = u * u * (3 - 2 * u)
        # Match story19.sample: weather changes over 22% of a shot, while
        # accumulated surface water continues changing throughout the shot.
        v = np.minimum(u / 0.22, 1)
        onset = v * v * (3 - 2 * v)
        for bus, last, value, curve in zip(
            targets, previous, end, (onset, onset, smooth)
        ):
            bus[a:b] = last + (value - last) * curve
        previous = end
    rain, heat, wet = targets
    y = np.zeros((n, 2), dtype=np.float32)
    if np.any(rain):
        gust = 1 + 0.21 * _wander(rng, n, sr, 0.85) + 0.09 * _wander(rng, n, sr, 0.19)
        wash = _band(rng, n, sr, 280, 1670)
        # Distant rolling thunder only under the strongest precipitation.
        rumble = _band(rng, n, sr, 44, 126) * np.clip((rain - 0.57) / 0.43, 0, 1) ** 2
        rumble *= 0.009 * (1 + 0.64 * _wander(rng, n, sr, 0.55))
        for ch in (0, 1):
            near = _band(rng, n, sr, 1840, 8380)
            near *= 0.005 * (0.86 + 0.14 * _wander(rng, n, sr, 0.089))
            gusts = _band(rng, n, sr, 120, 695)
            y[:, ch] += rain * gust * (0.006 * wash + 0.006 * gusts + near) + rumble
    if np.any(heat):
        # Distant insect choruses. Independent drifting rates avoid a locked
        # pulse; their quiet high band leaves room for speech.
        shimmer = _band(rng, n, sr, 3720, 4890)
        for ch in (0, 1):
            phase = (
                tau
                * np.cumsum(43 + 3 * ch + 5 * _wander(rng, n, sr, 0.31), dtype=float)
                / sr
            )
            wing = (0.5 + 0.5 * np.sin(phase)) ** 3
            ring = (0.56 + 0.44 * _wander(rng, n, sr, 0.63)) * wing
            y[:, ch] += heat * (
                0.0022 * _band(rng, n, sr, 400, 1140) + 0.0034 * ring * shimmer
            )
    if np.any(rain) or np.any(wet):
        _drops(y, sr, rng, rain, wet)
    edge = min(n // 2, round(0.085 * sr))
    if edge:
        fade = np.sin(np.linspace(0, tau * 0.25, edge)) ** 2
        y[:edge] *= fade[:, None]
        y[-edge:] *= fade[::-1, None]
    ambience += y


def apply(rows, ambience, sr):
    """Add weather in place and return JSON-compatible automation points."""
    groups = []
    cues = []
    for row in rows:
        state = row.get("experience")
        if not state or "weather" not in state:
            continue
        a, b = round(row["start"] * sr), round(row["end"] * sr)
        if not 0 <= a < b <= len(ambience):
            raise ValueError("Weather range")
        if not groups or round(groups[-1][-1]["end"] * sr) != a:
            groups.append([])
        groups[-1].append(row)
        cues.append(
            dict(
                beat_id=row.get("beat_id"),
                bus="ambience",
                asset_id="weather_" + state["weather"],
                timestamp=a / sr,
                duration=(b - a) / sr,
                weather=state["weather"],
                intensity=float(state.get("intensity", 0)),
                wetness=float(state.get("wetness", 0)),
                license="original",
            )
        )
    for i, group in enumerate(groups):
        start = round(group[0]["start"] * sr)
        end = round(group[-1]["end"] * sr)
        _render(group, ambience[start:end], sr, start, 19071 + i)
    return cues
