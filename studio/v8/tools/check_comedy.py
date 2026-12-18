"""Decode both skits and check every frame of the transparent performances."""

import json, sys, subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image


def clip(path):
    svg = ET.parse(path.with_suffix(".svg")).getroot()
    assert svg.tag.endswith("svg") and not any(
        n.tag.endswith("image") for n in svg.iter()
    )
    with Image.open(path.with_suffix(".png")) as img:
        assert img.size == (1440, 1440) and img.getchannel("A").getextrema() == (0, 255)
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-xerror",
            "-v",
            "error",
            "-c:v",
            "libvpx-vp9",
            "-threads",
            "1",
            "-i",
            str(path),
            "-filter_threads",
            "1",
            "-vf",
            "alphaextract,scale=120:120,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    a = np.frombuffer(raw, np.uint8).reshape(120, 120, 120)
    assert (a.max((1, 2)) > 245).all() and (a.min((1, 2)) < 10).all()
    assert (a[:, [0, -1], :] < 10).all() and (a[:, :, [0, -1]] < 10).all()
    assert np.count_nonzero(np.any(a[:-1] != a[1:], axis=(1, 2))) > 108
    return path.name


def film(path):
    data = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    v, a = data["streams"]
    sec = 18 if "HocKhuya" in path.name else 16
    assert (
        v["codec_name"] == "h264"
        and v["r_frame_rate"] == "30/1"
        and int(v["nb_frames"]) == 30 * sec
    )
    assert (v["width"], v["height"]) == (
        (1920, 1080) if path.stem.endswith(("long", "169")) else (1080, 1920)
    )
    assert (
        a["codec_name"] == "aac"
        and a["channels"] == 2
        and a["sample_rate"] == "48000"
        and abs(float(a["duration"]) - sec) < 0.03
    )
    log = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-xerror",
            "-threads",
            "2",
            "-i",
            str(path),
            "-vf",
            "blackdetect=d=0.05:pix_th=0.008",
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
    assert "black_start:" not in log
    report = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    assert -18 < float(report["input_i"]) < -12 and float(report["input_tp"]) <= -1
    return path.name, v["nb_frames"], report["input_i"], report["input_tp"]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with ThreadPoolExecutor(3) as p:
        clips = list(p.map(clip, sorted((root / "assets").glob("*.webm"))))
        print(clips, flush=True)
        films = list(p.map(film, sorted(root.glob("CucLa_V82*.mp4"))))
        print(films)
        assert len(clips) == 12 and len(films) == 4
