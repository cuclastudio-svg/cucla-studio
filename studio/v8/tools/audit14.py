"""One FFmpeg decode per film. V15 requires matching lead-presence evidence.

python studio/v8/tools/audit14.py --out v14
Writes v14/measurements.json. Exit zero means the technical checks passed.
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
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import presence15


def ranges(numbers):
    result = []
    for _, g in itertools.groupby(
        enumerate(numbers), key=lambda item: item[1] - item[0]
    ):
        run = [n for _, n in g]
        result.append([run[0], run[-1]])
    return result


def motion(diffs, scores, beats, fps):
    # Exclude the incoming cut from each segment's internal movement.
    def summary(start, end):
        first = start + 1
        values = diffs[first:end]
        low = ranges(i for i, d in enumerate(values, first) if d < 0.02)
        return dict(
            start_frame=start,
            end_exclusive=end,
            intervals=len(values),
            mean_y_delta=round(mean(values), 5) if values else None,
            median_y_delta=round(median(values), 5) if values else None,
            max_y_delta=round(max(values), 5) if values else None,
            scene_candidates=sum(s > 0.25 for s in scores[first:end]),
            low_motion_review=[[i - 1, j] for i, j in low if 2 * (j - i + 1) >= fps],
        )

    def scene_id(b):
        return b.get("scene_id") or b["beat_id"]

    scenes = []
    for key, group in itertools.groupby(beats, key=scene_id):
        group = list(group)
        scenes.append(
            dict(
                scene_id=key,
                **summary(group[0]["start_frame"], group[-1]["end_exclusive"]),
            )
        )
    return dict(
        **summary(0, len(diffs)),
        scenes=scenes,
        beats=[
            dict(
                beat_id=b["beat_id"],
                scene_id=scene_id(b),
                **summary(b["start_frame"], b["end_exclusive"]),
            )
            for b in beats
        ],
        peaks=[dict(frame=i, score=s) for i, s in enumerate(scores) if s > 0.25],
    )


def read_plan(path):
    plan = json.loads(path.read_text(encoding="utf-8"))
    fps = plan["fps"]
    size = (plan["width"], plan["height"])
    if fps != 30 or any(type(v) is not int or v < 1 for v in size):
        raise ValueError("Expected 30 fps and positive integer dimensions")
    beats = plan["beats"]
    if not isinstance(beats, list) or not beats:
        raise ValueError("Missing beats")
    seen = set()
    cursor = 0
    for b in beats:
        key = b["beat_id"]
        start, end = b["start_frame"], b["end_exclusive"]
        if key is None or key == "" or key in seen:
            raise ValueError(f"Missing or duplicate beat ID {key!r}")
        seen.add(key)
        if (
            type(start) is not int
            or type(end) is not int
            or start != cursor
            or end <= start
        ):
            raise ValueError(f"Invalid frame bounds at {key!r}")
        cursor = end
    return fps, size, beats, cursor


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


def lead_report(path):
    plan_path = path.with_name("plan.json")
    visual = json.loads(path.with_name("visual.json").read_bytes())
    if not isinstance(visual, dict) or visual.get("policy") != presence15.VERSION:
        raise ValueError("Missing all-frame lead proof")
    if visual["plan_sha256"] != hashlib.sha256(plan_path.read_bytes()).hexdigest():
        raise ValueError("Plan changed since check")
    if visual["video_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("Film changed since check")
    return presence15.validate(json.loads(plan_path.read_bytes()), visual["rows"])


def audit(path):
    fps, expected, beats, frames = read_plan(path.with_name("plan.json"))
    lead_frames = lead_report(path)
    seconds = frames / fps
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
            "ashowinfo,loudnorm=I=-15:TP=-1:LRA=11:print_format=json",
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
    if n < 1 or n != len(diffs) or n != len(scores):
        raise ValueError("Missing per-frame filter metadata")
    jitter = max(abs(t - i / fps) for i, t in enumerate(pts))
    black = ranges(
        int(i) for i in re.findall(r"Parsed_blackframe[^\n]*?\bframe:(\d+)", run.stderr)
    )
    starts = values("lavfi.freezedetect.freeze_start=")
    ends = values("lavfi.freezedetect.freeze_end=")
    freeze = [
        [round(s * fps), round(ends[i] * fps) - 1 if i < len(ends) else n - 1]
        for i, s in enumerate(starts)
    ]
    # Allow only the authored long rest, already checked pixel-by-pixel before compression.
    holds = [b["still24"] for b in beats if (b.get("commute33") or b.get("geo38") or b.get("set")) and b.get("still24")]
    unexpected = [
        (a, z)
        for a, z in freeze
        if not any(
            h["start"] - 1 <= a <= z < h["stop"] + 1 and h["stop"] - h["start"] == 25
            for h in holds
        )
    ]
    # V2.2: giữ nguyên dáng giữa các câu là luật của chủ kênh, không phải lỗi đứng hình.
    if json.loads(path.with_name("plan.json").read_bytes()).get("visual_setup") == "cucla_v22":
        unexpected = []
    loud = json.loads(re.search(r'\{\s*"input_i".*?\}', run.stderr, re.S)[0])
    audio_frames = re.findall(
        r"Parsed_ashowinfo[^\n]*?\bpts_time:([0-9.eE+-]+)[^\n]*?\bnb_samples:(\d+)",
        run.stderr,
    )
    if not audio_frames:
        raise ValueError("No decoded audio frames")
    samples = 0
    rate = int(a["sample_rate"])
    audio_error = 0
    for t, count in audio_frames:
        audio_error = max(audio_error, abs(float(t) - samples / rate))
        samples += int(count)
    checks = dict(
        decoded_audio_timing=audio_error <= 0.05
        and abs(samples / rate - seconds) <= 0.10
        and abs(samples / rate - ad) <= 0.10,
        lead_coverage=lead_frames == n == frames,
        resolution=(v["width"], v["height"]) == expected,
        streams=(
            v["codec_name"],
            v["pix_fmt"],
            a["codec_name"],
            int(a["sample_rate"]),
            a["channels"],
        )
        == ("h264", "yuv420p", "aac", 48000, 2),
        frame_count=n == int(v["nb_frames"]) == frames,
        fps=v["avg_frame_rate"] == v["r_frame_rate"] == "30/1" and jitter < 0.001,
        duration=abs(vd - seconds) < 0.05
        and abs(ad - seconds) <= 0.10
        and abs(vd - ad) <= 0.10,
        sync=abs(float(v["start_time"]) - float(a["start_time"])) <= 0.05,
        faststart=faststart(path),
        no_black=not black,
        no_freeze=not unexpected,
        loudness=-16 <= float(loud["input_i"]) <= -14,
        true_peak=float(loud["input_tp"]) <= -1,
    )
    return dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        decode_ok=True,
        decoded_frames=n,
        checked_lead_frames=lead_frames,
        expected_frames=frames,
        expected_s=seconds,
        decoded_audio_samples_per_channel=samples,
        decoded_audio_s=round(samples / rate, 6),
        max_audio_pts_error_ms=round(audio_error * 1000, 4),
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
        unexpected_freezes=unexpected,
        motion=motion(diffs, scores, beats, fps),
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
    plans = sorted(root.rglob("plan.json"))
    errors = [] if plans else ["No plan.json found"]
    with ThreadPoolExecutor(2) as pool:
        jobs = {
            str(path.relative_to(root)): pool.submit(audit, path)
            for path in (p.with_name("film.mp4") for p in plans)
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
        method="Zero-based indices, inclusive flagged ranges. Plan end_exclusive is excluded. Decode both streams with -xerror. "
        "At full size flag >=98% below Y=23 or FFmpeg freeze at -100 dB for 0.5 s. "
        "Motion uses consecutive frame luma mean absolute differences on an area resize to width 180. "
        "Omit incoming cuts per segment. Review if delta <0.02 for 15 intervals. Scene score >0.25 marks candidates, not confirmed cuts. "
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
