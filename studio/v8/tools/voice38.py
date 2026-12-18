"""Offline audition and optional sentence repair. Positions are measured sample offsets."""

import argparse, json, wave, hashlib
from pathlib import Path


def read(path):
    with wave.open(str(path), "rb") as src:
        if src.getparams()[:3] != (1, 2, 24000) or src.getcomptype() != "NONE":
            raise ValueError("Expected mono PCM16 24 kHz")
        data = src.readframes(src.getnframes())
        if not data or len(data) != src.getnframes() * 2:
            raise ValueError("Invalid WAV length")
        return data


def write(path, data):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        w.writeframes(data)


def repair(folder, source, cuts, out):
    folder, source, out = map(Path, (folder, source, out))
    manifest = json.loads((folder / "voice_manifest.json").read_bytes())
    raw = (folder / "pronunciation.json").read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != manifest["files_sha256"]["pronunciation.json"]
    ):
        raise ValueError("Cue hash")
    cues = json.loads(raw)
    if cues["script_sha256"] != manifest["script_sha256"]:
        raise ValueError("Wrong script")
    data = bytearray(read(source))
    keys = [item["beat_id"] for item in cues["cues"]]
    if not keys or set(keys) != set(cuts):
        raise ValueError("Supply every brand sentence")
    end = 0
    clips = {}
    for key in keys:
        if not key.isidentifier():
            raise ValueError("Invalid ID")
        cut = cuts[key]
        a, b = cut["start"], cut["end"]
        if type(a) != int or type(b) != int or not end <= a < b <= len(data) // 2:
            raise ValueError("Invalid sample bounds")
        end = b
        clips[key + "_before.wav"] = data[2 * a : 2 * b]
        if "replacement" in cut:
            patch = read(cut["replacement"])
            if len(patch) > 2 * (b - a):
                raise ValueError("Sentence exceeds available time")
            data[2 * a : 2 * b] = patch.ljust(2 * (b - a), b"\0")
            clips[key + "_after.wav"] = data[2 * a : 2 * b]
    out.mkdir(parents=True, exist_ok=False)
    for name, clip in clips.items():
        write(out / name, clip)
    if any("replacement" in cut for cut in cuts.values()):
        write(out / "candidate_HOLD.wav", data)
    (out / "review.json").write_text(
        json.dumps(
            dict(
                status="HOLD",
                verified=False,
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                cuts=cuts,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("folder", "source", "cuts", "out"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    repair(args.folder, args.source, json.loads(args.cuts.read_bytes()), args.out)
