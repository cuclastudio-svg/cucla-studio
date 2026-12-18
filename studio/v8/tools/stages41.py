"""Resumable V41 (cá thòi lòi) stages, theo đúng khuôn V38. No TTS provider or credentials. Run from checkout root."""

from pathlib import Path
import argparse, sys, json, hashlib, shutil, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "studio/v8")]
from engine.voice_store import read_profile, identity, valid, digest
from tools import studio14 as studio, audit14, finish33
import cache32, review26, continuity27, presence15, director14, mixdesk10


def write(file, data):
    tmp = file.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    tmp.replace(file)


def stage(folder, name, inputs, files, build):
    stamp = folder / (name + ".stamp")
    key = review26.stamp(inputs)
    try:
        data = json.loads(stamp.read_bytes())
        if data["key"] == key and data["files"] == {
            f: digest(folder / f) for f in files
        }:
            print("HIT", name, flush=True)
            return
    except (ValueError, KeyError, OSError, TypeError):
        pass
    print("BUILD", name, flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp = Path(d)
        build(tmp)
        hashes = {f: digest(tmp / f) for f in files}
        for f in files:
            (tmp / f).replace(folder / f)
        write(stamp, dict(key=key, files=hashes))


def run(stop):
    work = Path("work41")
    work.mkdir(exist_ok=True)
    p = read_profile(ROOT / "approved-voice/thoi_loi")
    key = identity(p)
    if key != (ROOT / "approved-voice/thoi_loi/approval.sha256").read_text().strip():
        raise ValueError("HOLD approval")
    bank = ROOT / "voice-bank/takes" / key
    take = next(
        (s for s in (bank, ROOT / "studio/v8/stories41/recording") if valid(s, p)), None
    )
    if not take:
        raise ValueError("HOLD missing verified WAV")
    wav = take / "Elio.wav"
    print("HIT Elio", key)
    if stop == "voice":
        return
    story = ROOT / "studio/v8/stories41/thoi_loi.json"

    def align(tmp):
        from align41 import align_story

        write(tmp / "timing.json", align_story(story, take))

    stage(
        work,
        "align",
        [digest(story), digest(wav), digest(ROOT / "align41.py"), key],
        ["timing.json"],
        align,
    )
    plan = director14.read(work / "timing.json")
    review26.preflight(plan)
    if stop == "align":
        return
    from subtitles41 import attach, srt
    picture_plan = attach(plan, story.with_suffix(".sub.json"), digest(wav))
    picture_plan = dict(picture_plan, crf41=17)  # master ≤ 23,5 MB cho Worker duyệt Telegram
    code = digest(Path(__file__))

    def picture(tmp):
        with ProcessPoolExecutor(2) as pool:
            rows = list(
                pool.map(
                    studio.encode, [(picture_plan, j, tmp) for j in range(len(plan["beats"]))]
                )
            )
        continuity27.boundaries(rows)
        (tmp / "list.txt").write_text(
            "".join("file '" + r["clip"] + "'\n" for r in rows)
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
                str(tmp / "list.txt"),
                "-an",
                "-c:v",
                "copy",
                str(tmp / "silent.mp4"),
            ],
            check=True,
        )
        write(tmp / "proof.json", rows)

    vis = [
        {
            k: v
            for k, v in b.items()
            if k not in ("sound", "claim", "cause", "result", "spoken")
        }
        for b in picture_plan["beats"]
    ]
    stage(
        work,
        "picture",
        [code, cache32.engine("video"), vis, plan["fmt"]],
        ["silent.mp4", "proof.json"],
        picture,
    )
    if stop == "picture":
        return

    def bed(tmp):
        studio.score((plan, tmp))

    stage(
        work,
        "sound",
        [code, cache32.engine("audio"), plan],
        ["audio_mix.wav", "sound.json"],
        bed,
    )
    if stop == "sound":
        return

    def mix(tmp):
        import numpy as np

        target = plan["frames"] * 1600
        bg = finish33.decode(work / "audio_mix.wav", 2)[:target]
        vo = finish33.decode(wav, 1)
        if not 0 <= target - len(vo) <= 1600:
            raise ValueError("HOLD re-align required")
        vo = np.pad(vo, ((0, target - len(vo)), (0, 0)))
        track = mixdesk10.master(
            tmp,
            "spoken",
            vo * finish33.gain(vo) + bg * finish33.gain(bg) * 10 ** (-14 / 20),
        )
        (tmp / track["file"]).replace(tmp / "mix.wav")

    stage(
        work,
        "mix",
        [
            code,
            digest(wav),
            digest(work / "audio_mix.wav"),
            digest(Path(mixdesk10.__file__)),
            digest(Path(finish33.__file__)),
        ],
        ["mix.wav"],
        mix,
    )
    if stop == "mix":
        return

    def mux(tmp):
        mixdesk10.mux(work / "silent.mp4", work / "mix.wav", tmp / "film.mp4")
        rows = json.loads((work / "proof.json").read_bytes())
        for r in rows:
            r["plan26"] = review26.stamp(picture_plan)
        write(tmp / "plan.json", picture_plan)
        write(
            tmp / "visual.json",
            dict(
                policy=presence15.VERSION,
                rows=rows,
                plan_sha256=digest(tmp / "plan.json"),
                video_sha256=digest(tmp / "film.mp4"),
            ),
        )

    stage(
        work,
        "mux",
        [
            code,
            digest(work / "silent.mp4"),
            digest(work / "proof.json"),
            digest(work / "mix.wav"),
            picture_plan,
        ],
        ["film.mp4", "plan.json", "visual.json"],
        mux,
    )

    def qa(tmp):
        result = audit14.audit(work / "film.mp4")
        if result["errors"]:
            raise ValueError(result["errors"])
        write(
            tmp / "qc.json",
            dict(
                status="HOLD", publish=False, technical=result, voice_sha256=digest(wav)
            ),
        )

    stage(
        work,
        "qc",
        [
            code,
            digest(Path(audit14.__file__)),
            digest(Path(presence15.__file__)),
            digest(work / "mux.stamp"),
            digest(wav),
        ],
        ["qc.json"],
        qa,
    )
    if stop == "qc":
        return

    def export(tmp):
        (tmp / "Cucla-V41-Thoi-Loi.srt").write_text(srt(picture_plan), encoding="utf-8")
        shutil.copyfile(work / "film.mp4", tmp / "Cucla-V41-Thoi-Loi.mp4")

    stage(
        work,
        "export",
        [digest(work / "qc.json"), digest(work / "film.mp4")],
        ["Cucla-V41-Thoi-Loi.mp4", "Cucla-V41-Thoi-Loi.srt"],
        export,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stop", choices="voice align picture sound mix qc export".split()
    )
    run(parser.parse_args().stop)
