"""One FFmpeg decode per Oxygen V13 release candidate. Python standard library only.

python studio/v8/tools/audit13.py --out v13
Writes v13/measurements.json. Exit zero means the technical checks passed.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re
from statistics import mean, median
import subprocess

FPS = 30
SECONDS = 70
N = FPS * SECONDS
FILES = {"Oxy_V13_B_short.mp4": (1080, 1920), "Oxy_V13_A_long.mp4": (1920, 1080)}


def ranges(numbers):
    result = []
    for _, g in itertools.groupby(
        enumerate(numbers), key=lambda item: item[1] - item[0]
    ):
        run = [n for _, n in g]
        result.append([run[0], run[-1]])
    return result


def motion(diffs, scores):
    # A transition between frames i-1 and i belongs to its second frame.
    def summary(start, end):
        first = max(1, start)
        values = diffs[first:end]
        return dict(
            mean_y_delta=round(mean(values), 5),
            median_y_delta=round(median(values), 5),
            max_y_delta=round(max(values), 5),
            scene_candidates=sum(s > 0.25 for s in scores[first:end]),
        )

    low = ranges(i for i, d in enumerate(diffs) if i and d < 0.02)
    return dict(
        **summary(0, len(diffs)),
        low_motion_review=[[i - 1, j] for i, j in low if j - i + 1 >= FPS // 2],
        peaks=[dict(frame=i, score=s) for i, s in enumerate(scores) if s > 0.25],
        windows_10s=[
            dict(start_s=t, **summary(t * FPS, (t + 10) * FPS))
            for t in range(0, SECONDS, 10)
            if t * FPS + 1 < len(diffs)
        ],
    )


def faststart(path):
    with path.open("rb") as f:
        while len(header := f.read(8)) == 8:
            size = int.from_bytes(header[:4], "big")
            kind = header[4:]
            if kind == b"moov":
                return True
            if kind == b"mdat":
                return False
            consumed = 8
            if size == 1:
                size = int.from_bytes(f.read(8), "big")
                consumed = 16
            if size < consumed:
                break
            f.seek(size - consumed, 1)
    return False


def audit(path, expected):
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
            stderr=subprocess.PIPE,
        )
    )["streams"]
    (v,) = [s for s in streams if s["codec_type"] == "video"]
    (a,) = [s for s in streams if s["codec_type"] == "audio"]
    vd, ad = float(v["duration"]), float(a["duration"])
    vf = (
        "blackframe=amount=98:threshold=23,freezedetect=n=-100dB:d=0.5,"
        "scale=180:-2:flags=area,select='gte(scene,0)',signalstats,metadata=mode=print:file=-"
    )
    run = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-vf",
            vf,
            "-fps_mode",
            "passthrough",
            "-af",
            "loudnorm=I=-15:TP=-1:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    if run.returncode:
        raise RuntimeError("Decode failed: " + run.stderr[-450:])

    def values(key):
        return [
            float(s) for s in re.findall(re.escape(key) + r"([0-9.eE+-]+)", run.stdout)
        ]

    pts = values("pts_time:")
    diffs = values("lavfi.signalstats.YDIF=")
    scores = values("lavfi.scene_score=")
    n = len(pts)
    if n < 2 or n != len(diffs) or n != len(scores):
        raise ValueError("Missing per-frame filter metadata")
    jitter = max(abs(t - i / FPS) for i, t in enumerate(pts))
    black = ranges(
        int(i) for i in re.findall(r"Parsed_blackframe[^\n]*?\bframe:(\d+)", run.stderr)
    )
    starts = values("lavfi.freezedetect.freeze_start=")
    ends = values("lavfi.freezedetect.freeze_end=")
    freeze = [
        [round(s * FPS), round(ends[i] * FPS) - 1 if i < len(ends) else n - 1]
        for i, s in enumerate(starts)
    ]
    loud = json.loads(re.search(r'\{\s*"input_i".*?\}', run.stderr, re.S)[0])
    checks = dict(
        resolution=(v["width"], v["height"]) == expected,
        streams=(
            v["codec_name"],
            v["pix_fmt"],
            a["codec_name"],
            int(a["sample_rate"]),
            a["channels"],
        )
        == ("h264", "yuv420p", "aac", 48000, 2),
        frame_count=n == int(v["nb_frames"]) == N,
        fps=v["avg_frame_rate"] == v["r_frame_rate"] == "30/1" and jitter < 0.001,
        duration=abs(vd - SECONDS) < 0.05
        and abs(ad - SECONDS) <= 0.10
        and abs(vd - ad) <= 0.10,
        sync=abs(float(v["start_time"]) - float(a["start_time"])) <= 0.05,
        faststart=faststart(path),
        no_black=not black,
        no_freeze=not freeze,
        loudness=-16 <= float(loud["input_i"]) <= -14,
        true_peak=float(loud["input_tp"]) <= -1,
    )
    return dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        decode_ok=True,
        decoded_frames=n,
        video_s=vd,
        audio_s=ad,
        fps=v["avg_frame_rate"],
        resolution=[v["width"], v["height"]],
        max_pts_error_ms=round(jitter * 1000, 4),
        video={
            k: v[k]
            for k in (
                "codec_name",
                "pix_fmt",
                "width",
                "height",
                "nb_frames",
                "avg_frame_rate",
            )
        },
        audio={
            k: a.get(k)
            for k in ("codec_name", "sample_rate", "channels", "channel_layout")
        },
        loudnorm_input={
            key: value for key, value in loud.items() if key.startswith("input_")
        },
        black_frames=black,
        freeze_frames=freeze,
        motion=motion(diffs, scores),
        checks=checks,
        errors=[k for k, ok in checks.items() if not ok],
    )


def run(root):
    dest = root / "measurements.json"
    report = dict(
        status="HOLD",
        publish=False,
        files={},
        errors=["incomplete audit"],
        hold_reasons=[
            "No approval of voice identity, speech sync, device listening or artistic quality by these measurements."
        ],
    )
    dest.write_text(json.dumps(report))
    errors = []
    with ThreadPoolExecutor(2) as pool:
        jobs = {
            name: pool.submit(audit, root / name, size) for name, size in FILES.items()
        }
        for name, job in jobs.items():
            try:
                data = job.result()
            except Exception as e:
                data = dict(decode_ok=False, errors=[f"{type(e).__name__}: {e}"])
            report["files"][name] = data
            errors.extend(f"{name}: {e}" for e in data["errors"])
            print(
                name,
                data.get("decoded_frames"),
                data.get("loudnorm_input"),
                data["errors"],
                flush=True,
            )
    report.update(
        checked_at=datetime.now(timezone.utc).isoformat(),
        errors=errors,
        method="Frame indices and ranges are zero-based, inclusive. Decode both streams with -xerror. "
        "At full size flag >=98% below Y=23 or FFmpeg freeze at -100 dB for 0.5 s. "
        "Motion uses consecutive frame luma mean absolute differences on an area resize to width 180. "
        "Review if delta <0.02 for 15 intervals. Scene score >0.25 marks candidates, not confirmed cuts. "
        "Measure post-AAC loudnorm input, -16 to -14 LUFS, true peak <=-1 dBTP.",
    )
    dest.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    raise SystemExit(run(parser.parse_args().out.resolve()))
