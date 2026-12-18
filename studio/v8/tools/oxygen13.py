"""Offline V13. Rebuild either the picture or the mix on the locked 70 s clock."""

from pathlib import Path
import sys, argparse, json, subprocess
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, render, ink, voice13, stage13, acting12, host12, motion10
from oxygen9 import plan
from lens10 import inputs
from director_team import digest
import audit13


def dependencies():
    return {
        p: h
        for p, h in inputs().items()
        if not any(
            s in p
            for s in ("voice", "test_", "review10", "score13", "foley13", "mixdesk10")
        )
    }


def clock():
    data = plan()
    for row in data["beats"]:
        if row["start_s"] in [w[0] for w in stage13.WHIPS]:
            row["transition"] = "whip"
        elif row["transition"] == "wipe_6f":
            row["transition"] = "camera_match"
    data.update(
        camera=motion10.MOVES,
        transitions=[
            (s, "follow airway" if s == 25 else label)
            for s, label in motion10.TRANSITIONS
        ],
        gestures=stage13.GESTURES,
        whips=stage13.WHIPS,
        acting=acting12.CUES,
        host_cues=host12.CUES,
    )
    return data


def picture(out, workers):
    parts = out / "segments"
    parts.mkdir(parents=True, exist_ok=True)
    data = clock()
    render.save(out / "timeline.json", data)
    voice13.prepare(out / "timeline.json", out / "voice")
    files = dependencies()
    key = digest([files, ink.FONTS, data])
    jobs = [(parts, fmt, i, key, 13) for fmt in board.FORMATS for i in range(11)]
    with ProcessPoolExecutor(workers) as pool:
        paths = list(pool.map(render.piece, jobs))
    if files != dependencies():
        raise ValueError("inputs changed")
    meta = dict(
        source=files,
        clips=[p.name for p in paths],
        status="HOLD",
        voice_attached=False,
        stamp=key,
        masters={},
    )
    for fmt in board.FORMATS:
        (out / fmt).mkdir(exist_ok=True)
        clips = [p for p in paths if p.name.startswith(fmt + "-")]
        rows = [
            r
            for p in clips
            for r in json.loads(p.with_suffix(".json").read_text())["boxes"]
        ]
        if len(rows) != 2100:
            raise ValueError("Incomplete")
        for row in rows:
            board.check(fmt, row)
        render.save(out / fmt / "boxes.json", rows)
        manifest = out / (fmt + ".txt")
        manifest.write_text("".join(f"file 'segments/{p.name}'\n" for p in clips))
        dest = out / (fmt + ".mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "concat",
                "-i",
                str(manifest),
                "-c:v",
                "copy",
                "-an",
                str(dest),
            ],
            check=True,
        )
        meta["masters"][fmt] = render.sha(dest)
    render.save(out / "frames.json", meta)


def mix(out):
    import score13, foley13, mixdesk10
    from scipy.io import wavfile

    meta = json.loads((out / "frames.json").read_text())
    if meta["stamp"] != digest([dependencies(), ink.FONTS, clock()]):
        raise ValueError("Stale frames")
    for fmt, v in [("short", "B"), ("long", "A")]:
        video = out / (fmt + ".mp4")
        if render.sha(video) != meta["masters"][fmt]:
            raise ValueError("changed picture")
        music, plan = score13.build(fmt, clock())
        fx, log = foley13.build(fmt)
        for name, track in [("music", music), ("foley", fx)]:
            wavfile.write(out / fmt / (name + ".wav"), 48000, track)
        report = mixdesk10.master(out / fmt, "oxy", score13.combine(music, fx, log))
        render.save(out / fmt / "cues.json", dict(score=plan, fx=log, master=report))
        mixdesk10.mux(video, out / fmt / report["file"], out / f"Oxy_V13_{v}_{fmt}.mp4")
    return audit13.run(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--only", choices=["mix", "picture"])
    a = parser.parse_args()
    if a.only != "mix":
        picture(a.out, a.workers)
    if a.only != "picture":
        result = mix(a.out)
        raise SystemExit(result)
