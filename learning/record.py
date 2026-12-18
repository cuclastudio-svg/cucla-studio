"""Record actual production evidence, not assumed artistic approval.

Run on a GitHub runner after produce.py, even when production fails.
Writes only metadata and sampled frames into the dedicated learning-bank checkout.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

SLUG = re.compile(r"[a-z][a-z0-9_]{0,55}\Z")
SAFE = re.compile(r"[A-Za-z0-9_.-]{1,100}\Z")


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def contact_sheet(video, report, out):
    """One midpoint per measured beat (up to 40), not a motion/audio review."""
    from PIL import Image, ImageDraw

    rows = (report or {}).get("rows", [])
    if not rows:
        return None
    step = max(1, (len(rows) + 39) // 40)
    selected = rows[::step][:40]
    # Round midpoints to the nearest available decoded 30 fps frame.
    frames = sorted(set(max(0, round((float(r["start"]) + float(r["end"])) * 15)) for r in selected))
    if not frames:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        pattern = "+".join(f"eq(n\\,{n})" for n in frames)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-nostdin", "-i", str(video),
             "-vf", "select=" + pattern + ",scale=180:320", "-fps_mode", "vfr",
             "-frames:v", str(len(frames)), str(Path(tmp) / "%03d.jpg")],
            check=True, timeout=120,
        )
        images = sorted(Path(tmp).glob("*.jpg"))
        if len(images) != len(frames):
            raise ValueError("contact sheet frame count mismatch")
        cols = min(5, len(images))
        sheet = Image.new("RGB", (cols * 180, ((len(images) + cols - 1) // cols) * 340), "#152338")
        draw = ImageDraw.Draw(sheet)
        for i, (p, frame) in enumerate(zip(images, frames)):
            x, y = (i % cols) * 180, (i // cols) * 340
            with Image.open(p) as im:
                sheet.paste(im.convert("RGB"), (x, y))
            draw.text((x + 5, y + 322), f"{frame / 30:.2f}s | frame {frame}", fill="white")
        sheet.save(out, quality=84, optimize=True)
    return {"file": out.name, "frames": frames, "method": "measured beat midpoints, up to 40; no audio assessment"}


def record(root, bank, slug, run, attempt, commit, outcome):
    if not SLUG.fullmatch(slug) or not SAFE.fullmatch(run) or not SAFE.fullmatch(attempt) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("invalid production identity")
    story = read(root / "episodes" / slug / "story.json") or {}
    work = root / "work" / slug
    manifest = read(work / "bundle" / "media_manifest.json") or {}
    receipt = read(work / "bundle" / "ingest_receipt.json")
    qc = read(work / "qc.json") or {}
    tech = qc.get("technical") or {}
    align = read(work / "align_report.json") or {}
    beats = story.get("beats", [])
    proof = read(work / "proof.json") or []
    sound = (read(work / "sound.json") or {}).get("premix", {})
    creative = read(work / "creative_review.json")
    version = int(story.get("version", 1))
    path = bank / "records" / slug / f"v{version}-{run}-{attempt}.json"
    if path.exists():
        return path  # never overwrite evidence for the same attempt
    path.parent.mkdir(parents=True, exist_ok=True)
    master = manifest.get("media", {}).get("master", {})
    stages = [s for s in ("align", "picture", "sound", "mix", "mux", "qc", "export")
              if (work / (s + ".stamp")).is_file()]
    topic_cfg = read(root / "library" / "topics.json") or {}
    rendered_backgrounds = Counter()
    for row in proof:
        if isinstance(row,dict):
            rendered_backgrounds.update(row.get("background_frames",{}))
    result = {
        "schema": 1, "episode": slug, "version": version, "title": story.get("title"),
        "run_id": run, "attempt": attempt, "commit": commit, "job_outcome": outcome,
        "story_path": f"episodes/{slug}/story.json", "set": story.get("set"),
        "series_id": story.get("series_id") or topic_cfg.get("legacy", {}).get(slug),
        "beats": len(beats),
        "poses": dict(Counter(b.get("pose41") for b in beats if b.get("pose41"))),
        "declared_scene_usage": dict(Counter(x for b in beats for x in b.get("scene_ids", []))),
        "rendered_background_frames": dict(rendered_backgrounds),
        "thumbnail": read(work / "cover_report.json"),
        "sound_usage": {"edition":sound.get("audio_edition"),"rendered_accents":dict(Counter(x.get("rendered","unknown") for x in sound.get("events",[]))),"comic_cues":sound.get("comic_cues",[]),"speech_duck_samples":sound.get("speech_duck_samples")},
        "rendered_pose_usage": dict(Counter(p.get("pose","unknown") for p in proof if isinstance(p,dict))),
        "camera_usage": [dict(beat_id=p.get("beat_id"), **p["camera_usage"]) for p in proof if isinstance(p,dict) and isinstance(p.get("camera_usage"),dict)],
        "declared_continuity": [b.get("continuity") for b in beats if b.get("continuity")],
        "learning_applied": story.get("learning_applied", []),
        "planned_seconds": round(sum(float(b.get("seconds", 0)) for b in beats), 2),
        "measured_seconds": align.get("total"), "alignment_suspicious": align.get("suspicious"),
        "completed_stage_stamps": stages, "voice_sha256": qc.get("voice_sha256"),
        "technical_qc": {"status": tech.get("status"), "errors": tech.get("errors"),
                         "checks": tech.get("checks"), "resolution": tech.get("resolution"),
                         "fps": tech.get("fps"), "decoded_frames": tech.get("decoded_frames"),
                         "video_seconds": tech.get("video_s")},
        "master_sha256": master.get("sha256"), "master_bytes": master.get("size_bytes"),
        "review_receipt": ({k: receipt.get(k) for k in ("id", "duplicate", "review_state")} if isinstance(receipt, dict) else None),
        "creative_review": creative,
        "preview_review": read(work / "preview_report.json"),
        "mix_balance": read(work / "mix_balance.json"),
        "editorial_review": "unreviewed", "public_post_status": "not assessed by production workflow",
        "notes": "Technical evidence only; read owner feedback and inspect video before promoting a lesson.",
    }
    if __package__:
        from .retention import timeline
    else:
        from retention import timeline
    result['retention_timeline'] = timeline(work,master.get('sha256'),tech) if outcome=='success' else None
    if __package__:
        from .followup import tasks
    else:
        from followup import tasks
    result["learning_followup"] = tasks(result)
    result["paleo_realism"] = story.get("paleo_realism")
    video = work / f"Cucla-{slug}.mp4"
    if creative and (work/"creative_contact.jpg").is_file():
        import shutil
        shutil.copyfile(work/"creative_contact.jpg",path.with_suffix(".jpg"))
        result["contact_sheet"]={"file":path.with_suffix(".jpg").name,"method":creative["method"]}
    elif video.is_file() and align.get("rows"):
        try:
            result["contact_sheet"] = contact_sheet(video, align, path.with_suffix(".jpg"))
        except (OSError, ValueError, subprocess.SubprocessError, ImportError) as exc:
            result["contact_sheet"] = {"status": "unavailable", "error_class": type(exc).__name__}
    write(path, result)
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--bank", type=Path, required=True)
    p.add_argument("--slug", required=True)
    p.add_argument("--outcome", required=True, choices=["success", "failure", "cancelled", "skipped"])
    a = p.parse_args()
    print(record(a.root, a.bank, a.slug, os.environ["GITHUB_RUN_ID"], os.environ.get("GITHUB_RUN_ATTEMPT", "1"), os.environ["GITHUB_SHA"], a.outcome))
