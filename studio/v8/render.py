"""Local V8.1 editorial preview. Reuses the V7 timeline, cache validation and Foley."""

import argparse, subprocess, json, sys, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import board as b, ink, mix, verify
from director_team import digest
import hashlib


# Preserved V7 cache contract without importing old font or layout modules.
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, delete=False, encoding="utf8"
    ) as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
    Path(f.name).replace(path)


def segment_valid(target, key, count, size):
    try:
        meta = json.loads(target.with_suffix(".json").read_text())
        if (
            meta["key"] != key
            or len(meta["boxes"]) != count
            or meta["sha256"] != sha(target)
        ):
            return False
        stream = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(target)]
            )
        )["streams"][0]
        return (
            (stream["width"], stream["height"]) == size
            and stream["codec_name"] == "h264"
            and stream["pix_fmt"] == "yuv420p"
            and int(stream["nb_frames"]) == count
            and stream["avg_frame_rate"] == "30/1"
        )
    except (
        OSError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        subprocess.CalledProcessError,
    ):
        return False


from story_revision import LINES


def source():
    files = list(ink.ROOT.glob("*.py")) + [
        ink.ROOT.parent / "v7" / name
        for name in [
            "story.py",
            "story_revision.py",
            "director_team.py",
            "score.py",
            "research.json",
        ]
    ]
    return {str(f.relative_to(ink.ROOT.parent)): sha(f) for f in sorted(files)}


def encode(path, fmt, a, end, edit=None):
    w, h = b.FORMATS[fmt]
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{w}x{h}",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-tune",
        "animation",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        str(path),
    ]
    rows = []
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        try:
            for index in range(a, end):
                surf, boxes = (
                    edit.render(fmt, index)
                    if hasattr(edit, "render")
                    else b.render(fmt, index, edit=edit)
                )
                surf.flush()
                proc.stdin.write(surf.get_data())
                rows.append(boxes)
            proc.stdin.close()
            if proc.wait():
                raise ValueError("Encoder exited")
        except BaseException:
            proc.kill()
            raise
    return rows


def piece(arg):
    out, fmt, i, stamp, *version = arg
    edit = None
    if version == [13]:
        import stage13 as edit
    if version == [12]:
        import pacing12 as edit
    if version == [10]:
        import pacing10 as edit
    if version == [9]:
        import pacing9 as edit
    a, end = [j * 30 for j in b.CUTS[i : i + 2]]
    key = digest([stamp, fmt, i])
    dest = out / f"{fmt}-{i:02}-{key[:14]}.mp4"
    if not segment_valid(dest, key, end - a, b.FORMATS[fmt]):
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            p = Path(tmp) / "piece.mp4"
            rows = encode(p, fmt, a, end, edit)
            p.replace(dest)
            save(dest.with_suffix(".json"), dict(key=key, sha256=sha(dest), boxes=rows))
            if not segment_valid(dest, key, end - a, b.FORMATS[fmt]):
                raise ValueError("Unreadable segment")
        print("render", fmt, i, flush=True)
    return dest


def finish(folder, fmt, parts, variant=None):
    manifest = folder / (fmt + ".txt")
    manifest.write_text("".join(f"file 'segments/{p.name}'\n" for p in parts))
    rows = [
        r
        for p in parts
        for r in json.loads(p.with_suffix(".json").read_text())["boxes"]
    ]
    if len(rows) != 2100:
        raise ValueError("Missing frames")
    for r in rows:
        b.check(fmt, r)
    save(folder / fmt / "boxes.json", rows)
    temp = folder / f"{fmt}.tmp.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            str(manifest),
            "-i",
            str(folder / (variant or "") / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(temp),
        ],
        check=True,
    )
    temp.replace(
        folder / (f"Oxy_V9_{variant}_{fmt}.mp4" if variant else f"CucLa_V81_{fmt}.mp4")
    )


def preview(folder):
    for fmt in b.FORMATS:
        (folder / fmt).mkdir(parents=True, exist_ok=True)
        s, _ = b.still(fmt, 0, 1.12, True)
        f = folder / f"CucLa_V81_{fmt}.png"
        s.write_to_png(str(f))
        if fmt == "long":
            with Image.open(f) as im:
                cover = im.resize((1280, 720), Image.Resampling.LANCZOS)
            cover.save(f)
        for i, shot in enumerate(b.STORY):
            for t in [0, 0.3, shot[1] * 0.55, shot[1] - 0.1]:
                b.still(fmt, i, t)
        encode(folder / fmt / "trial.mp4", fmt, 15 * 30 + 15, 18 * 30 + 15)

    save(folder / "trial.json", source())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--trial", action="store_true")
    p.add_argument("--workers", type=int, default=5)
    args = p.parse_args()
    folder = args.out.resolve()
    out = folder / "segments"
    out.mkdir(exist_ok=True, parents=True)
    for fmt in b.FORMATS:
        (folder / fmt).mkdir(exist_ok=True)
    for f in ink.FONTS:
        ink.cmap(f)
    if args.trial:
        return preview(folder)
    if (
        not (folder / "trial.json").exists()
        or json.loads((folder / "trial.json").read_text()) != source()
        or not all((folder / f"CucLa_V81_{f}.png").exists() for f in b.FORMATS)
    ):
        preview(folder)
    files = source()
    if not (folder / "mix.wav").exists() or not (folder / "events.json").exists():
        mix.build(folder)
    events = json.loads((folder / "events.json").read_text())
    if events["files_sha256"]["mix.wav"] != sha(folder / "mix.wav"):
        raise ValueError("unexpected soundtrack")
    plan = [
        dict(
            id=row[0],
            start=b.CUTS[i],
            end=b.CUTS[i + 1],
            text=b.SCRIPT[i],
            pose=b.avatar.CAST[i],
            hands_on_waist=2 if b.avatar.CAST[i] == "hold" else 1,
            act=b.CHAPTER[b.chapter(i)],
            narration=LINES[row[0]],
        )
        for i, row in enumerate(b.STORY)
    ]
    manifest = dict(
        source=files,
        fonts=ink.FONTS,
        plan=plan,
        audio=sha(folder / "mix.wav"),
        changes=[
            {"time": 8.64, "lines": ["Không còn oxy,", "ngọn lửa vụt tắt."]},
            {"time": 18, "last": "KHÔNG KHÍ"},
            {"time": 20.04, "last": "GIẢM ≈ 21%"},
            {"time": 22.38, "lines": ["Áp suất giảm đột ngột,", "tai có thể bị ù."]},
            {
                "time": 68.56,
                "heading": ["THẮP HAI LẦN", "THỔI MỘT LẦN!"],
                "lines": ["Theo dõi Cục Lạ", "để khám phá thêm!"],
            },
        ],
        voice=None,
        status="HOLD",
        publish=False,
    )
    save(folder / "manifest.json", manifest)
    jobs = [
        (out, fmt, i, digest(manifest)) for fmt in b.FORMATS for i in range(len(plan))
    ]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        parts = list(pool.map(piece, jobs))
    if files != source():
        raise RuntimeError("source changed during render")
    for fmt in b.FORMATS:
        finish(folder, fmt, [p for p in parts if p.name.startswith(fmt)])
    sys.exit(verify.main(folder))


if __name__ == "__main__":
    main()
