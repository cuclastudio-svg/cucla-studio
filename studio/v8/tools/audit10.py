"""Oxygen V10. Compare the new music and the reference mix on identical video.

Run python tools/audit10.py /absolute/path/to/v10. As in audit9, the exit code
only reflects technical checks. No automated aesthetic or intelligibility grade.
"""

import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, welch
from scipy.spatial.distance import jensenshannon

import audit9 as v9

SR = 48000
KINDS = {"short": "B", "long": "A"}
BANDS = (0, 60, 120, 240, 480, 960, 1920, 3840, 7680, 15000, 24000)
PHONE = (300, 4500)
FLOOR = 1e-16


def db(power):
    return round(10 * math.log10(max(float(power), FLOOR)), 3)


def mean_sq(x):
    return float(np.mean(x * x, dtype=np.float64))


def fold_report(x, mono):
    """Power relative to the mean channel power, not the sum of both channels."""
    left, right = x.T
    lp, rp = mean_sq(left), mean_sq(right)
    ref = (lp + rp) / 2
    mid = mean_sq(mono)
    side = mean_sq((left - right) * 0.5)

    def blocks(signal):
        half = (signal * signal).reshape(-1, SR // 2).mean(axis=1, dtype=np.float64)
        return (half[:-1] + half[1:]) / 2

    stereo_power = (blocks(left) + blocks(right)) / 2
    mono_power = blocks(mono)
    loss = 10 * np.log10(
        np.maximum(mono_power, FLOOR) / np.maximum(stereo_power, FLOOR)
    )
    audible = stereo_power >= 10 ** (-48 / 10)
    active = np.flatnonzero(audible)
    worst = int(active[np.argmin(loss[active])]) if active.size else None
    return dict(
        left_rms_dbfs=db(lp),
        right_rms_dbfs=db(rp),
        lr_correlation=(
            round(float(np.corrcoef(left, right)[0, 1]), 6)
            if left.std() > 0 and right.std() > 0
            else None
        ),
        side_rms_dbfs=db(side),
        mono_rms_dbfs=db(mid),
        mono_peak_dbfs=db(float(np.max(np.abs(mono))) ** 2),
        mono_minus_stereo_db=round(db(mid) - db(ref), 3),
        worst_active_1s_db=round(float(loss[worst]), 3) if worst is not None else None,
        worst_active_1s_start_s=worst / 2 if worst is not None else None,
        cancellation_review=[
            dict(start_s=int(i) / 2, loss_db=round(float(loss[i]), 3))
            for i in np.flatnonzero(audible & (loss < -6))
        ],
    )


def timbre(mono):
    """Compare coarse spectra in consecutive non-overlapping five-second blocks."""
    rows = []
    previous = None
    distances = []
    for t in range(0, v9.DUR, 5):
        chunk = mono[t * SR : (t + 5) * SR]
        f, p = welch(chunk, fs=SR, window="hann", nperseg=4096, noverlap=2048)
        p = p.astype(np.float64)
        profile = np.histogram(f, bins=BANDS, weights=p)[0]
        centroid = None
        distance = None
        proportions = None
        if p.sum() > FLOOR:
            centroid = round(float((f * p).sum() / p.sum()), 1)
            profile /= profile.sum()
            proportions = profile.round(6).tolist()
            if previous is not None:
                distance = round(float(jensenshannon(previous, profile, base=2)), 6)
                distances.append(distance)
            previous = profile
        else:
            previous = None
        rows.append(
            dict(
                start_s=t,
                rms_dbfs=db(mean_sq(chunk)),
                power_centroid_hz=centroid,
                band_power_fractions=proportions,
                js_distance_to_previous=distance,
            )
        )
    return dict(
        band_edges_hz=BANDS,
        windows_5s=rows,
        median_adjacent_js_distance=(
            round(float(np.median(distances)), 6) if distances else None
        ),
    )


def audio_analysis(path):
    raw = subprocess.check_output(
        v9.BASE
        + [
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    )
    # AAC can decode a few extra samples at the end of the container.
    stereo = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)[: SR * v9.DUR]
    if stereo.shape != (SR * v9.DUR, 2) or not np.isfinite(stereo).all():
        raise ValueError("Incomplete or non-finite stereo PCM")
    mono = stereo.mean(axis=1)
    fold = fold_report(stereo, mono)
    filtered = sosfilt(butter(4, PHONE, btype="bandpass", fs=SR, output="sos"), mono)
    phone = dict(
        band_hz=PHONE,
        rms_dbfs=db(mean_sq(filtered)),
        peak_dbfs=db(float(np.max(np.abs(filtered))) ** 2),
        phone_minus_mono_db=round(db(mean_sq(filtered)) - fold["mono_rms_dbfs"], 3),
    )
    return dict(
        samples_per_channel=len(stereo),
        mono_fold=fold,
        phone_band=phone,
        timbre=timbre(mono),
    )


def inspect(path):
    result = v9.audit(path)
    if result.get("decode_ok") and result["checks"]["streams"]:
        try:
            result["audio_analysis"] = audio_analysis(path)
        except Exception as exc:
            result["errors"].append("audio_analysis: " + str(exc))
    return result


def compare(before, after):
    same_keys = (
        "video_sha256",
        "video_config_hash",
        "fps",
        "decoded_frames",
        "resolution",
        "video_s",
    )
    result = dict(
        video_identical=all(
            k in before and before[k] == after.get(k) for k in same_keys
        ),
        audio_different="audio_sha256" in before
        and "audio_sha256" in after
        and before["audio_sha256"] != after["audio_sha256"],
    )
    if all("audio_analysis" in x for x in [before, after]):
        old, new = [x["audio_analysis"] for x in [before, after]]
        result["new_minus_reference"] = {
            "integrated_lu": round(
                float(after["loudnorm_input"]["input_i"])
                - float(before["loudnorm_input"]["input_i"]),
                2,
            ),
            "mono_rms_db": round(
                new["mono_fold"]["mono_rms_dbfs"] - old["mono_fold"]["mono_rms_dbfs"], 3
            ),
            "phone_band_rms_db": round(
                new["phone_band"]["rms_dbfs"] - old["phone_band"]["rms_dbfs"], 3
            ),
            "transients": after["flux"]["transients"] - before["flux"]["transients"],
        }
    return result


def run(root):
    dest = root / "measurements.json"
    report = dict(
        status="HOLD",
        publish=False,
        errors=["incomplete audit"],
        hold_reasons=[
            "No verified VO, voice masking or alignment test",
            "Human music, cue and rights review pending",
            "Phone and headphone listening plus muted visual review pending",
        ],
    )
    dest.write_text(json.dumps(report, indent=2))
    paths = [
        root / f"Oxy_{version}_{kind}_{fmt}.mp4"
        for fmt, kind in KINDS.items()
        for version in ("Ref", "V10")
    ]
    with ThreadPoolExecutor(2) as pool:
        files = {p.name: r for p, r in zip(paths, pool.map(inspect, paths))}
    geometry = {fmt: v9.geometry(root / fmt / "boxes.json") for fmt in KINDS}
    errors = [
        f"{key}: {err}"
        for key, item in {**files, **geometry}.items()
        for err in item["errors"]
    ]
    comparisons = {}
    for fmt, kind in KINDS.items():
        ref, new = [f"Oxy_{version}_{kind}_{fmt}.mp4" for version in ("Ref", "V10")]
        pair = compare(files[ref], files[new])
        pair.update(reference=ref, new=new)
        comparisons[fmt] = pair
        errors.extend(
            f"{fmt}: {key}"
            for key in ("video_identical", "audio_different")
            if not pair[key]
        )
    report.update(
        checked_at=datetime.now(timezone.utc).isoformat(),
        ffmpeg=subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[
            0
        ],
        method=dict(
            streams="audit9 full decode and board.check per recorded frame. Compare compressed video SHA256, codec data, frame count, duration, geometry, frame rate. Require different audio payloads.",
            picture="FFmpeg scene >0.25 at width 180, intervals include endpoints. Black >=98% Y<23. Freeze at -100 dB for 0.5 s, review low motion at -60 dB. Frame ranges inclusive, zero-based.",
            audio="AAC post-encode -16 to -14 LUFS, peak <= -1 dBTP. Mono 22050 Hz spectral flux, Hann 1024 hop 220, positive log1p magnitude change, prominence 1.5 SD with 12-hop separation. Transients include the entire mix.",
            fold="Decoded 48 kHz stereo. Mid=(L+R)/2, side=(L-R)/2. Mono minus stereo compares mid power with average L/R power. Identical channels yield 0 dB, uncorrelated signals about -3 dB. Review loss beyond 6 dB over 1 s with 0.5 s hop at >=-48 dBFS stereo RMS. RMS power floor -160 dBFS.",
            phone="Mono, unnormalized, Butterworth bandpass 300–4500 Hz order 4 per edge. Peak is sample peak. This approximation cannot predict hardware response or intelligibility.",
            timbre="Mono Welch PSD, 4096 Hann with 50% overlap. Jensen-Shannon distance (base 2) between adjacent normalized band power distributions over 5 s. Zero means identical coarse spectra. Includes SFX and ambience, cannot establish loop identity or musical quality.",
        ),
        files=files,
        geometry=geometry,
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
        raise SystemExit("Usage: python tools/audit10.py /path/to/v10")
    sys.exit(run(Path(sys.argv[1]).resolve()))
