"""Compile data into one shared clock for lens, acting, sound and offline speech."""

from pathlib import Path
import json, re
import speech18, lens28
import story19, action22
import reaction23
import cinema24, science25
import world20
from ink import mask
from narration14 import NOTES
from sound14 import PROGRESSIONS

STORIES = Path(__file__).with_name("topics14")
SETS = {"market": "market", "tram": "rail", "ridge": "air", "orbit": "air"}
SETS.update(crater="air", reef="air")
# Reusable physical capabilities of each set. The same verbs are available in
# any story. Neutral actor beats let authors introduce a new subject in JSON.
VERBS = {
    "crater": "",
    "reef": "",
    "tram": "ride cruise brake shoe drift recover tug",
    "orbit": "size distance apparent",
    "ridge": "crescent cover corona filter",
    "market": "wallet price four newprice three change value hunger",
}
COMMON = "present ponder ask discover joke craving"
SURFACE = {"tram": "handrail", "orbit": "disc", "ridge": "disc", "market": "counter"}
SURFACE.update(crater="rock", reef="sand")
for name, profile in world20.color21.PALETTE.items():
    SETS[name] = "air"
    VERBS[name] = ""
    SURFACE[name] = profile[-1]
REACTION = {
    "hook": "think",
    "setup": "idle",
    "detail": "point",
    "explain": "point",
    "turn": "shock",
    "payoff": "tug",
}
CAST = {
    "craving": "hungry",
    "crescent": "think",
    "size": "point",
    "distance": "idea",
    "apparent": "point",
    "cover": "shock",
    "corona": "idle",
    "shoe": "point",
    "filter": "point",
    "ride": "shock",
    "cruise": "idle",
    "brake": "brace",
    "drift": "brace",
    "recover": "idea",
    "wallet": "pay",
    "newprice": "shock",
    "change": "think",
    "hunger": "hungry",
    "tug": "tug",
    "present": "point",
    "ponder": "think",
    "ask": "shock",
    "discover": "idea",
    "joke": "tug",
}


def infer_action(row, role):
    """Small, explicit acting vocabulary. Never infer facts or alter the copy."""
    text = " ".join([*row["copy"], row["caption"], row["spoken"]]).casefold()
    # Use only portable poses. Scene-specific props require explicit selection.
    if role == "payoff" and any(w in text for w in ("quần", "cạp")):
        return "joke"
    if any(w in text for w in ("quên", "hết tiền", "giật mình", "úi da")):
        return "ask"
    if any(w in text for w in ("đói", "thèm", "bụng réo")):
        return "craving"
    if any(w in text for w in ("nghĩ thử", "thắc mắc", "vì sao")):
        return "ponder"
    return {
        "setup": "present",
        "hook": "ask",
        "detail": "present",
        "explain": "ponder",
        "turn": "discover",
        "payoff": "joke",
    }.get(role)


def normalize_hit(beat, default):
    """Keep editorial retention labels separate from the renderer's hit fraction."""
    import script_lint

    hit = beat.get("hit", default)
    if isinstance(hit, str):
        if hit not in script_lint.HITS | {"explain"}:
            raise ValueError("Unknown narrative hit: " + hit)
        beat["narrative_hit"] = hit
        hit = 0.56 if beat.get("move") in action22.MOVES else default
    beat["hit"] = hit
    return hit


def direct(data, fmt="short"):
    evidence = science25.review(data)
    if "story" in data:
        data = story19.compile_story(data)
    if fmt not in ("short", "long"):
        raise ValueError("Unsupported format")
    if (
        not re.fullmatch("[a-z][a-z0-9_]{0,55}", data["slug"])
        or data["mood"] not in PROGRESSIONS
    ):
        raise ValueError("Unknown project or mood")
    if not data["sources"] or not data["beats"]:
        raise ValueError("Missing source or action list")
    prev = None
    scene = 0
    cursor = 0
    beats = []
    for i, b in enumerate(data["beats"]):
        b = dict(b)
        r = b["role"]
        b["inferred_action"] = "action" not in b
        if "action" not in b:
            b["action"] = infer_action(b, r)
        p, verb = b["place"], b["action"]
        if p not in SETS or r not in NOTES:
            raise ValueError("Unknown setting or role")
        # Defaults are intentionally semantic. The author may displace a hit
        # or request an exact sound when the physical object matters.
        idx = list(NOTES).index(r)
        b.setdefault("energy", (0.82, 0.46, 0.94, 0.61, 0.4, 0.78)[idx])
        normalize_hit(b, (0.18, 0.31, 0.29, 0.34, 0.42, 0.41)[idx])
        b.setdefault(
            "sound",
            {
                "rail": ["train", "clack", "brake", "slide", "ding", "fabric"],
                "market": ["paper", "bell", "till", "pop", "coin", "fabric"],
                "air": ["wind", "glint", "shadow", "swish", "chime", "reveal"],
            }[SETS[p]][idx],
        )
        e = b["energy"]
        if (
            p not in SETS
            or r not in NOTES
            or verb not in (VERBS[p] + " " + COMMON).split()
        ):
            raise ValueError("Unsupported scene or action: " + str((p, verb, r)))
        min_seconds = 1.4
        quick_reveal = (fmt == "short" and b.get("quick_reveal") is True
                        and b.get("narrative_hit") in ("wow", "reveal")
                        and verb == "discover" and b.get("move") not in action22.MOVES
                        and len(b["spoken"].split()) <= 5)
        if quick_reveal:
            min_seconds = 1.25
        max_seconds = 10 if data.get("format") == "longform" else (11 if (data.get("geo38") and i == 19) or ((data.get("set") or data.get("thoi41")) and i == len(data["beats"]) - 1) else 8)
        # The news/social shot contains an internal cut; the final punchline
        # is deliberately short. These limits match the measured cached take.
        if data.get("slug") == "incursion":
            if b.get("shot") == "news":
                max_seconds = 8.9
            if b.get("shot") == "end" and i == len(data["beats"]) - 1:
                min_seconds = 1.25
        if not (0 <= e <= 1 and 0 <= b["hit"] < 1 and min_seconds <= b["seconds"] <= max_seconds):
            raise ValueError(f"Check timing/intensity at {b.get('beat_id', i + 1)}: {b['seconds']:.2f}s")
        if len(b["copy"]) != 2 or not all(
            s.strip() for s in [*b["copy"], b["caption"], b["spoken"]]
        ):
            raise ValueError("Incomplete script")
        for text in b["copy"]:
            if mask(text, 92, "black", 784)[3] < 39:
                raise ValueError("Split headline: " + text)
        if mask(b["caption"], 56, "inter", 824)[3] < 32:
            raise ValueError("Split caption")
        count = round(30 * b["seconds"])
        if len(b["spoken"].split()) > count / 30 * 5.4:
            raise ValueError(f"Reading density at {b.get('beat_id', i + 1)}: {len(b['spoken'].split())} words/{b['seconds']:.2f}s — " + b["spoken"])
        end = cursor + count
        shape = SURFACE[p]
        lens = {
            "hook": "push",
            "setup": "pull",
            "turn": "snap",
            "detail": "macro",
            "explain": "track",
            "payoff": "pull",
        }[r]
        if e < 0.45:
            lens = "hold"
        if prev and prev["motion"] == lens and lens not in ("hold", "snap"):
            lens = "drift_left"
        if not prev:
            trans = "open"
        elif p != prev["place"]:
            trans = "match" if shape == prev["shape"] else "whip"
        elif r == "turn":
            trans = "impact"
        elif r == "detail" and e > 0.5:
            trans = "dive"
        elif prev["energy"] > 0.7 and r == "explain":
            trans = "settle"
        else:
            trans = "cut"
        if not prev or prev["place"] != p or r in ["turn", "payoff"]:
            scene += 1
        beat = dict(
            b,
            beat_id=f"b{i+1:02}",
            scene_id=f"s{scene}",
            start_frame=cursor,
            end_exclusive=end,
            hit_frame=min(end - 1, cursor + round(count * b["hit"])),
            material=SETS[p],
            shape=shape,
            motion=lens,
            transition=trans,
            pose=CAST.get(verb, REACTION[r]),
        )
        if "story" in data and verb == story19.CAST[b["move"]][0]:
            beat["pose"] = story19.CAST[b["move"]][1]
        # V41: tư thế mở rộng. "pose41" trên beat thắng; story "cast41": "auto"
        # cho phép đạo diễn tự gợi ý theo lời đọc (đạo cụ, quay lưng, gag).
        import cast41

        if quick_reveal and b["seconds"] < 2:
            # A brief recognition reaction, not a compressed full-body turn.
            beat["pose"] = "idea"
        elif b.get("pose41"):
            if b["pose41"] not in cast41.POSES:
                raise ValueError(f"Unknown pose41 {b['pose41']}")
            beat["pose"] = b["pose41"]
        elif data.get("cast41") == "auto":
            hint = cast41.suggest(b.get("spoken", ""))
            if hint and (not beats or beats[-1]["pose"] != hint):
                beat["pose"] = hint
        beats.append(beat)
        prev = beat
        cursor = end
    world20.prepare(beats)
    speech18.direct(data, beats)
    brake_at = 1e6
    for j, b in enumerate(beats):
        if b["place"] != "tram" or b["action"] in ("ride", "cruise"):
            brake_at = 1e6
        if b["action"] == "brake":
            brake_at = b["hit_frame"] / 30
        duration = b["end_exclusive"] - b["start_frame"]
        b["performance"] = dict(
            hit=(b["hit_frame"] - b["start_frame"]) / duration,
            role=b["role"],
            energy=b["energy"],
            duration=duration / 30,
            fmt=fmt,
            brake_at=brake_at,
            intent=b["delivery"]["intent"],
            seed=37 * j + 13,
            previous_pose=beats[j - 1]["pose"] if j else None,
            next_pose=beats[j + 1]["pose"] if j + 1 < len(beats) else None,
        )
        if b.get("move") in action22.MOVES:
            if b["place"] not in world20.SETS:
                raise ValueError("V22 needs a V20 or V21 ground set")
            action22.prepare(b)
            if "trial" in b:
                model = evidence["experiment"]["settings"][b["trial"]]
                if (b["end_exclusive"] - b["hit_frame"] - 1) / 30 < model["period"]:
                    raise ValueError("V25 incomplete swing")
                b["pendulum25"] = model
        b["exit"] = beats[j + 1]["transition"] if j + 1 < len(beats) else "end"
    if data.get("edition32"):
        for b in beats:
            lens28.prepare(b)
    if data.get("commute33"):
        import episode33

        episode33.prepare(beats)
        if beats[5].get("road35"):
            beats[5]["performance"]["move22"] = "run"
        if any(b.get("road35") for b in beats) and fmt != "short":
            raise ValueError("Road V35 is portrait only")
    if data.get("logic41"):
        # V41: bối cảnh đúng logic (sông có bờ + đá kê, khủng long trên bùn, vách uốn từ đất).
        for b in beats:
            b["logic41"] = True
    if data.get("geo38"):
        import geo38
        geo38.prepare(beats,fmt)
    set_name = data.get("set") or ("thoi41" if data.get("thoi41") else None)
    if set_name:
        # Module bối cảnh của tập (vd thoi41): back(), scene(), shoes(), prepare().
        import importlib

        mod = importlib.import_module(set_name)
        for b in beats:
            b["set"] = set_name
        mod.prepare(beats, fmt)
        if fmt=="short" and data.get("editing_standard")=="smooth_v2":
            for b in beats:
                b["editing_standard"]="smooth_v2"
        # Tập theo luồng produce dùng bộ âm thanh V33 (quiet33) có sẵn các tiếng air/step/…
        # quiet33 không có tiếng chuyển cảnh, nên chuyển cảnh là cắt thẳng (như geo38/thoi41).
        data = dict(data, quiet33=data.get("quiet33", True))
        if data["quiet33"]:
            for i, b in enumerate(beats):
                b["transition"] = "cut" if i else "open"
                b["exit"] = "cut" if i + 1 < len(beats) else "end"
    reaction23.direct(beats, data["mood"], fmt)
    cinema24.plan(beats, fmt)
    if data.get("library_schema")==1:
        import continuity27
        continuity27.editorial(beats)
        if set_name:
            if not data.get("quiet33"):
                raise ValueError("HOLD audio: new custom sets require adaptive score")
            import quiet33
            quiet33.direct(beats)
        if set_name:
            for b in beats:
                if b.get("camera_intent") not in ("locked","push","pull","reaction") or not str(b.get("camera_reason","")).strip():
                    raise ValueError("HOLD camera: specify intent and reason at "+b["beat_id"])
            if all(b["camera_intent"]=="locked" for b in beats) and not str(data.get("locked_camera_reason","")).strip():
                raise ValueError("HOLD camera: use a meaningful camera move or explain why all scenes require lock")
    return dict(
        data,
        beats=beats,
        evidence25=evidence,
        frames=cursor,
        lead_required=True,
        edition=16,
        direction_edition=18,
        fps=30,
        fmt=fmt,
        width=1080 if fmt == "short" else 1920,
        height=1920 if fmt == "short" else 1080,
        status="HOLD",
        publish=False,
        voice=None,
    )


def read(path, fmt="short"):
    return direct(json.loads(Path(path).read_text(encoding="utf8")), fmt)


def batch(paths, fmt):
    history = []
    plans = []
    for path in paths:
        path = Path(path)
        data = json.loads(path.read_text(encoding="utf8"))
        if "story" not in data:
            if path.resolve() not in {
                (STORIES / (s + ".json")).resolve()
                for s in ("nhat_thuc", "banh_mi", "quan_tinh", "quen_vi")
            }:
                raise ValueError("New stories require V19 structure")
        else:
            meta = data["story"]
            meta["history"] = (meta.get("history", []) + history)[-5:]
        plan = direct(data, fmt)
        if "story" in data:
            history.append(plan["story_report"]["signature"])
        plans.append(plan)
    return plans
