"""Audit Oxygen V9 after muxing. Run python tools/audit9.py /path/to/v9.

The exit code is for technical errors. A clean run still leaves release on HOLD.
Dependencies: V8 requirements, scipy.signal, FFmpeg and FFprobe.
"""

import hashlib, json, math, re, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board
from verify import fast_start, stamps, SIZES, FPS, CUTS, ranges

DUR = CUTS[-1] // FPS
RATE, SIZE, HOP = 22050, 1024, 220
BASE = [
    "ffmpeg",
    "-hide_banner",
    "-nostats",
    "-nostdin",
    "-xerror",
    "-threads",
    "2",
    "-filter_threads",
    "1",
]


def flux(path):
    """Positive frame-to-frame changes in mono log magnitude, not individual SFX."""
    data = subprocess.check_output(
        BASE
        + [
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(data, dtype="<f4")[: DUR * RATE]
    frames = np.lib.stride_tricks.sliding_window_view(x, SIZE)[::HOP]
    window = np.hanning(SIZE + 1)[:-1]
    logmag = np.log1p(np.abs(np.fft.rfft(frames * window, axis=1)))
    series = np.maximum(0, np.diff(logmag, axis=0)).sum(axis=1)
    indices, _ = find_peaks(
        series, prominence=1.5 * series.std(), distance=round(0.12 * RATE / HOP)
    )
    times = ((indices + 1) * HOP + SIZE / 2) / RATE
    return dict(
        transients=len(times),
        per_min=round(len(times) * 60 / DUR, 3),
        median_gap_s=(
            round(float(np.median(np.diff(times))), 5) if len(times) > 1 else None
        ),
        first_second=int((times < 1).sum()),
        times_s=times.round(5).tolist(),
    )


def visual(scores):
    hit = np.flatnonzero(scores > 0.25)
    gaps = np.diff(np.r_[0, hit, len(scores)]) / FPS
    counts = np.histogram(gaps, bins=[0, 1, 2, 3, 5, np.inf])[0]
    return dict(
        frames=len(scores),
        changes=len(hit),
        events=[
            dict(frame=int(i), time_s=round(int(i) / FPS, 5), score=float(scores[i]))
            for i in hit
        ],
        intervals=len(gaps),
        intervals_per_min=round(len(gaps) * 60 / DUR, 3),
        mean_interval_s=round(float(gaps.mean()), 5),
        median_interval_s=round(float(np.median(gaps)), 5),
        below_2s_pct=round(float((gaps < 2).mean() * 100), 2),
        histogram=dict(zip(["<1", "1-<2", "2-<3", "3-<5", ">=5"], counts.tolist())),
        windows_10s=[
            dict(
                start_s=t,
                end_s=t + 10,
                changes=int(((hit >= t * FPS) & (hit < (t + 10) * FPS)).sum()),
                max_score=float(scores[t * FPS : (t + 10) * FPS].max(initial=0)),
            )
            for t in range(0, DUR, 10)
        ],
    )


def decode(path):
    vf = (
        "blackframe=amount=98:threshold=23,freezedetect=n=-60dB:d=0.5,metadata=mode=delete,freezedetect=n=-100dB:d=0.5,"
        "scale=180:-1,select='gte(scene,0)',metadata=mode=print:file=-"
    )
    cmd = BASE + [
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-map",
        "0:a:0",
        "-vf",
        vf,
        "-af",
        "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise ValueError("Full decode failed: " + p.stderr[-500:])
    scores = np.asarray(
        [float(x) for x in re.findall(r"lavfi.scene_score=([\d.e+-]+)", p.stdout)]
    )
    if len(scores) == 0:
        raise ValueError("No scene scores")
    black = [
        int(i) for i in re.findall(r"Parsed_blackframe[^\n]*?\bframe:(\d+)", p.stderr)
    ]
    candidates = sorted(
        set(
            round(float(s) * FPS)
            for s in re.findall(r"freeze_start:\s*([\d.e+-]+)", p.stderr)
        )
    )
    starts = re.findall(r"freeze_start=\s*([\d.e+-]+)", p.stdout)
    ends = re.findall(r"freeze_end=\s*([\d.e+-]+)", p.stdout)
    freeze = [
        [
            round(float(s) * FPS),
            round(float(ends[i]) * FPS) - 1 if i < len(ends) else len(scores) - 1,
        ]
        for i, s in enumerate(starts)
    ]
    loud = json.loads(re.search(r'\{\s*"input_i".*?\}', p.stderr, re.S)[0])
    return (
        visual(scores),
        candidates,
        ranges(black),
        freeze,
        {k: v for k, v in loud.items() if k.startswith("input_")},
    )


def audit(path):
    try:
        streams = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-show_data_hash",
                    "sha256",
                    "-of",
                    "json",
                    str(path),
                ]
            )
        )["streams"]
        (v,) = [s for s in streams if s["codec_type"] == "video"]
        (a,) = [s for s in streams if s["codec_type"] == "audio"]
        vd, ad = float(v["duration"]), float(a["duration"])
        jitter, npkt = stamps(path)
        hashes = subprocess.check_output(
            BASE
            + [
                "-v",
                "error",
                "-i",
                str(path),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-c",
                "copy",
                "-f",
                "streamhash",
                "-hash",
                "sha256",
                "-",
            ],
            text=True,
        )
        digests = dict(re.findall(r"\d+,([va]),SHA256=([a-fA-F0-9]{64})", hashes))
        stats, candidates, black, freeze, loud = decode(path)
        size = (v["width"], v["height"])
        checks = dict(
            resolution=size == SIZES[path.stem.split("_")[-1]],
            streams=(
                v["codec_name"],
                v["pix_fmt"],
                a["codec_name"],
                int(a["sample_rate"]),
                a["channels"],
            )
            == ("h264", "yuv420p", "aac", 48000, 2),
            fps=v["r_frame_rate"] == v["avg_frame_rate"] == "30/1" and jitter < 0.001,
            frames=stats["frames"] == int(v["nb_frames"]) == npkt == CUTS[-1],
            timing=abs(vd - DUR) < 0.05
            and abs(vd - ad) <= 0.1
            and abs(float(a["start_time"]) - float(v["start_time"])) < 0.05,
            faststart=fast_start(path),
            no_black=not black,
            no_freeze=not freeze,
            integrated=-16 <= float(loud["input_i"]) <= -14,
            true_peak=float(loud["input_tp"]) <= -1,
        )
        return dict(
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            video_sha256=digests["v"],
            audio_sha256=digests["a"],
            video_config_hash=v["extradata_hash"],
            resolution=size,
            video_s=vd,
            audio_s=ad,
            decoded_frames=stats["frames"],
            fps=v["avg_frame_rate"],
            max_pts_error_ms=round(jitter * 1000, 4),
            decode_ok=True,
            black_frames=black,
            freeze_frames=freeze,
            low_motion_review_starts=candidates,
            scene=stats,
            loudnorm_input=loud,
            flux=flux(path),
            checks=checks,
            errors=[k for k, val in checks.items() if not val],
        )
    except Exception as exc:
        return dict(errors=[f"{type(exc).__name__}: {exc}"])


def geometry(path):
    try:
        rows = json.loads(path.read_text())
        if len(rows) != CUTS[-1]:
            raise ValueError(f"{len(rows)} geometry records")
        errors = []
        for i, row in enumerate(rows):
            try:
                if not row:
                    raise ValueError("Empty geometry")
                board.check(path.parent.name, row)
            except Exception as exc:
                errors.append(f"frame {i}: {exc}")
        return dict(
            frames=len(rows),
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            errors=errors,
        )
    except Exception as exc:
        return dict(errors=[str(exc)])


def run(root):
    dest = root / "measurements.json"
    report = dict(
        status="HOLD",
        publish=False,
        errors=["incomplete audit"],
        hold_reasons=[
            "Missing verified VO, intelligibility and cue alignment",
            "Phone 1x muted/unmuted and headphone review pending",
            "Human A/B listening and visual review pending",
        ],
    )
    dest.write_text(json.dumps(report, indent=2))
    paths = [root / f"Oxy_V9_{k}_{fmt}.mp4" for fmt in SIZES for k in ("A", "B")]
    errors = []
    with ThreadPoolExecutor(2) as pool:
        files = {p.name: r for p, r in zip(paths, pool.map(audit, paths))}
    boxes = {fmt: geometry(root / fmt / "boxes.json") for fmt in SIZES}
    for key, record in {**files, **boxes}.items():
        errors.extend(f"{key}: {e}" for e in record["errors"])
    comparisons = {}
    for fmt in SIZES:
        a, b = [files[f"Oxy_V9_{k}_{fmt}.mp4"] for k in ("A", "B")]
        checks = dict(
            video_identical=all(
                key in a and a[key] == b.get(key)
                for key in (
                    "video_sha256",
                    "video_config_hash",
                    "fps",
                    "decoded_frames",
                    "resolution",
                )
            ),
            audio_different="audio_sha256" in a
            and "audio_sha256" in b
            and a["audio_sha256"] != b["audio_sha256"],
        )
        comparisons[fmt] = checks
        errors.extend(f"{fmt} A/B: {key}" for key, val in checks.items() if not val)
    report.update(
        checked_at=datetime.now(timezone.utc).isoformat(),
        ffmpeg=subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[
            0
        ],
        method=dict(
            scene="FFmpeg scale=180:-1, scene >0.25. Intervals include endpoints. Non-overlapping 10 s windows [start,end). Automated detections are not confirmed cuts.",
            flux="AAC decoded mono 22050 Hz, periodic Hann 1024, hop 220, sum positive delta log1p(abs(rFFT)), prominence 1.5 SD, spacing 12 hops, center times. Transients describe the mix, not SFX count.",
            defects="Inclusive zero-based frames. Black at >=98% pixels below Y=23, low motion review at -60 dB, freeze at -100 dB for 0.5 s. Loudness -16 to -14 LUFS, peak <= -1 dBTP.",
            identity="A/B compressed video payload SHA256 plus codec configuration, frame count, geometry and timing checks. Geometry uses board.check on renderer records.",
        ),
        files=files,
        geometry=boxes,
        comparisons=comparisons,
        errors=errors,
    )
    dest.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps(dict(status="HOLD", comparisons=comparisons, errors=errors[:12])))
    return int(bool(errors))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/audit9.py /path/to/v9")
    sys.exit(run(Path(sys.argv[1]).resolve()))
