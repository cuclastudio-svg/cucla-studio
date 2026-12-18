"""Decoded-file checks for the 26 second sketch. Run with python, no -O."""

from pathlib import Path
import sys, json, subprocess, hashlib
import numpy as np
from check_comedy import clip
from space_sound import foley83


def verify(p):
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(p)]
        )
    )
    v, a = meta["streams"]
    assert (v["width"], v["height"]) == (
        (1080, 1920) if "9x16" in p.stem else (1920, 1080)
    )
    assert (
        v["nb_frames"] == "780"
        and v["avg_frame_rate"] == "30/1"
        and v["codec_name"] == "h264"
    )
    assert (
        a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000"
    )
    assert abs(float(a["duration"]) - 26) < 0.02 and float(v["duration"]) == 26
    args = ["ffmpeg", "-v", "error", "-xerror", "-threads", "3", "-i", str(p)]
    pcm = subprocess.check_output(args + ["-vn", "-f", "s16le", "-"])
    samples = np.frombuffer(pcm, "<i2").reshape(-1, 2)
    for left, right in foley83.QUIET:
        assert not samples[round(left * 48000) : round(right * 48000)].any()
    for cue in (4.6, 4.92, 18.3, 21.15, 24.45, 24.70):
        assert (
            np.abs(
                samples[round(cue * 48000) : round((cue + 0.15) * 48000)].astype(float)
            ).max()
            > 1600
        )
    raw = subprocess.check_output(
        args + ["-an", "-vf", "scale=120:120,format=gray", "-f", "rawvideo", "-"]
    )
    frames = np.frombuffer(raw, np.uint8).reshape(780, 120, 120)
    assert (frames.max((1, 2)) > 190).all()
    assert np.all((frames[1:] != frames[:-1]).any((1, 2)))
    stats = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-i",
            str(p),
            "-vn",
            "-af",
            "loudnorm=print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    report = json.loads(stats[stats.rindex("{") : stats.rindex("}") + 1])
    assert -17 < float(report["input_i"]) < -13 and float(report["input_tp"]) < -1
    print(
        p.name,
        len(frames),
        report["input_i"],
        report["input_tp"],
        hashlib.sha256(p.read_bytes()).hexdigest(),
    )
    return hashlib.sha256(pcm).hexdigest()


if __name__ == "__main__":
    root = Path(sys.argv[1])
    films = sorted(root.glob("CucLa_V83*.mp4"))
    assert len(films) == 2 and len(set(verify(p) for p in films)) == 1
    clips = [clip(p) for p in (root / "assets").glob("*.webm")]
    assert len(clips) == 3
    print(clips, foley83.QUIET)
