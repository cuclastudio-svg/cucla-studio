"""Offline Elio preparation for Oxygen. Independent of picture rendering.

Run from the repository root:
    python studio/v8/voice11.py --timeline output/v10/timeline.json --out output/v11/voice

Only --generate --free-tier-confirmed together permit a catalog lookup and one
request on cache miss. Persist output/v7/voice across runners, including attempt
markers. A failed or interrupted attempt requires manual reconciliation before
another request. Never automatically clear a lock or discard a prior recording.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from studio.v7 import speech

CACHE = ROOT / "output/v7/voice"
FPS = 30


def sha(data):
    return hashlib.sha256(data).hexdigest()


def scene_plan(doc):
    if (
        not isinstance(doc, dict)
        or doc.get("anchor") != "editorial"
        or doc.get("fps") != FPS
        or doc.get("voice") is not None
        or doc.get("publish") is not False
        or doc.get("status") != "HOLD"
    ):
        raise ValueError("Expected a 30 fps editorial Oxygen timeline on HOLD")
    beats = doc.get("beats")
    if not isinstance(beats, list) or not beats:
        raise ValueError("Missing editorial beats")
    scenes = []
    cursor = 0
    for index, beat in enumerate(beats, 1):
        name = f"b{index:02d}"
        if not isinstance(beat, dict) or beat.get("beat_id") != name:
            raise ValueError(f"Missing or unordered beat {name}")
        start, end = beat.get("start_frame"), beat.get("end_exclusive")
        if (
            type(start) is not int
            or type(end) is not int
            or start != cursor
            or end <= start
            or beat.get("start_s") != round(start / FPS, 4)
            or beat.get("end_s") != round(end / FPS, 4)
            or beat.get("voice_timestamps") is not None
        ):
            raise ValueError(f"Editorial bounds or voice timestamps invalid at {name}")
        sid = beat.get("scene_id")
        line = beat.get("scene_script")
        if (
            not isinstance(sid, str)
            or sid not in speech.LINES
            or not isinstance(line, str)
            or unicodedata.normalize("NFC", line) != speech.LINES[sid]
        ):
            raise ValueError(f"Transcript mismatch at {name}")
        if not scenes or scenes[-1]["scene_id"] != sid:
            scenes.append(
                dict(
                    scene_id=sid,
                    start_frame=start,
                    start_s=start / FPS,
                    text=speech.LINES[sid],
                    beat_ids=[],
                    voice_timestamps=None,
                )
            )
        scenes[-1]["beat_ids"].append(name)
        scenes[-1].update(end_exclusive=end, end_s=end / FPS)
        cursor = end
    if tuple(row["scene_id"] for row in scenes) != speech.SCENES:
        raise ValueError("Expected all Oxygen scenes, contiguous and in order")
    for row, (_, seconds, *_) in zip(scenes, speech.STORY):
        if row["end_exclusive"] - row["start_frame"] != FPS * seconds:
            raise ValueError("Oxygen scene length changed: " + row["scene_id"])
    return scenes


def cached_or_record(body, key, generate=False, free_tier_confirmed=False):
    """Use the shared V7 cache. Any partial, invalid or uncertain state fails closed."""
    if generate != free_tier_confirmed:
        raise ValueError(
            "Live voice requires both --generate and --free-tier-confirmed"
        )
    base = CACHE / key
    wav = base / "narration.wav"
    marker = base / "voice11.attempt"
    if not wav.exists() and not wav.with_suffix(".sha256").exists():
        if marker.exists():
            raise ValueError(
                "HOLD previous request unresolved, inspect cache before retry"
            )
        if not generate:
            return None
        base.mkdir(parents=True, exist_ok=True)
        # Exclusive creation prevents simultaneous calls, including a stale-cache race.
        with marker.open("x", encoding="ascii") as lock:
            lock.write(key)
        if not wav.exists() and not wav.with_suffix(".sha256").exists():
            speech.record(wav, body, key)
    return speech.verify(wav, key)


def prepare(timeline, out, *, generate=False, free_tier_confirmed=False):
    data = Path(timeline).read_bytes()
    doc = json.loads(data)
    scenes = scene_plan(doc)
    body, key = speech.request_data()
    block = body["input"][0]["content"][0]
    transcript = "\n".join(row["text"] for row in scenes)
    if transcript != block["text"]:
        raise ValueError("Timeline and V7 TTS request disagree")
    style = block["annotations"][0]["style"]
    if not isinstance(style, str) or not style.strip():
        raise ValueError("Missing Elio voice direction")
    files = {
        "transcript.txt": transcript.encode("utf8"),
        "style.txt": style.encode("utf8"),
    }
    profile = dict(
        voice=speech.VOICE,
        model=speech.MODEL,
        api="v1beta/interactions",
        temperature=body["generation_config"]["temperature"],
        style=style,
        format=body["response_format"],
        locale_requested="vi-VN (Southern)",
    )
    profile_sha = sha(
        json.dumps(profile, sort_keys=True, ensure_ascii=False).encode("utf8")
    )
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    narration = cached_or_record(body, key, generate, free_tier_confirmed)
    report = dict(
        status="HOLD",
        publish=False,
        anchor="editorial",
        aligned=False,
        listening_verified=False,
        fps=FPS,
        duration_s=scenes[-1]["end_s"],
        beat_count=len(doc["beats"]),
        scene_count=len(scenes),
        scenes=scenes,
        profile=profile,
        profile_sha256=profile_sha,
        timeline_sha256=sha(data),
        script_sha256=sha(files["transcript.txt"]),
        style_sha256=sha(files["style.txt"]),
        request_key=key,
        cache=f"output/v7/voice/{key}/narration.wav",
        narration=narration,
    )
    files["voice_plan.json"] = (
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode("utf8")
    with TemporaryDirectory(dir=out) as folder:
        for name, content in files.items():
            path = Path(folder) / name
            path.write_bytes(content)
            path.replace(out / name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--generate", action="store_true", help="Request Elio once if missing"
    )
    parser.add_argument(
        "--free-tier-confirmed",
        action="store_true",
        help="Only after verifying project entitlement and quota",
    )
    args = parser.parse_args()
    try:
        result = prepare(**vars(args))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"HOLD {exc}\n")
    print(
        "HOLD",
        result["scene_count"],
        "scenes",
        "WAV requires alignment and listening" if result["narration"] else "no WAV",
        args.out / "voice_plan.json",
    )


if __name__ == "__main__":
    main()
