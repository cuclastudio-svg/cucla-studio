"""Offline preview with a supplied narration. Never generates speech."""

import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import audit14
from mixdesk10 import master, mux

SR = 48000


def decode(path, channels, af="anull"):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            af,
            "-ar",
            str(SR),
            "-ac",
            str(channels),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, channels)


def gain(x):
    if not x.size or not np.isfinite(x).all() or np.max(np.abs(x)) < 1e-4:
        raise ValueError("Empty or silent audio")
    rms = np.sqrt(np.mean(x * x))
    return 0.12 / rms


def tempo(n, target):
    r = n / target
    if not 0.96 <= r <= 1.04:
        raise ValueError("Re-time scenes against the recording before mixing")
    return r


def finish(src, voice, out):
    if out.exists():
        raise FileExistsError(out)
    film = src / "film.mp4"
    audit14.lead_report(film)
    fps, _, beats, frames = audit14.read_plan(src / "plan.json")
    target = round(frames * SR / fps)
    bed = decode(film, 2)[:target]
    vo = decode(voice, 1)
    speed = tempo(len(vo), target)
    if speed != 1:
        vo = decode(voice, 1, f"atempo={speed:.10f}")
    if len(vo) > target and np.max(np.abs(vo[target:])) > 0.001:
        raise ValueError("Speech may be clipped at the end")
    vo = np.pad(vo[:target], ((0, max(0, target - len(vo))), (0, 0)))
    mix = vo * gain(vo) + bed * gain(bed) * 10 ** (-14 / 20)
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        track = master(root, "spoken", mix)
        video = root / "film.mp4"
        mux(film, root / track["file"], video)
        (root / track["file"]).unlink()
        shutil.copyfile(src / "plan.json", root / "plan.json")
        visual = json.loads((src / "visual.json").read_bytes())
        visual["video_sha256"] = hashlib.sha256(video.read_bytes()).hexdigest()
        (root / "visual.json").write_text(json.dumps(visual))
        report = dict(
            status="HOLD",
            publish=False,
            speech_alignment="unchecked",
            identity="unchecked",
            tempo=speed,
            voice_sha256=hashlib.sha256(voice.read_bytes()).hexdigest(),
            technical=audit14.audit(video),
        )
        if report["technical"]["errors"]:
            raise ValueError(report["technical"]["errors"])
        (root / "mix33.json").write_text(json.dumps(report, indent=2))
        root.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "voice", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    finish(args.source, args.voice, args.out)
