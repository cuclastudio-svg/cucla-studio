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
    if plan.get("library_schema")==1 and plan.get("quiet33"):
        if events.get("audio_edition")!=34:
            errors.append("adaptive score was bypassed")
        for b,fx in zip(beats,events.get("events",[])):
            if fx.get("rendered")!=b.get("audio_selected"):
                errors.append(b["beat_id"]+" planned accent not rendered")
        comic=events.get("comic_cues",[])
        if [c.get("beat_id") for c in comic]!=[b["beat_id"] for b in beats if b.get("humor")]:
            errors.append("missing or extra humor cue")
        for c in comic:
            if not 0<=c.get("music_rms_after",-1)<c.get("music_rms_before",-1):
                errors.append(c["beat_id"]+" comic music dip not measured")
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


def balance_report(plan, voice, bed):
    """Measure actual pre-master stems, not subjective intelligibility."""
    n=plan["frames"]*1600
    if voice.shape!=(n,1) or bed.shape!=(n,2) or not np.isfinite(voice).all() or not np.isfinite(bed).all():
        raise ValueError("HOLD mix: invalid stem lengths or samples")
    rows=[]
    def rms(x):
        return float(np.sqrt(np.mean(x*x)))
    for b in plan["beats"]:
        a,z=b["start_frame"]*1600,b["end_exclusive"]*1600
        # 20ms windows. Only measure windows containing meaningful voice;
        # silence or deliberate pauses must not count as masked speech.
        v=voice[a:z,0]
        bg=bed[a:z]
        k=len(v)//960
        vs=v[:k*960].reshape(k,960)
        bs=bg[:k*960].reshape(k,960,2)
        vr=np.sqrt(np.mean(vs*vs,axis=1)) if k else np.array([])
        br=np.sqrt(np.mean(bs*bs,axis=(1,2))) if k else np.array([])
        active=vr>=max(.006, float(vr.max())*.15) if k else np.array([],dtype=bool)
        ratio=20*np.log10(np.maximum(vr[active],1e-8)/np.maximum(br[active],1e-8))
        rows.append({"beat_id":b["beat_id"],"start_seconds":a/48000,"end_seconds":z/48000,
                     "speech_windows":int(active.sum()),"voice_rms":round(rms(v),6),"bed_rms":round(rms(bg),6),
                     "median_voice_over_bed_db":round(float(np.median(ratio)),2) if len(ratio) else None,
                     "windows_below_6db":int((ratio<6).sum()),
                     "review":bool(len(ratio) and np.mean(ratio<6)>.20)})
    return {"schema":1,"status":"review_required","method":"Actual gain-adjusted pre-master voice and combined music/Foley stems; 20ms active speech windows. Heuristic masking flags, not listening or post-limiter proof.","beats":rows}
