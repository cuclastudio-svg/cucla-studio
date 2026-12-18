"""Offline V7.1 MP4 assembly. Never calls a speech service or publishes."""

import argparse, concurrent.futures, hashlib, json, subprocess, tempfile, sys
from pathlib import Path
import PIL, cairosvg, fontTools, numpy
import render_layout_v7 as v
import inspect_cut
from director_team import chief, digest

FPS = 30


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


def render_part(task):
    out, fmt, i, run = task
    s = v.SHOTS[i]
    n = round((s["end"] - s["start"]) * FPS)
    key = digest([run, fmt, i])
    target = out / f"{fmt}-{s['id']}-{key[:18]}.mp4"
    w, h = v.old.FORMATS[fmt]
    if segment_valid(target, key, n, (w, h)):
        return target
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmpfile = Path(tmp) / "segment.mp4"
        args = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{w}x{h}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            str(tmpfile),
        ]
        proc = subprocess.Popen(args, stdin=subprocess.PIPE)
        rows = []
        try:
            for j in range(n):
                im, boxes = v.frame(i, j / FPS, fmt)
                proc.stdin.write(im.tobytes())
                rows.append(boxes)
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("Encoder failed")
        except BaseException:
            proc.kill()
            proc.wait()
            raise
        tmpfile.replace(target)
        save(target.with_suffix(".json"), dict(key=key, sha256=sha(target), boxes=rows))
        if not segment_valid(target, key, n, (w, h)):
            raise ValueError("bad segment")
    print("rendered", target.name, flush=True)
    return target


def finish(folder, fmt, segments, manifest):
    out = folder / f"CUCLA_Oxy_V7_1_{fmt}_HOLD.mp4"
    concat = folder / f"{fmt}.txt"
    concat.write_text("".join(f"file 'segments/{x.name}'\n" for x in segments))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        temp = Path(tmp) / out.name
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                str(concat),
                "-i",
                str(folder / "mix.wav"),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-movflags",
                "+faststart",
                str(temp),
            ],
            check=True,
        )
        qc = inspect_cut.check(temp, folder / fmt)
        boxes = [
            b
            for f in segments
            for b in json.loads(f.with_suffix(".json").read_text())["boxes"]
        ]
        if len(boxes) != 2100:
            raise ValueError("Missing frame logs")
        for b in boxes:
            v.ld.validate_visible(b, fmt)
        save(folder / fmt / "boxes.json", boxes)
        evidence = dict(
            plan_sha256=digest(v.FULL),
            video_sha256=qc["sha256"],
            decode_ok=qc["checks"]["decode"],
            layout_ok=qc["checks"]["no_dark_spill"],
            audio_ok=qc["checks"]["loudness"],
            reviews={},
        )
        save(
            folder / fmt / "evidence.json",
            dict(
                **evidence,
                manifest=manifest,
                chief=chief(v.FULL, evidence),
                failed=qc["failed_checks"],
            ),
        )
        if qc["failed_checks"]:
            raise RuntimeError(qc["failed_checks"])
        temp.replace(out)
    print(out, sha(out), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--format", choices=["short", "long", "both"], default="both")
    a = p.parse_args()
    folder = a.out.resolve()
    out = folder / "segments"
    out.mkdir(parents=True, exist_ok=True)
    formats = ["short", "long"] if a.format == "both" else [a.format]
    review = chief(v.FULL)
    if review["revision_queue"]:
        raise ValueError(review)
    manifest = dict(
        fonts=v.fonts(),
        plan_sha256=digest(v.FULL),
        python=sys.version,
        modules={m.__name__: m.__version__ for m in (PIL, cairosvg, fontTools, numpy)},
        encoder=subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[
            0
        ],
        source={f.name: sha(f) for f in sorted(v.ROOT.glob("*.py"))},
        voice=None,
        alignment=None,
    )
    save(folder / "manifest.json", manifest)
    save(folder / "plan.json", v.FULL)
    save(folder / "preflight.json", review)
    v.score.build(folder)
    jobs = [
        (out, fmt, i, digest(manifest)) for fmt in formats for i in range(len(v.SHOTS))
    ]
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
        paths = list(pool.map(render_part, jobs))
    for fmt in formats:
        finish(
            folder, fmt, [x for x in paths if x.name.startswith(fmt + "-")], manifest
        )


if __name__ == "__main__":
    main()
