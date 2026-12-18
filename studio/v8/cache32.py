"""Content-addressed cache for verified picture beats and the unvoiced mix.

Single-file atomic entries survive the staging directory and aborted batches.
The source beat includes compiled neighbour effects and absolute frame offsets.
The final mux, review, voice preparation and decoded-file audit always run.
"""

import hashlib, json, os, subprocess, tempfile, zipfile
from functools import lru_cache
from pathlib import Path
import ink, review26

ROOT = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


@lru_cache(maxsize=1)
def encoder():
    return digest(subprocess.check_output(["ffmpeg", "-version"]))


def engine(kind):
    # Include new modules by default. Keep known audio-only edits out of
    # the picture key so a music revision can reuse every visual beat.
    sources = {}
    for p in sorted(ROOT.glob("*.py")) + [ROOT / "tools" / "studio14.py"]:
        if p.name.startswith("test_"):
            continue
        if kind == "video" and p.stem.startswith(
            (
                "audio",
                "music",
                "score",
                "sound",
                "ambient",
                "instruments",
                "foley",
                "mixdesk",
                "weather_audio",
            )
        ):
            continue
        sources[str(p.relative_to(ROOT))] = digest(p.read_bytes())
    if kind == "video":
        v22 = ROOT.parents[1] / "visual_v22"
        for p in (v22 / "engine.py", v22 / "manifest.json"):
            sources["visual_v22/" + p.name] = digest(p.read_bytes())
        for name, _ in ink.FONTS.values():
            sources[name] = digest((ink.PATH / name).read_bytes())
    return [encoder(), sources]


def location(tmp, kind, params):
    key = review26.stamp([kind, engine(kind), params])
    return tmp.parent.parent / ".cucla-cache32" / kind / (key + ".zip")


def load(path):
    try:
        with zipfile.ZipFile(path) as z:
            header = z.read("meta.json")
            data = z.read("media")
            if not data or digest(header + data) != z.read("sha256").decode():
                return None
            meta = json.loads(header)
            if meta["key"] == path.stem and isinstance(meta["record"], dict):
                return data, meta["record"]
    except (
        OSError,
        zipfile.BadZipFile,
        ValueError,
        KeyError,
        TypeError,
        EOFError,
        NotImplementedError,
        RuntimeError,
    ):
        pass
    return None


def save(path, source, record):
    data = source.read_bytes()
    if not data:
        raise ValueError("V32 empty media")
    meta = json.dumps(dict(key=path.stem, record=record), allow_nan=False).encode()
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as stage:
        item = Path(stage) / "entry"
        with zipfile.ZipFile(item, "w", compression=zipfile.ZIP_STORED) as z:
            z.writestr("meta.json", meta)
            z.writestr("media", data)
            z.writestr("sha256", digest(meta + data))
        os.replace(item, path)


def video(job, encode):
    plan, j, tmp = job
    b = plan["beats"][j]
    context = {
        k: plan[k]
        for k in ("fmt", "fps", "width", "height", "lead_required", "edition")
    }
    if "crf41" in plan:  # mức nén là một phần của bản dựng (tập cũ không có khóa này)
        context["crf41"] = plan["crf41"]
    # The unvoiced sound choice does not affect the picture once timing,
    # poses and camera cuts have been compiled into the beat.
    visual = {
        k: v
        for k, v in b.items()
        if k not in ("sound", "spoken", "claim", "cause", "result")
    }
    # The world dissolve depends on the immediately preceding shot and film-wide clock.
    editing = [plan["frames"],plan["beats"][j-1] if j else None] if b.get("editing_standard")=="smooth_v2" else None
    path = location(tmp, "video", [context, j, len(plan["beats"]), visual, editing])
    name = b["beat_id"] + ".mp4"
    cached = load(path)
    if cached:
        data, proof = cached
        if proof.get("beat_id") == b["beat_id"] and proof.get("clip") == name:
            (tmp / name).write_bytes(data)
            return dict(proof, plan26=review26.stamp(plan), cache32="hit")
    proof = encode(job)
    save(path, tmp / name, proof)
    return dict(proof, cache32="miss")


def audio(job, score):
    plan, tmp = job
    if plan.get("voice") is not None:
        return score(job)
    # Music, room tails and mastering span edits. Reuse only a whole mix.
    rows = [
        {
            k: v
            for k, v in b.items()
            if k not in ("copy", "caption", "claim", "spoken", "cause", "result")
        }
        for b in plan["beats"]
    ]
    params = {
        k: v
        for k, v in plan.items()
        if k
        not in (
            "beats",
            "story",
            "story_report",
            "sources",
            "title",
            "science",
            "evidence25",
        )
    }
    path = location(tmp, "audio", [params, rows])
    report = tmp / "sound.json"
    cached = load(path)
    if cached:
        data, record = cached
        master = record["master"]
        name = master["file"]
        if name == "audio_mix.wav" and master["sha256"] == digest(data):
            (tmp / name).write_bytes(data)
            report.write_text(
                json.dumps(dict(record, cache32="hit"), ensure_ascii=False, indent=2)
                + "\n"
            )
            return name, review26.stamp(plan)
    name, token = score(job)
    record = json.loads(report.read_bytes())
    if record["master"]["sha256"] != digest((tmp / name).read_bytes()):
        raise ValueError("V32 master mismatch")
    save(path, tmp / name, record)
    report.write_text(
        json.dumps(dict(record, cache32="miss"), ensure_ascii=False, indent=2) + "\n"
    )
    return name, token
