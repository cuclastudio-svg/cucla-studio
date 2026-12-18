"""V12 actor edit. Compare encoded audio packets and decoded imagery to V10.

Run python studio/v8/tools/audit12.py v12 v10. No assets are generated beyond
v12/measurements.json. Exit zero refers to technical checks only.
"""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import bisect
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

import audit9 as v9
from audit10 import KINDS
from pacing9 import LEADS
from verify import SHOTS

N = v9.CUTS[-1]
SCALE = 4


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def aac(path):
    spec = (
        "stream=codec_name,sample_rate,channels,time_base,extradata_hash:"
        "packet=pts,dts,duration,size,data_hash:packet_side_data=side_data_type,skip_samples,discard_padding"
    )
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                spec,
                "-show_data_hash",
                "sha256",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    (stream,) = data["streams"]
    packets = data["packets"]
    if stream["codec_name"] != "aac" or not stream.get("extradata_hash") or not packets:
        raise ValueError("Incomplete AAC metadata")
    return dict(
        config=stream,
        count=len(packets),
        ordered_packet_hash=digest([(p["size"], p["data_hash"]) for p in packets]),
        timing_hash=digest(
            [
                (p["pts"], p["dts"], p["duration"], p.get("side_data_list"))
                for p in packets
            ]
        ),
    )


def roi(rect):
    x, y, r, b = rect
    return np.s_[
        y // SCALE : (b + SCALE - 1) // SCALE, x // SCALE : (r + SCALE - 1) // SCALE
    ]


def totals(tile):
    return np.array(
        [tile.size, tile.sum(dtype=np.int64), np.count_nonzero(tile > 12)],
        dtype=np.int64,
    )


def summary(records):
    indices = np.asarray([i for i, _ in records])
    rows = np.stack([r for _, r in records])
    count, total, changed = rows.sum(axis=0)
    per_frame = rows[:, 1] / rows[:, 0]
    return dict(
        frames=len(rows),
        mean_abs_delta=round(float(total / count), 5),
        pct_above_12=round(100 * float(changed / count), 5),
        frames_above_12=int((rows[:, 2] > 0).sum()),
        worst_frame=int(indices[per_frame.argmax()]),
        max_frame_mean=round(float(per_frame.max()), 5),
    )


def picture(old, new, fmt, old_boxes, new_boxes):
    w, h = (d // SCALE for d in v9.SIZES[fmt])
    filt = f"[0:v][1:v]blend=all_mode=difference:shortest=1:repeatlast=0,scale={w}:{h}:flags=area"
    cmd = v9.BASE + [
        "-v",
        "error",
        "-i",
        str(old),
        "-threads",
        "2",
        "-i",
        str(new),
        "-filter_complex_threads",
        "2",
        "-filter_complex",
        filt,
        "-an",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "yuv444p",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-",
    ]
    leads = {i: mode for start, end, mode, *_ in LEADS for i in range(start, end)}
    inside = defaultdict(list)
    outside = defaultdict(list)
    other = defaultdict(list)
    n = 0
    changed_layout = []
    with tempfile.TemporaryFile() as log, subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=log
    ) as proc:
        try:
            while data := proc.stdout.read(w * h * 3):
                delta = np.frombuffer(data, np.uint8).reshape(3, h, w).max(axis=0)
                a, b = old_boxes[n], new_boxes[n]
                u, v = a["mascot"], b["mascot"]
                if u != v:
                    box = [
                        min(u[0], v[0]),
                        min(u[1], v[1]),
                        max(u[2], v[2]),
                        max(u[3], v[3]),
                    ]
                else:
                    box = u
                active = totals(delta[roi(box)])
                rest = totals(delta) - active
                lead = n in leads
                mode = leads[n] if lead else SHOTS[bisect.bisect_right(v9.CUTS, n) - 1]
                for label in (
                    "all",
                    "lead" if lead else "outside_lead",
                    ("lead:" if lead else "small:") + mode,
                ):
                    inside[label].append((n, active))
                    outside[label].append((n, rest))
                for key, rect in a.items():
                    if key == "mascot":
                        continue
                    if b.get(key) != rect:
                        changed_layout.append([n, key])
                    other[key].append((n, totals(delta[roi(rect)])))
                n += 1
        finally:
            proc.stdout.close()
            rc = proc.wait()
        if rc:
            log.seek(0)
            raise ValueError(log.read().decode(errors="replace")[-600:])
    if n != N:
        raise ValueError(f"Compared {n} frames, expected {N}")
    groups = {
        k: dict(mascot=summary(rows), outside_mascot=summary(outside[k]))
        for k, rows in inside.items()
    }
    return dict(
        compared_frames=n,
        regions=groups,
        reference_elements={k: summary(rows) for k, rows in other.items()},
        layout_changes=len(changed_layout),
        first_layout_changes=changed_layout[:10],
    )


def inspect(root, prior, fmt):
    kind = KINDS[fmt]
    old = prior / f"Oxy_V10_{kind}_{fmt}.mp4"
    new = root / f"Oxy_V12_{kind}_{fmt}.mp4"
    report = v9.audit(new)
    geometry = v9.geometry(root / fmt / "boxes.json")
    result = dict(file=new.name, reference=old.name, checks={}, warnings=[], errors=[])
    try:
        before, after = aac(old), aac(new)
        result.update(
            reference_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),
            reference_aac=before,
            new_aac=after,
        )
        checks = result["checks"]
        checks.update(
            audio_packets_identical=before["ordered_packet_hash"]
            == after["ordered_packet_hash"]
            and before["count"] == after["count"],
            audio_config_identical=before["config"] == after["config"],
            audio_timing_identical=before["timing_hash"] == after["timing_hash"],
        )
        old_boxes, new_boxes = [
            json.loads((p / fmt / "boxes.json").read_text()) for p in (prior, root)
        ]
        if len(old_boxes) != N or len(new_boxes) != N:
            raise ValueError("Expected 2100 geometry records per render")
        diff = picture(old, new, fmt, old_boxes, new_boxes)
        result["picture"] = diff
        regions = diff["regions"]
        checks["all_four_leads_changed"] = all(
            regions["lead:" + k]["mascot"]["frames_above_12"] > 0
            for _, _, k, *_ in LEADS
        )
        checks["small_mascot_changed"] = (
            regions["outside_lead"]["mascot"]["frames_above_12"] > 0
        )
        if diff["layout_changes"]:
            result["warnings"].append("non_mascot_layout_changes")
        for k, r in regions.items():
            if k.startswith("small:") and r["mascot"]["frames_above_12"] == 0:
                result["warnings"].append(k + " no significant actor change")
            if ":" in k and r["outside_mascot"]["max_frame_mean"] > 1:
                result["warnings"].append(k + " review outside mascot")
    except Exception as exc:
        result["errors"].append(f"{type(exc).__name__}: {exc}")
    result["errors"] += [k for k, v in result["checks"].items() if not v]
    return report, geometry, result


def run(root, prior):
    dest = root / "measurements.json"
    if root == prior:
        raise ValueError("Use distinct V12 and V10 directories")
    report = dict(
        status="HOLD",
        publish=False,
        errors=["incomplete audit"],
        hold_reasons=[
            "VO, intelligibility and cue alignment unverified",
            "Manual animation and device review pending",
        ],
    )
    dest.write_text(json.dumps(report))
    files = {}
    geometry = {}
    comparisons = {}
    errors = []
    warnings = []
    with ThreadPoolExecutor(2) as pool:
        jobs = {k: pool.submit(inspect, root, prior, k) for k in KINDS}
        for fmt, job in jobs.items():
            file, layout, comp = job.result()
            files[comp["file"]] = file
            geometry[fmt] = layout
            comparisons[fmt] = comp
            errors.extend(
                f"{fmt}: {msg}" for obj in (file, layout, comp) for msg in obj["errors"]
            )
            warnings.extend(f"{fmt}: {msg}" for msg in comp["warnings"])
    report.update(
        files=files,
        geometry=geometry,
        comparisons=comparisons,
        errors=errors,
        warnings=warnings,
        checked_at=datetime.now(timezone.utc).isoformat(),
        ffmpeg=subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[
            0
        ],
        lead_frames=[dict(start=s, end_exclusive=e, mode=k) for s, e, k, *_ in LEADS],
        method=dict(
            technical="audit9 full decode, 2100 frames at 30 Hz, AAC stereo 48 kHz, -16 to -14 LUFS, <=-1 dBTP. Black 98% below Y=23. Freeze -100 dB / 0.5 s, low-motion review -60 dB. Scene scores >0.25 at width 180.",
            audio="FFprobe SHA256 and byte count per ordered AAC packet, compared separately from timestamps, priming/discard metadata and codec configuration.",
            visual="Absolute full-size decoded YUV differences before 4x4 area reduction. Use maximum channel difference per cell. Compare mascot bounding rectangle (union of V10 and V12 boxes rounded outward) and remainder. Reference elements use V10 boxes. Values above 12 indicate visible change candidates. Lossy re-encoding can change unrelated pixels. Outside-actor frame mean >1 prompts review, not proof of a design change. Zero-based frame numbers.",
            geometry="board.check on each V12 record. Boxes are renderer metadata, not pixel segmentation.",
        ),
    )
    dest.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(
        json.dumps(
            dict(
                status="HOLD",
                checks={k: r["checks"] for k, r in comparisons.items()},
                errors=errors[:10],
                warnings=warnings[:10],
            )
        )
    )
    return int(bool(errors))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/audit12.py v12 v10")
    sys.exit(run(*(Path(x).resolve() for x in sys.argv[1:])))
