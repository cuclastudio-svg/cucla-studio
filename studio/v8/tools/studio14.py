"""V27 studio. Use --validate-only for in-memory checks without media exports or speech synthesis."""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse, sys, json, subprocess, tempfile, hashlib, os

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import continuity27, cache32
import review26, audio26
import director14, stage14, sound14, narration14, mixdesk10, presence15

if __package__:
    from . import audit14
else:
    import audit14


def write(p, x):
    p.write_text(
        json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def visit(plan, j, sink=None):
    if plan.get("visual_setup") == "cucla_v22":
        from v22_sets import engine
        return dict(engine.visit(plan, j, sink), plan26=review26.stamp(plan))
    b = plan["beats"][j]
    proof = presence15.Evidence(b)
    sequence = continuity27.Sequence(b)
    camera_min, camera_max = float("inf"), 0.0
    background_frames = {}
    midpoint = (b['start_frame'] + b['end_exclusive'] - 1)//2
    composition_midpoint = None
    for frame in range(b["start_frame"], b["end_exclusive"]):
        surf, qa = stage14.frame(plan, j, frame)
        proof.add(frame, qa)
        if frame == midpoint:
            composition_midpoint = {"frame":frame,"box":qa["presence"]["box"]}
        asset = qa.get("rendered_background")
        if b.get("bank_background") and asset != b["bank_background"]:
            raise ValueError("HOLD: registered background not rendered at "+b["beat_id"])
        if asset:
            background_frames[asset] = background_frames.get(asset,0)+1
        z = qa["camera"][0]
        camera_min, camera_max = min(camera_min,z), max(camera_max,z)
        sequence.add(frame, surf)
        if sink is not None:
            sink.write(surf.get_data())
    intent = b.get("camera_intent")
    if intent in ("push","pull","reaction") and camera_max-camera_min < .015:
        raise ValueError("HOLD: directed camera did not move at "+b["beat_id"])
    return dict(proof.finish(), **sequence.finish(), plan26=review26.stamp(plan), background_frames=background_frames, composition_midpoint=composition_midpoint, camera_usage={"intent":intent or "legacy","zoom_min":round(camera_min,5),"zoom_max":round(camera_max,5),"frames":b["end_exclusive"]-b["start_frame"]})


def premix(plan):
    mix, record = sound14.build(plan, plan["fmt"])
    errors = audio26.check(plan, mix, record)
    if errors:
        raise ValueError("V26 " + ", ".join(errors))
    return mix, record, review26.stamp(plan)


def verify(paths, workers, fmt="short", collect=None):
    plans = director14.batch(paths, fmt)
    if not plans or len({p["slug"] for p in plans}) != len(plans):
        raise ValueError("Duplicate or missing story")
    for p in plans:
        review26.preflight(p)
    with ProcessPoolExecutor(workers) as pool:
        jobs = [
            (p, [pool.submit(visit, p, j) for j in range(len(p["beats"]))])
            for p in plans
        ]
        for p, results in jobs:
            rows = [job.result() for job in results]
            continuity27.boundaries(rows)
            with tempfile.TemporaryDirectory() as folder:
                narration14.prepare(p, folder)
                voice_id = review26.voice(p, folder)
            audio_id = premix(p)[2]
            report = review26.finish(p, rows, audio_id, voice_id)
            if collect is not None:
                collect(p, rows, report)
            total = report["frames"]
            print("V26", json.dumps(report), flush=True)
            print(
                p["slug"],
                "frames",
                total,
                "lead",
                sum(x["lead_frames"] for x in rows),
                "optics",
                sum(x["optical_frames"] for x in rows),
                "max_cover",
                max(x["maximum_cover"] for x in rows),
                "min_px",
                min(x["minima"]["pixels"] for x in rows),
                flush=True,
            )
    return 0


def encode(job):
    return cache32.video(job, _encode)


def _encode(job):
    plan, j, tmp = job
    b = plan["beats"][j]
    name = b["beat_id"] + ".mp4"
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        str(plan["width"]) + "x" + str(plan["height"]),
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        str(plan.get("crf41", 16)),  # V41: tập dài có thể nén nhẹ hơn để vừa Worker 23,5 MB
        "-threads",
        "1",
        "-tune",
        "animation",
        "-pix_fmt",
        "yuv420p",
        str(tmp / name),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        try:
            proof = visit(plan, j, enc.stdin)
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(name)
        except BaseException:
            enc.kill()
            raise
    return dict(proof, clip=name)


def score(job):
    return cache32.audio(job, _score)


def _score(job):
    plan, tmp = job
    mix, record, audio_id = premix(plan)
    master = mixdesk10.master(tmp, "audio", mix)
    # Oversampled final ceiling for the extra peaks introduced by AAC.
    path = tmp / master["file"]
    tmpwav = tmp / "ceiling.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-af",
            f"aresample=192000,alimiter=limit=0.61:attack=5:release=70:level=false:latency=true,aresample=48000,apad=whole_len={len(mix)},atrim=end_sample={len(mix)}",
            "-c:a",
            "pcm_s24le",
            str(tmpwav),
        ],
        check=True,
    )
    os.replace(tmpwav, path)
    master.update(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), aac_ceiling=0.61
    )
    write(tmp / "sound.json", dict(premix=record, master=master))
    return master["file"], audio_id


def run(paths, out, workers, fmt="short"):
    plans = director14.batch(paths, fmt)
    if not plans or len({p["slug"] for p in plans}) != len(plans):
        raise ValueError("Duplicate or missing story")
    if fmt == "long":
        out = out / "long"
    for p in plans:
        review26.preflight(p)
        if (
            p.get("story", {}).get("mode") == "what_if"
            and p["evidence25"]["status"] != "linked"
            and p.get("fiction_only") is not True
        ):
            raise ValueError("V25 What If requires evidence or explicit fiction_only")
    out.mkdir(exist_ok=True, parents=True)
    checks = {}
    with tempfile.TemporaryDirectory(dir=out) as folder, ProcessPoolExecutor(
        workers
    ) as pool:
        work = []
        for plan in plans:
            tmp = Path(folder) / plan["slug"]
            tmp.mkdir()
            write(tmp / "plan.json", plan)
            narration14.prepare(plan, tmp / "voice")
            music = pool.submit(score, (plan, tmp))
            clips = [
                pool.submit(encode, (plan, j, tmp)) for j in range(len(plan["beats"]))
            ]
            work.append((plan, tmp, music, clips))
        for plan, tmp, music, clips in work:
            audio, audio_id = music.result()
            rows = [c.result() for c in clips]
            continuity27.boundaries(rows)
            (tmp / "clips.txt").write_text(
                "".join(f"file '{r['clip']}'\n" for r in rows)
            )
            write(
                tmp / "review26.json",
                review26.finish(
                    plan, rows, audio_id, review26.voice(plan, tmp / "voice")
                ),
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-f",
                    "concat",
                    "-i",
                    str(tmp / "clips.txt"),
                    "-an",
                    "-c:v",
                    "copy",
                    str(tmp / "picture.mp4"),
                ],
                check=True,
            )
            mixdesk10.mux(tmp / "picture.mp4", tmp / audio, tmp / "film.mp4")
            write(
                tmp / "visual.json",
                dict(
                    policy=presence15.VERSION,
                    video_sha256=hashlib.sha256(
                        (tmp / "film.mp4").read_bytes()
                    ).hexdigest(),
                    plan_sha256=hashlib.sha256(
                        (tmp / "plan.json").read_bytes()
                    ).hexdigest(),
                    rows=rows,
                ),
            )
            check = audit14.audit(tmp / "film.mp4")
            checks[plan["slug"] + "/film.mp4"] = check
            if check["errors"]:
                raise ValueError(
                    (plan["slug"], check["errors"], check.get("loudnorm_input"))
                )
        # A later failed audit must not replace an earlier episode in this batch.
        for plan, tmp, _, _ in work:
            dest = out / plan["slug"]
            dest.mkdir(exist_ok=True)
            (dest / "voice").mkdir(exist_ok=True)
            for p in [*tmp.glob("voice/*"), *tmp.glob("*.json"), tmp / "film.mp4"]:
                os.replace(p, dest / p.relative_to(tmp))
    write(
        out / "measurements.json",
        dict(
            status="HOLD", publish=False, scope="current batch", files=checks, errors=[]
        ),
    )
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--format", choices=["short", "long"], default="short")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--workers", default=4, type=int)
    ap.add_argument("stories", nargs="*", type=Path)
    opt = ap.parse_args()
    paths = opt.stories or sorted(director14.STORIES.glob("*.json"))
    if opt.validate_only or not opt.out:
        sys.exit(verify(paths, opt.workers, opt.format))
    sys.exit(run(paths, opt.out.resolve(), opt.workers, opt.format))
