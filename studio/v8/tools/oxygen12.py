"""Offline paired release candidate: V11 plan + V12 animated Oxygen. Never requests speech."""

from pathlib import Path
import sys, argparse, json, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, render, ink, voice11, pacing12 as edit, acting12, host12
from oxygen9 import plan
from lens10 import inputs
from director_team import digest
import audit12


def picture_inputs():
    return {
        f: h
        for f, h in inputs().items()
        if not any(k in f for k in ("voice11", "test_", "review10"))
    }


def render_pair(out, source, workers):
    if out == source:
        raise ValueError("Use a separate V12 output")
    baseline = json.loads((source / "measurements.json").read_text())
    tracks = {}
    for fmt, v in [("short", "B"), ("long", "A")]:
        p = source / f"Oxy_V10_{v}_{fmt}.mp4"
        if baseline["errors"] or render.sha(p) != baseline["files"][p.name]["sha256"]:
            raise ValueError("V10 source changed or failed audit")
        tracks[fmt] = (v, p)
    parts = out / "segments"
    parts.mkdir(exist_ok=True, parents=True)
    data = plan()
    for row in data["beats"]:
        if row["transition"] == "wipe_6f" and row["start_s"] != 25:
            row["transition"] = "camera_match"
    data.update(camera=edit.camera.MOVES, transitions=edit.camera.TRANSITIONS)
    reference = json.loads((source / "timeline.json").read_text())
    if data["beats"] != reference["beats"]:
        raise ValueError("V10 editorial clock changed")
    data.update(acting=acting12.CUES, host_cues=host12.CUES)
    render.save(out / "timeline.json", data)
    # Preparation only. This call has no CLI passthrough for voice generation.
    voice11.prepare(out / "timeline.json", out / "voice")
    files = picture_inputs()
    key = digest([files, ink.FONTS, data])
    jobs = [(parts, fmt, i, key, 12) for fmt in board.FORMATS for i in range(11)]
    with ProcessPoolExecutor(workers) as pool:
        paths = list(pool.map(render.piece, jobs))
    if files != picture_inputs():
        raise ValueError("Inputs changed during render")
    render.save(
        out / "frames.json",
        dict(
            source=files,
            clips=[p.name for p in paths],
            status="HOLD",
            voice_attached=False,
        ),
    )
    for fmt, (variant, reference) in tracks.items():
        (out / fmt).mkdir(exist_ok=True)
        clips = [p for p in paths if p.name.startswith(fmt + "-")]
        rows = [
            r
            for p in clips
            for r in json.loads(p.with_suffix(".json").read_text())["boxes"]
        ]
        if len(rows) != 2100:
            raise ValueError("Incomplete render")
        for row in rows:
            board.check(fmt, row)
        render.save(out / fmt / "boxes.json", rows)
        manifest = out / (fmt + ".txt")
        manifest.write_text("".join(f"file 'segments/{p.name}'\n" for p in clips))
        tmp = out / f"{fmt}.tmp.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-y",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                str(manifest),
                "-i",
                str(reference),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(out / f"Oxy_V12_{variant}_{fmt}.mp4")
    return audit12.run(out, source)


if __name__ == "__main__":
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("out", type=Path)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--workers", type=int, default=5)
    args = p.parse_args()
    sys.exit(render_pair(args.out.resolve(), args.source.resolve(), args.workers))
