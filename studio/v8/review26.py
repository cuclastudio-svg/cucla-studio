"""Cross-department review for a single compiled plan. Never grants release."""

import hashlib, json
from pathlib import Path
import cinema24, speech18, presence15


def stamp(plan):
    return hashlib.sha256(
        json.dumps(plan, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def preflight(plan):
    issues = []
    beats = plan["beats"]
    if (
        plan["status"] != "HOLD"
        or plan["publish"] is not False
        or plan["voice"] is not None
        or plan["fps"] != 30
    ):
        issues.append("offline policy")
    linked = plan["evidence25"]["status"] == "linked"
    if linked != ("science" in plan):
        issues.append("science coverage")
    for i, b in enumerate(beats):
        k = b["beat_id"]
        start, end, hit = b["start_frame"], b["end_exclusive"], b["hit_frame"]
        following = beats[i + 1] if i + 1 < len(beats) else None
        if (
            (not i and start != 0)
            or end != (following["start_frame"] if following else plan["frames"])
            or b["exit"] != (following["transition"] if following else "end")
        ):
            issues.append(k + " cut continuity")
        perf = b["performance"]
        if (
            not start <= hit < end
            or perf["hit"] != (hit - start) / (end - start)
            or perf["duration"] != (end - start) / 30
            or perf["fmt"] != plan["fmt"]
        ):
            issues.append(k + " action clock")
        d = b["delivery"]
        if d["clock"] == "word":
            j = d["focus_word"]
            if (
                type(j) != int
                or not 0 <= j < len(d["intervals"])
                or hit != min(end - 1, round(30 * d["intervals"][j][0]))
            ):
                issues.append(k + " word clock")
        if linked:
            entry = plan["evidence25"]["ledger"].get(k, {})
            if (
                not entry
                or any(entry.get(a) != v for a, v in b["claim"].items())
                or (
                    b["act"] == "conclusion"
                    and not b.get("epilogue")
                    and not entry.get("evidence")
                )
            ):
                issues.append(k + " evidence")
        if "trial" in b:
            expected = plan["evidence25"]["experiment"]["settings"][b["trial"]]
            if (
                b.get("pendulum25") != expected
                or b["motion"] != "hold"
                or b["transition"] not in ("cut", "open")
                or b["exit"] not in ("cut", "end")
            ):
                issues.append(k + " measurement camera or model")
        cue = b.get("still24")
        if cue:
            n = 25 if b.get("commute33") or b.get("geo38") or b.get("set") else (8 if plan["fmt"] == "short" else 11)
            if (
                perf.get("move22")
                or not hit < cue["start"] < cue["stop"]
                or cue["stop"] - cue["start"] != n
                or cue["catchup"] != cue["stop"] + 2 * n
                or not cinema24.clear_window(b, cue["start"], cue["catchup"])
            ):
                issues.append(k + " freeze collision")
    if issues:
        raise ValueError("V26 " + ", ".join(issues))
    return stamp(plan)


def voice(plan, folder):
    folder = Path(folder)
    m = json.loads((folder / "voice_manifest.json").read_bytes())
    if (
        m["script_sha256"] != speech18.fingerprint(plan["beats"])
        or m["picture_frames"] != plan["frames"]
        or m["request_attempts"] != 0
        or m["aligned"] is not False
        or m["publish"] is not False
        or m["status"] != "HOLD"
    ):
        raise ValueError("V26 offline voice mismatch")
    for name in ("transcript.txt", "expression_map.json", "display.json", "style.txt"):
        if (
            hashlib.sha256((folder / name).read_bytes()).hexdigest()
            != m["files_sha256"][name]
        ):
            raise ValueError("V26 changed " + name)
    notes = json.loads((folder / "expression_map.json").read_bytes())["beats"]
    copy = json.loads((folder / "display.json").read_bytes())
    for b, n, c in zip(plan["beats"], notes, copy, strict=True):
        if any(
            b[key] != n[key]
            for key in (
                "beat_id",
                "start_frame",
                "end_exclusive",
                "hit_frame",
                "delivery",
            )
        ) or any(b[key] != c[key] for key in ("beat_id", "caption", "copy")):
            raise ValueError("V26 stale voice map " + b["beat_id"])
    return stamp(plan)


def finish(plan, rows, audio_id, voice_id):
    token = preflight(plan)
    if audio_id != token or voice_id != token:
        raise ValueError("V26 stale audio or voice")
    total = presence15.validate(plan, rows)
    for b, r in zip(plan["beats"], rows, strict=True):
        cue = b.get("still24")
        expected = cue["stop"] - cue["start"] if cue else 0
        if (
            r.get("plan26") != token
            or r.get("held_frames") != expected
            or not b["start_frame"] <= r["most_covered_frame"] < b["end_exclusive"]
        ):
            raise ValueError("V26 stale picture or hold " + b["beat_id"])
    return dict(
        version=26,
        plan_sha256=token,
        frames=total,
        format=plan["fmt"],
        evidence=plan["evidence25"]["status"],
        voice="offline",
        status="HOLD",
        publish=False,
        held_frames=sum(r["held_frames"] for r in rows),
        beats=len(rows),
    )
