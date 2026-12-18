"""Four acts and a continuity ledger for character-led What If scripts."""

import re, action22
from math import isfinite
from difflib import SequenceMatcher
from ink import smooth

ACTS = ("hook", "problem", "explore", "conclusion")
# Action, pose, default material cue. The actor drives the cut.
CAST = {
    "startle": ("ask", "shock", "pop"),
    "inspect": ("ponder", "think", "glint"),
    "test": ("present", "point", "swish"),
    "brace": ("ask", "brace", "wind"),
    "notice": ("discover", "idea", "chime"),
    "wait": ("ponder", "idle", "hush"),
    "tug": ("joke", "tug", "fabric"),
    "recover": ("discover", "idea", "reveal"),
}


CAST.update(action22.MOVES)


def norm(s):
    return " ".join(re.findall(r"\w+", s.casefold()))


def signature(data):
    rows = data["beats"]
    return dict(
        opening=norm(rows[0]["spoken"]),
        ending=norm(rows[-1]["spoken"]),
        sequence=[b["move"] for b in rows],
        gag=data["story"]["gag"],
    )


def check_history(data, history):
    new = signature(data)
    for old in history[-5:]:
        for key in ("opening", "ending"):
            if SequenceMatcher(None, new[key], old[key]).ratio() > 0.82:
                raise ValueError("Repeated " + key)
        if (
            old["gag"] == new["gag"]
            and SequenceMatcher(None, old["sequence"], new["sequence"]).ratio() > 0.8
        ):
            raise ValueError("Repeated staging and gag")
    return new


def compile_story(data):
    meta = data["story"]
    rows = data["beats"]
    for field in ("premise", "goal", "question", "answer", "gag"):
        if not meta[field].strip():
            raise ValueError(field)
    if meta["mode"] not in ("what_if", "storytelling"):
        raise ValueError("Unknown opening")
    acts = [b["act"] for b in rows]
    if list(dict.fromkeys(acts)) != list(ACTS) or acts != sorted(acts, key=ACTS.index):
        raise ValueError("Missing or reordered act")
    counts = {
        a: sum(round(b["seconds"] * 30) for b in rows if b["act"] == a) for a in ACTS
    }
    share = counts["explore"] / sum(counts.values())
    # Incursion keeps the already approved Elio sentence intact (6.16 s).
    # The second Earth is revealed within the first five seconds visually.
    # Every other story retains the standard 5 s opening limit.
    hook_limit = 240 if data.get("format") == "longform" else (186 if data.get("slug") == "incursion" and rows[0].get("shot") == "wake" else 150)
    if counts["hook"] > hook_limit:
        raise ValueError(f"Hook duration {counts['hook']/30:.1f}s > {hook_limit/30:.1f}s: tách câu mở hoặc rút hook")
    if share < 0.5:
        raise ValueError(
            f"Exploration duration {share:.0%} < 50% (explore {counts['explore']/30:.1f}s / tổng {sum(counts.values())/30:.1f}s): "
            "gán lại beat lập luận (attempt/consequence/insight/verify) sang explore, không đổi lời"
        )
    # Situation-hook rule (CLAUDE.md): the What If question is the editorial
    # title, never required in the spoken opening.
    if meta["mode"] == "what_if" and "?" not in meta["question"]:
        raise ValueError("Missing What If question in story.question")
    if norm(meta["answer"]) not in norm(
        " ".join(b["spoken"] for b in rows if b["act"] == "conclusion")
    ):
        raise ValueError("Conclusion must deliver answer")
    steps = [b["step"] for b in rows if b["act"] == "explore"]
    it = iter(steps)
    if not all(k in it for k in ("attempt", "consequence", "insight")):
        raise ValueError("Incomplete causal chain")
    sig = check_history(data, meta.get("history", []))
    seen = set()
    staged = []
    state = meta["initial_state"]
    wet = power = 0.0
    for i, b in enumerate(rows):
        move = b["move"]
        if b.get("personal_cloud") and b.get("weather") not in ("rain", "clear"):
            raise ValueError("Missing personal cloud weather")
        if (
            move not in CAST
            or not state.strip()
            or not b["result"].strip()
            or b["cause"] != state
            or b["result"] == state
        ):
            raise ValueError("Broken story link at " + str(i + 1))
        state = b["result"]
        line = norm(b["spoken"])
        if (
            line in seen
            or i >= 2
            and move == rows[i - 1]["move"] == rows[i - 2]["move"]
        ):
            raise ValueError("Repeated line or performance")
        seen.add(line)
        act = b["act"]
        role = {
            "hook": "hook",
            "problem": "setup",
            "explore": {
                "attempt": "detail",
                "consequence": "turn",
                "insight": "explain",
                "verify": "detail",
            }.get(b.get("step")),
            "conclusion": "payoff",
        }[act]
        if not role:
            raise ValueError("Unknown story step")
        action, pose, sound = CAST[move]
        record = dict(
            b, role=role, action=b.get("action", action), sound=b.get("sound", sound)
        )
        if "weather" in b:
            w = b["weather"]
            p = b["intensity"]
            if (
                b["place"] != "ridge"
                or w not in ("rain", "heat", "clear")
                or not isfinite(p)
                or not 0 <= p <= 1
                or (w == "clear" and p != 0)
            ):
                raise ValueError("Unsupported weather")
            new = (
                min(1, wet + b["seconds"] * p * 0.33)
                if w == "rain"
                else max(0, wet - b["seconds"] * (0.08 * p if w == "heat" else 0.012))
            )
            record["experience"] = dict(
                weather=w,
                intensity=p,
                wetness=new,
                previous_wet=wet,
                previous_power=power,
            )
            wet, power = new, p
        record["previous_x"] = (
            staged[-1].get("position", 445) if staged else b.get("position", 445)
        )
        if move in action22.MOVES:
            record.setdefault("hit", 0.56)
        staged.append(record)
    return dict(
        data,
        beats=staged,
        story_edition=19,
        story_report=dict(frames=counts, exploration=share, signature=sig),
    )


def sample(b, u):
    e = b["experience"]
    k = smooth(u)
    return dict(
        b,
        experience=dict(
            e,
            wetness=e["previous_wet"] * (1 - k) + e["wetness"] * k,
            intensity=e["previous_power"]
            + (e["intensity"] - e["previous_power"]) * smooth(u / 0.22),
        ),
    )
