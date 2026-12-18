"""Keep the dialogue, Foley, ambience and image fixed during a music audition."""

from pathlib import Path
import json, subprocess, hashlib
from scipy.io import wavfile
import numpy as np
from adaptive10 import SR, rms, save, sha


def read(p):
    rate, x = wavfile.read(p)
    if rate != SR or x.ndim != 2 or x.shape[1] != 2:
        raise ValueError(f"Expected stereo 48 kHz: {p}")
    if x.dtype == np.int16:
        x = x.astype("f") / 32768
    if not np.isfinite(x).all():
        raise ValueError(p)
    return x.astype("f")


def master(root, name, mix):
    pre = root / (name + "_pre.wav")
    out = root / (name + "_mix.wav")
    wavfile.write(pre, SR, mix.astype("f"))
    # Prefer a constant gain throughout the comparison; cap isolated peaks only if necessary.
    args = [
        "ffmpeg",
        "-y",
        "-v",
        "info",
        "-nostats",
        "-i",
        str(pre),
        "-af",
        "loudnorm=I=-15:TP=-2:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(args, check=True, capture_output=True, text=True).stderr
    info = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    db = -15 - float(info["input_i"])
    peak = db + float(info["input_tp"])
    af = f"volume={db:.6f}dB"
    if peak > -2.3:
        af += ",aresample=192000,alimiter=limit=0.75:attack=4:release=90:level=false:latency=true,aresample=48000"
    af += f",apad=whole_len={len(mix)},atrim=end_sample={len(mix)}"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(pre),
            "-af",
            af,
            "-c:a",
            "pcm_s24le",
            str(out),
        ],
        check=True,
    )
    pre.unlink()
    return dict(
        file=out.name, gain_db=db, limiter=peak > -2.3, sha256=sha(out), pre_master=info
    )


def compare(root, bed, old, common, vo=None, fade=0):
    length = len(bed)
    assert all(x.shape == bed.shape for x in [common, old]) and np.isfinite(bed).all()
    ratio = rms(old) / rms(bed)
    report = dict(
        status="HOLD",
        target_lufs=-15,
        true_peak_limit=-1,
        common_bus_pcm_sha256=hashlib.sha256(common.tobytes()).hexdigest(),
        old_music_rms=rms(old),
        new_pre_gain=ratio,
        voice=vo is not None,
        review={
            "identity": None,
            "groove": None,
            "orchestration": None,
            "development": None,
            "sync": None,
            "intelligibility": None,
        },
        requires=["human listening", "music, sound, visual and factual clearance"],
    )
    for name, music in [("old", old), ("new", bed * ratio)]:
        mix = common + music
        if fade:
            l = round(fade * SR)
            mix[-l:] *= np.cos(np.linspace(0, np.pi / 2, l))[:, None] ** 2
        stats = master(root, name, mix)
        if vo is not None:
            stats["voice_sha256"] = hashlib.sha256(vo.tobytes()).hexdigest()
            stats["voice_over_music_db"] = float(20 * np.log10(rms(vo) / rms(music)))
        report[name] = stats
    save(root / "mix_report.json", report)
    return report


def mux(video, track, dest):
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(video),
            "-i",
            str(track),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        check=True,
    )
