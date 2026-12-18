"""Local adapter of the seven-role contract; no publication approval."""

import hashlib, json, itertools

ROLES = ("story", "visual", "anti_repeat", "motion", "music", "sfx", "layout")


def digest(p):
    return hashlib.sha256(
        json.dumps(
            p,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        ).encode()
    ).hexdigest()


def chief(p, evidence=None):
    r = {k: {"status": "PLAN_PASS", "findings": []} for k in ROLES}
    shots = p["shots"]
    seen = set()
    prev = 0

    def fail(role, s, code):
        r[role]["status"] = "REVISE"
        r[role]["findings"].append(dict(role=role, shot=s, code=code))

    for i, s in enumerate(shots):
        sid = s["id"]
        dur = s["end"] - s["start"]
        v = s["visual"]
        m = s["motion"]
        if s["start"] != prev or dur <= 0:
            fail("story", sid, "GAP_OR_DURATION")
        prev = s["end"]
        if (
            not s["narration"]
            or (s["purpose"] == "explain" and not s["claim_refs"])
            or any(x not in p["sources"] for x in s["claim_refs"])
        ):
            fail("story", sid, "CLAIM")
        if v.get("nested_background"):
            fail("visual", sid, "NESTED_BG")
        for fmt, boxes in v["boxes"].items():
            for key, b in boxes.items():
                if not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
                    fail("visual", sid, "BOUNDS")
            for (n, a), (k, b) in itertools.combinations(boxes.items(), 2):
                if (
                    max(a[0], b[0]) < min(a[2], b[2])
                    and max(a[1], b[1]) < min(a[3], b[3])
                    and sorted([n, k])
                    not in [sorted(x) for x in v.get("intentional_contacts", [])]
                ):
                    fail("visual", sid, "OVERLAP")
        sig = tuple(v[k] for k in ("world", "subject", "framing", "layout", "template"))
        if sig in seen and not s.get("repeat_justification"):
            fail("anti_repeat", sid, "REUSED_COMPOSITION")
        seen.add(sig)
        if (
            i >= 2
            and len({x["visual"]["framing"] for x in shots[i - 2 : i + 1]}) == 1
            and not s.get("repeat_justification")
        ):
            fail("anti_repeat", sid, "FRAMING_RUN")
        if (
            m.get("forced_loop")
            or m["mode"] == "action"
            and (
                m["keys"] != sorted(set(m["keys"]))
                or len(m["keys"]) < 3
                or m["keys"][-1] > dur
                or not m["settle"]
                or m["curve"] not in ("smoothstep", "bezier", "physics")
            )
        ):
            fail("motion", sid, "CURVE")
        if v["mascot"] == "none" and m.get("actor_action"):
            fail("motion", sid, "ACTOR_ABSENT")
        for c in s["sfx"]:
            if (
                not 0 <= c["at"] < dur
                or c["duration"] <= 0
                or c["at"] + c["duration"] > dur
                or abs(c["at"] - s["events"][c["event"]]) > 2 / 30
                or c["license"] not in ("original", "CC0", "licensed")
            ):
                fail("sfx", sid, "SFX_SYNC")
    if (
        not p["sources"]
        or not p["assumptions"]
        or shots[0]["purpose"] != "hook"
        or not 0
        <= shots[0].get("hook_event_at", shots[0]["end"])
        <= min(3.5, shots[0]["end"])
        or shots[-1]["purpose"] not in ("conclusion", "resolution")
        or not 60 <= prev <= 90
    ):
        fail("story", "episode", "STRUCTURE")
    a = p["audio"]
    t = 0
    if (
        a["target_lufs"] != -15
        or a["true_peak_max"] > -1.5
        or not a["separate_stems"]
        or a["narration"]
        and not a["ducking"]
    ):
        fail("music", "episode", "MIX_TARGET")
    for seg in a["music"]:
        if (
            seg["start"] != t
            or seg["end"] <= t
            or seg["end"] > prev
            or seg["kind"] == "music"
            and seg["license"] not in ("original", "CC0", "licensed")
        ):
            fail("music", "episode", "MUSIC_TIME")
        t = seg["end"]
    if t != prev:
        fail("music", "episode", "MUSIC_END")
    issues = [f for rr in r.values() for f in rr["findings"]]
    h = digest(p)
    ev = evidence or {}
    missing = []
    if not issues:
        if ev.get("plan_sha256") != h:
            missing.append("Evidence not bound to plan")
        if not __import__("re").fullmatch("[a-f0-9]{64}", ev.get("video_sha256", "")):
            missing.append("Video hash")
        if ev.get("decode_ok") != True:
            missing.append("Full decode")
        if ev.get("brand_ok") != True:
            missing.append("Brand QA")
        if ev.get("layout_ok") != True:
            missing.append("Layout QA")
        for role in ROLES:
            review = ev.get("reviews", {}).get(role, {})
            if (
                review.get("plan_sha256") != h
                or review.get("status") != "PASS"
                or review.get("video_sha256") != ev.get("video_sha256")
                or not review.get("reviewer")
                or not review.get("notes")
            ):
                missing.append(role + " actual review")
        if (
            not a["narration"]
            or not ev.get("elio_verified")
            or not ev.get("alignment_verified")
        ):
            missing.append("Elio / alignment")
        if not ev.get("audio_ok"):
            missing.append("Audio QA")
    return dict(
        status="REVISE" if issues else "HOLD" if missing else "READY_FOR_CHIEF_REVIEW",
        plan_sha256=h,
        directors=r,
        revision_queue=issues,
        missing_evidence=missing,
        publish=False,
    )
