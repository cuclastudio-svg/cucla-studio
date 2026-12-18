"""Independent post-encode checks, fixed to the 70-second Oxygen editorial cut.

Usage: python inspect_cut.py CUT.mp4 OUTDIR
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


def check(path, out):
    out.mkdir(parents=True, exist_ok=True)
    # On failure, do not leave a stale successful report for this output.
    (out / "qc.json").write_text(
        json.dumps(
            {
                "file": path.name,
                "status": "HOLD",
                "failed_checks": ["incomplete_inspection"],
                "sheets_valid": False,
            }
        )
    )
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    tracks = meta["streams"]
    (v,) = [s for s in tracks if s["codec_type"] == "video"]
    (a,) = [s for s in tracks if s["codec_type"] == "audio"]
    w, h = v["width"], v["height"]
    if (w, h) not in ((1080, 1920), (1920, 1080)):
        raise ValueError("Unsupported frame size")
    short = w < h
    safe = (100, 220, 850, 1450) if short else (80, 60, 1840, 1020)
    mark = (100, 220, 390, 278) if short else (80, 56, 370, 112)
    scale = 4
    W, H = w // scale, h // scale
    left, top, right, bottom = (x // scale for x in safe)
    x1, y1, x2, y2 = (x // scale for x in mark)
    # Detect strong foreground spilling outside safe. Allow one cell for filtering
    # and AAC-independent H.264 reconstruction at sharp edges.
    borders = np.ones((H, W), dtype=bool)
    borders[top - 1 : bottom + 2, left - 1 : right + 2] = False
    keyframes = [(s + (e - s) * 2 // 3, k) for k, s, e in zip(SHOTS, CUTS, CUTS[1:])]
    transitions = [
        (s + j, k)
        for k, s in zip(SHOTS[1:], CUTS[1:-1])
        for j in (-1, 0, 3, 6, 9, 12, 18)
    ]
    requested = {i for i, _ in keyframes + transitions} | {0, CUTS[-1] - 1}
    still = []
    spills = []
    samples = {}
    mark_errors = []
    ink_counts = []
    n = 0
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
        f"blackframe=amount=98:threshold=38,scale={W}:{H}:flags=area",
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
        "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    with tempfile.TemporaryFile() as fp, subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=fp
    ) as proc:
        try:
            while data := proc.stdout.read(W * H * 3):
                frame = np.frombuffer(data, np.uint8).reshape(H, W, 3)
                if n in requested:
                    samples[n] = Image.fromarray(frame)
                # Use a single channel for motion and watermark screening. Green
                # separates dark ink from paper, including the yellow star motif.
                g = frame[:, :, 1].astype(np.int16)
                if (g[borders] < 155).any():
                    spills.append(n)
                current = g[y1:y2, x1:x2]
                if n == 0:
                    base = current.copy()
                    ink = base < 165
                ink_counts.append(int((current < 165).sum()))
                mark_errors.append(
                    float(np.abs(current - base)[ink].mean()) if ink.any() else 255.0
                )
                roi = g[y2:bottom, left:right]
                if n and np.count_nonzero(np.abs(roi - prev) >= 12) < 8:
                    still.append(n)
                prev = roi
                n += 1
        finally:
            proc.stdout.close()
            rc = proc.wait()
            fp.seek(0)
            log = fp.read().decode(errors="replace")
        if rc:
            raise RuntimeError("Decode failed: " + log[-900:])
    loud = json.loads(re.search(r'\{\s*"input_i".*?\}', log, re.S)[0])
    lufs, tp = float(loud["input_i"]), float(loud["input_tp"])
    black = [int(x) for x in re.findall(r"Parsed_blackframe[^\n]*?\bframe:(\d+)", log)]
    still_ranges = [[s - 1, e] for s, e in ranges(still)]
    freezes = [[s, e] for s, e in still_ranges if e - s + 1 >= FPS // 2]
    repeat = []
    # Do not reward empty paper. Compare RGB on union of both foreground masks.
    for (i, k), (j, m) in itertools.combinations(keyframes, 2):
        if i not in samples or j not in samples:
            continue
        p, q = [
            np.asarray(samples[t])[y2:bottom, left:right].astype(np.int16)
            for t in (i, j)
        ]
        mask = np.minimum(p, q).min(axis=2) < 165
        diff = float(np.abs(p - q)[mask].mean()) if mask.any() else 0
        repeat.append(
            {
                "scenes": [k, m],
                "foreground_mae_255": round(diff, 3),
                "review": diff < 12,
            }
        )
    repeat.sort(key=lambda item: item["foreground_mae_255"])
    if samples:
        contact_sheet(
            samples,
            [(0, "first")] + keyframes + [(CUTS[-1] - 1, "last")],
            out / "contact.jpg",
            243 if short else 400,
            5 if short else 3,
        )
        contact_sheet(
            samples, transitions, out / "transitions.jpg", 144 if short else 252, 7
        )
    vd, ad = float(v["duration"]), float(a["duration"])
    checks = {
        "decode": n > 0,
        "codecs": (v["codec_name"], v["pix_fmt"], a["codec_name"])
        == ("h264", "yuv420p", "aac"),
        "timing": n == int(v.get("nb_frames", 0)) == CUTS[-1]
        and v["r_frame_rate"] == v["avg_frame_rate"] == "30/1"
        and abs(vd - 70) < 0.05
        and abs(vd - ad) <= 0.1
        and abs(float(v["start_time"]) - float(a["start_time"])) <= 0.05,
        "faststart": fast_start(path),
        "no_black_frames": not black,
        "no_freeze_half_second": not freezes,
        "watermark_roi_stable": min(ink_counts, default=0) >= 35
        and max(mark_errors, default=255) < 12,
        "no_dark_spill": not spills,
        "loudness": abs(lufs + 15) <= 1 and tp <= -1.5,
    }
    qc = {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "ffmpeg": (
            log.splitlines()[0]
            if log.startswith("ffmpeg version")
            else subprocess.check_output(
                ["ffmpeg", "-version"], text=True
            ).splitlines()[0]
        ),
        "status": "HOLD",
        "checks": checks,
        "failed_checks": [name for name, passed in checks.items() if not passed],
        "video": {
            k: v.get(k)
            for k in "codec_name pix_fmt width height r_frame_rate avg_frame_rate duration start_time nb_frames".split()
        },
        "audio": {
            k: a.get(k)
            for k in "codec_name sample_rate channels duration start_time".split()
        },
        "decoded_frames": n,
        "black_frames": black,
        "max_low_motion_run_frames": max(
            [e - s + 1 for s, e in still_ranges], default=1
        ),
        "low_motion_ranges_0_5s": freezes,
        "safe": safe,
        "spill_ranges": ranges(spills),
        "loudnorm_input": {k: v for k, v in loud.items() if k.startswith("input_")},
        "watermark_roi": mark,
        "minimum_ink_pixels": min(ink_counts, default=0),
        "max_watermark_ink_mae_255": round(max(mark_errors, default=255), 3),
        "compared_scene_pairs": len(repeat),
        "closest_pairs": repeat[:5],
        "repeat_review": [entry for entry in repeat if entry["review"]],
        "scope": (
            "All decoded frames. Blackframe at full size (98% below Y=38). "
            "Other pixel checks at quarter width and height. Motion flags <8 pixels changing by 12 green levels. "
            "Watermark measures stability vs first frame, not authenticity or count. Spill screens dark content only. "
            "Compare foreground RGB at 2/3 of each shot; MAE <12 needs review. "
            "Verify semantic repetition, identity, captions, collisions, sync and speech independently."
        ),
    }
    (out / "qc.json").write_text(json.dumps(qc, indent=2, allow_nan=False) + "\n")
    return qc


if __name__ == "__main__":
    report = check(Path(sys.argv[1]), Path(sys.argv[2]))
    print(
        json.dumps(
            {
                k: report[k]
                for k in (
                    "file",
                    "decoded_frames",
                    "failed_checks",
                    "loudnorm_input",
                    "repeat_review",
                )
            }
        )
    )
    sys.exit(bool(report["failed_checks"]))
