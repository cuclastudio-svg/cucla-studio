"""Cross-check sound14.build(plan) against the approved picture clock."""

import numpy as np


def check(plan, music, events):
    """music is the stereo premix, events is the complete sound14 report.

    sound14 checks the isolated music stem for silence before mixing. Here
    a freeze must still carry the room tone or Foley in the combined signal.
    """
    errors = []
    fps, sr = plan["fps"], 48000
    if fps != 30 or any(
        events.get(k) != v
        for k, v in dict(
            fps=fps,
            sample_rate=sr,
            channels=2,
            fmt=plan["fmt"],
            mood=plan["mood"],
            duration=plan["frames"] / fps,
        ).items()
    ):
        errors.append("audio clock or format mismatch")
    if (
        events.get("voice") is not None
        or events.get("mastered") is not False
        or events.get("status") != "HOLD"
    ):
        errors.append("expected unvoiced HOLD premix")
    n = round(plan["frames"] * sr / fps)
    if np.shape(music) != (n, 2) or not n:
        errors.append("premix length or channels")
    else:
        peak = float(np.max(np.abs(music)))
        if not 0 < peak <= 0.88001 or not np.isclose(peak, events.get("peak", -1)):
            errors.append("premix peak or invalid samples")

    beats = plan["beats"]
    for bus in ("events", "music"):
        if [r.get("beat_id") for r in events.get(bus, [])] != [
            b["beat_id"] for b in beats
        ]:
            errors.append(bus + " missing, extra or reordered cues")
    if events.get("events") != events.get("sfx"):
        errors.append("SFX records disagree")
    expected_contacts = []
    expected_cuts = []
    for i, b in enumerate(beats):
        key, hit = b["beat_id"], b["hit_frame"]
        first, last = b["start_frame"], b["end_exclusive"]
        if i < len(events.get("events", [])):
            fx = events["events"][i]
            if (
                fx.get("asset_id") != b["sound"]
                or fx.get("scene_id") != b["scene_id"]
                or fx.get("frame") != hit
                or fx.get("at") != hit / fps
                or not abs(fx.get("measured_frame", -99) - hit) <= 2
            ):
                errors.append(key + " SFX attack or action mismatch")
        if i < len(events.get("music", [])):
            cue = events["music"][i]
            if (
                cue.get("scene") != b["scene_id"]
                or cue.get("start") != first / fps
                or cue.get("end") != last / fps
                or not cue.get("notes")
            ):
                errors.append(key + " music cue does not cover scene")
        for q in b.get("accents", []):
            expected_contacts.append((key, first + round((last - first) * q)))
        kind = b["transition"]
        if i and kind in ("whip", "dive", "settle"):
            # V17 leaves a clean gap on either side of a transition sweep.
            span = {"whip": 0.21, "dive": 0.31, "settle": 0.25}[kind] * (
                1 if plan["fmt"] == "short" else 1.24
            )
            gap = min(
                hit / fps - first / fps, first / fps - beats[i - 1]["hit_frame"] / fps
            )
            if gap >= span / 2 + 0.055:
                expected_cuts.append((key, first, kind))
        hold = b.get("still24")
        if hold:
            start, stop = hold["start"] / fps, hold["stop"] / fps
            if not any(
                r.get("beat_id") == key
                and r.get("start", float("inf")) <= start
                and r.get("end", -1) >= stop
                for r in events.get("rests", [])
            ):
                errors.append(key + " freeze missing music rest")
            if not np.any(music[round(start * sr) : round(stop * sr)]):
                errors.append(key + " freeze lost ambience and effects")
            if any(
                p.get("beat_id") == key and p.get("start", -1) < stop
                for p in events.get("phrases", [])
            ):
                errors.append(key + " musical answer before freeze ends")
    if [
        (r.get("beat_id"), r.get("frame")) for r in events.get("contacts", [])
    ] != expected_contacts:
        errors.append("Foley contacts differ from action accents")
    if [
        (r.get("beat_id"), r.get("frame"), r.get("kind"))
        for r in events.get("transitions", [])
    ] != expected_cuts:
        errors.append("sound transitions differ from picture cuts")
    return errors
