"""Independent post-encode checks, fixed to the 70-second Oxygen editorial cut.

Usage: python verify.py v8out
Writes {short,long}/{qc.json,contact.jpg,transitions.jpg} beside both MP4s.
Decode actual video AND audio. Keep the automatic technical gate separate from
visual, narrative and voice review. No access to the renderer or source layers.
"""

import hashlib
import itertools
import json
import math
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FPS = 30
SHOTS = "hook fire engine pressure lungs blood sky water return limits ending".split()
CUTS = [t * FPS for t in (0, 6, 12, 18, 25, 32, 39, 45, 51, 58, 63, 70)]


def fast_start(path):
    atoms = []
    size = path.stat().st_size
    with path.open("rb") as fp:
        while fp.tell() + 8 <= size:
            offset = fp.tell()
            length = int.from_bytes(fp.read(4), "big")
            kind = fp.read(4)
            if length == 1:
                length = int.from_bytes(fp.read(8), "big")
            atoms.append(kind)
            if length < 8 or offset + length > size:
                break
            fp.seek(offset + length)
    return (
        b"moov" in atoms
        and b"mdat" in atoms
        and atoms.index(b"moov") < atoms.index(b"mdat")
    )


def contact_sheet(samples, rows, out, width, columns):
    height = round(width * samples[0].height / samples[0].width)
    sheet = Image.new(
        "RGB",
        (columns * (width + 2), math.ceil(len(rows) / columns) * (height + 21)),
        "#152039",
    )
    d = ImageDraw.Draw(sheet)
    for i, (index, title) in enumerate(rows):
        x, y = i % columns * (width + 2), i // columns * (height + 21)
        d.text((x + 4, y + 3), f"{index / FPS:06.2f}s   {title}", fill="#FFF5E5")
        if index in samples:
            sheet.paste(
                samples[index].resize((width, height), Image.Resampling.LANCZOS),
                (x, y + 19),
            )
    sheet.save(out, quality=94, subsampling=0)


def ranges(numbers):
    """Coalesce consecutive frame indices into inclusive ranges."""
    return [
        [group[0], group[-1]]
        for group in (
            list(g)
            for _, g in itertools.groupby(
                numbers, key=lambda n, k=itertools.count(): n - next(k)
            )
        )
    ]


SIZES = {"short": (1080, 1920), "long": (1920, 1080)}
# Three phases of every scene, outside the main transition.
SCENES = {
    key: [s + round((e - s) * u) for u in (0.18, 0.50, 0.82)]
    for key, s, e in zip(SHOTS, CUTS, CUTS[1:])
}
FRAMES = [(n, k) for k, indices in SCENES.items() for n in indices]
TRANSITIONS = [
    (s + j, k)
    for k, s in zip(SHOTS[1:], CUTS[1:-1])
    for j in (-12, -6, -1, 0, 3, 6, 12, 18)
]


def stamps(path):
    """Packet order may be DTS order. Check sorted PTS against the 30 Hz clock."""
    pts = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_packets",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    times = sorted(float(p["pts_time"]) for p in json.loads(pts)["packets"])
    return max((abs(t - i / FPS) for i, t in enumerate(times)), default=999), len(times)


def decode(path, w, h):
    """Decode every frame in presentation order. Never resample frame timing."""
    requested = {i for i, _ in FRAMES + TRANSITIONS} | {0, CUTS[-1] - 1}
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-nostdin",
        "-xerror",
        "-threads",
        "2",
        "-filter_threads",
        "1",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-vf",
        f"blackframe=amount=98:threshold=38,scale={w}:{h}:flags=area",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "pipe:1",
        "-map",
        "0:a:0",
        "-af",
        "silencedetect=n=-60dB:d=1:mono=1,loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    n = 0
    samples = {}
    still = []
    near_black = []
    with tempfile.TemporaryFile() as fp, subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=fp
    ) as proc:
        try:
            while data := proc.stdout.read(w * h * 3):
                frame = np.frombuffer(data, np.uint8).reshape(h, w, 3)
                if n in requested:
                    samples[n] = Image.fromarray(frame)
                # Retain dark blue, deep purple and other low-luma colors. A single
                # black frame must have little signal on all three channels.
                if np.count_nonzero(frame > 15) <= 0.06 * w * h:
                    peak = np.maximum(
                        np.maximum(frame[:, :, 0], frame[:, :, 1]), frame[:, :, 2]
                    )
                    if np.count_nonzero(peak > 15) <= 0.02 * w * h:
                        near_black.append(n)
                rgb = frame.astype(np.int16)
                if n and np.count_nonzero(np.abs(rgb - prev) >= 12) < 24:
                    still.append(n)
                prev = rgb
                n += 1
        finally:
            proc.stdout.close()
            rc = proc.wait()
            fp.seek(0)
            log = fp.read().decode(errors="replace")
        if rc:
            raise RuntimeError("Decode failed: " + log[-900:])
    loud = json.loads(re.search(r'\{\s*"input_i".*?\}', log, re.S)[0])
    dark = [int(x) for x in re.findall(r"Parsed_blackframe[^\n]*?\bframe:(\d+)", log)]
    silence = [
        line.split("] ")[-1]
        for line in log.splitlines()
        if "silence_" in line and "silencedetect" in line
    ]
    return n, samples, still, near_black, dark, loud, silence


def scene_stats(samples):
    """Measure actual color distributions and compare spatial detail across shots.

    Use three phases to avoid judging repetition by a single coincidental image.
    Palette and pair similarity are review aids, not approval criteria.
    """
    palette = {}
    features = {}
    for key, indices in SCENES.items():
        if not all(i in samples for i in indices):
            continue
        frames = np.stack(
            [
                np.asarray(
                    samples[i].resize(
                        (samples[i].width // 2, samples[i].height // 2),
                        Image.Resampling.BOX,
                    )
                )
                for i in indices
            ]
        )
        bins = frames.astype(np.int32) // 32
        codes = bins[..., 0] * 64 + bins[..., 1] * 8 + bins[..., 2]
        hist = np.bincount(codes.ravel(), minlength=512) / codes.size
        positive = hist[hist > 0]
        entropy = float(-np.sum(positive * np.log2(positive)))
        rgb = frames.astype(np.float32)
        y = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
        palette[key] = {
            "frames": indices,
            "rgb_bins_over_1_percent": int((hist >= 0.01).sum()),
            "effective_colors_512": round(2**entropy, 2),
            "chromatic_pixel_fraction": round(
                float((np.ptp(rgb, axis=3) >= 32).mean()), 4
            ),
            "luma_p10_50_90": np.percentile(y, [10, 50, 90]).round(1).tolist(),
        }
        # Edge cosine also catches the same composition recolored. Compare the
        # features at matched phases to avoid averaging away moving objects.
        edges = np.abs(np.diff(y, axis=1, append=y[:, -1:, :])) + np.abs(
            np.diff(y, axis=2, append=y[:, :, -1:])
        )
        edges = np.maximum(0, edges - 6)
        norm = np.sqrt(np.sum(edges**2, axis=(1, 2), keepdims=True))
        features[key] = (rgb, edges / np.maximum(1, norm))
    pairs = []
    for k, m in itertools.combinations(features, 2):
        p, e = features[k]
        q, f = features[m]
        delta = np.abs(p - q).mean(axis=(1, 2, 3))
        cosine = (e * f).sum(axis=(1, 2))
        mae = float(np.median(delta))
        edge = float(np.median(cosine))
        pairs.append(
            {
                "scenes": [k, m],
                "rgb_mae_255": round(mae, 3),
                "edge_cosine": round(edge, 4),
                "review": mae < 8 or edge > 0.82 or (mae < 12 and edge > 0.60),
            }
        )
    pairs.sort(key=lambda item: item["rgb_mae_255"])
    return palette, pairs


def check(path, out, variant):
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    (v,) = [t for t in meta["streams"] if t["codec_type"] == "video"]
    (a,) = [t for t in meta["streams"] if t["codec_type"] == "audio"]
    if (v["width"], v["height"]) != SIZES[variant]:
        raise ValueError(f"Expected {SIZES[variant]} for {variant}")
    jitter, packets = stamps(path)
    n, samples, still, black, dark, loud, silence = decode(
        path, v["width"] // 4, v["height"] // 4
    )
    lufs, tp = float(loud["input_i"]), float(loud["input_tp"])
    runs = [[s - 1, e] for s, e in ranges(still)]
    freezes = [[s, e] for s, e in runs if e - s + 1 >= FPS // 2]
    palette, pairs = scene_stats(samples)
    short = variant == "short"
    if samples:
        contact_sheet(
            samples,
            FRAMES + [(0, "first"), (CUTS[-1] - 1, "last")],
            out / "contact.jpg",
            210 if short else 400,
            6 if short else 3,
        )
        contact_sheet(
            samples, TRANSITIONS, out / "transitions.jpg", 144 if short else 222, 8
        )
    vd, ad = float(v["duration"]), float(a["duration"])
    checks = {
        "decode": n > 0,
        "codecs": (v["codec_name"], v["pix_fmt"], a["codec_name"])
        == ("h264", "yuv420p", "aac"),
        "stereo_48khz": a["channels"] == 2 and int(a["sample_rate"]) == 48000,
        "timing": n == packets == int(v.get("nb_frames", 0)) == CUTS[-1]
        and v["r_frame_rate"] == v["avg_frame_rate"] == "30/1"
        and jitter < 0.001
        and abs(vd - 70) < 0.05
        and abs(vd - ad) <= 0.10
        and abs(float(v["start_time"]) - float(a["start_time"])) <= 0.05,
        "faststart": fast_start(path),
        "no_black_frames": not black,
        "no_freeze_half_second": not freezes,
        "loudness": abs(lufs + 15) <= 1 and tp <= -1.5,
        "sample_coverage": len(samples) == len(FRAMES) + len(TRANSITIONS) + 2
        and len(pairs) == 55,
    }
    return {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "ffmpeg": subprocess.check_output(
            ["ffmpeg", "-version"], text=True
        ).splitlines()[0],
        "status": "HOLD",
        "checks": checks,
        "failed_checks": [key for key, val in checks.items() if not val],
        "video": {
            k: v.get(k)
            for k in "codec_name pix_fmt width height r_frame_rate avg_frame_rate duration start_time nb_frames".split()
        },
        "audio": {
            k: a.get(k)
            for k in "codec_name sample_rate channels channel_layout duration start_time".split()
        },
        "decoded_frames": n,
        "max_pts_error_ms": round(1000 * jitter, 4),
        "black_frames": black,
        "dark_luma_ranges": ranges(dark),
        "max_low_motion_run_frames": max([e - s + 1 for s, e in runs], default=1),
        "low_motion_ranges_0_5s": freezes,
        "loudnorm_input": {k: v for k, v in loud.items() if k.startswith("input_")},
        "silence_review": silence,
        "color_by_scene": palette,
        "compared_scene_pairs": len(pairs),
        "closest_pairs": pairs[:5],
        "repeat_review": [pair for pair in pairs if pair["review"]],
        "scene_pairs": pairs,
        "scope": (
            "All frames decoded. Full-size Y<38 at 98% is advisory for dark backgrounds. "
            "Black gate: 98% of quarter-size pixels have all RGB channels <=15. "
            "Freeze: fewer than 24 channel values change by >=12 at quarter size for 15 frames. "
            "Review per-channel silence below -60 dB for at least a second. "
            "Color statistics on 18/50/82% frames use 8 bins per channel; effective colors = 2^entropy. "
            "Review if median RGB MAE <8, edge cosine >0.82 or MAE <12 and edge cosine >0.60. "
            "No automatic approval for style, semantic repetition, layout, brand, speech or sync."
        ),
    }


def main(root):
    failed = False
    for variant in SIZES:
        path = root / f"CucLa_V81_{variant}.mp4"
        out = root / variant
        out.mkdir(parents=True, exist_ok=True)
        report = out / "qc.json"
        qc = {
            "file": path.name,
            "status": "HOLD",
            "failed_checks": ["incomplete_inspection"],
        }
        report.write_text(json.dumps(qc))
        try:
            qc = check(path, out, variant)
        except (
            OSError,
            ValueError,
            RuntimeError,
            KeyError,
            subprocess.CalledProcessError,
        ) as exc:
            qc["error"] = str(exc)
        report.write_text(json.dumps(qc, indent=2, allow_nan=False) + "\n")
        print(
            json.dumps(
                {
                    k: qc[k]
                    for k in (
                        "file",
                        "decoded_frames",
                        "sha256",
                        "failed_checks",
                        "loudnorm_input",
                        "repeat_review",
                        "error",
                    )
                    if k in qc
                }
            ),
            flush=True,
        )
        failed |= bool(qc["failed_checks"])
    return int(failed)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python verify.py v8out")
    sys.exit(main(Path(sys.argv[1])))
