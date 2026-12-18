"""Oxygen 70s A/B sound direction. Extend mix.py and the V7 scene events.

python studio/v8/sound9.py v9 [--variant A] [--aligned-vo aligned.wav]
The optional WAV must be real, already aligned, 70 s PCM16 mono/stereo at 48 kHz.
Never stretch or synthesize speech. The VO slot stays empty by default.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np

if __package__:
    from . import mix
else:
    import mix

SR, FPS, N = mix.SR, mix.FPS, 70 * mix.SR
axis, env, wind, place = mix.axis, mix.env, mix.wind, mix.place
BPM = {"A": (110, 112, 120, 110), "B": (120, 128, 140, 116)}
WHY = {
    "flame_dwindle": "Lửa yếu dần rồi tắt khi mất oxy.",
    "coast": "Động cơ hụt hơi, pít-tông dừng lại.",
    "pressure_drop": "Kim đồng hồ lùi khi áp suất giảm.",
    "inhale": "Luồng khí vẫn vào phổi.",
    "pulse": "Hai nhịp tim dẫn mắt theo hồng cầu.",
    "bubble": "Bọt khí nổi lên trong ly nước.",
    "oxygen_swell": "Các phân tử oxy xuất hiện trở lại.",
    "kindle": "Châm lửa vào bấc nến.",
    "puff": "Cuối cùng mới thổi nến.",
}
SCENES = {
    "engine": "Từ nến sang buồng đốt.",
    "pressure": "Chuyển điểm nhìn sang đồng hồ.",
    "lungs": "Từ áp suất sang luồng khí trong phổi.",
    "blood": "Đi sâu vào dòng máu.",
    "sky": "Mở rộng từ cơ thể ra bầu trời.",
    "water": "Từ bầu trời xuống cốc nước.",
    "return": "Quay ra toàn cảnh Trái Đất.",
    "limits": "Trở về chiếc bánh lúc mở đầu.",
}
REASONS = (
    "Đặt câu hỏi khi nến còn cháy.",
    "Theo dõi cơ chế mất oxy.",
    "Tăng nhịp qua các kết quả bất ngờ.",
    "Trở về giai điệu sinh nhật và kết câu.",
)


def placements():
    shots, start = [], 0
    for key, sec, beat, *_ in mix.v7.SCORE:
        shots.append(dict(id=key, start=start, end=start + sec, events={"beat": beat}))
        start += sec
    if start != 70:
        raise ValueError("Re-spot the revised cut before mixing")
    return mix.v7.arrange(dict(shots=shots, audio={}))["shots"]


def cue(bus, asset, at, dur, db, fades, reason, priority, **extra):
    return dict(
        bus=bus,
        asset_id=asset,
        timestamp=round(at, 5),
        duration=round(dur, 5),
        gain_db=db,
        fade_in=fades[0],
        fade_out=fades[1],
        semantic_reason=reason,
        priority=priority,
        **extra
    )


def gain(db):
    return 10 ** (db / 20)


def music(variant, starts, sheet):
    y = np.zeros((N, 2), np.float32)
    rng = np.random.default_rng(910)
    busy = variant == "B"
    for act, (scene, mood, _, progression) in enumerate(mix.ACTS):
        a = starts[scene]
        b = starts[mix.ACTS[act + 1][0]] if act < 3 else 70
        bpm = BPM[variant][act]
        beat = 60 / bpm
        sheet.append(
            cue(
                "BGM",
                mood,
                a,
                b - a,
                0,
                (0.4, 0.4),
                REASONS[act],
                3,
                bpm=bpm,
                scene=scene,
                crossfade=0.8,
            )
        )
        chords = progression.split()
        for bar, pos in enumerate(np.arange(a, b - 0.1, 4 * beat)):
            length = min(b - pos, beat * 4)
            end = act == 3 and pos >= 66.5
            root, *notes = mix.v7.CHORDS["D" if end else chords[bar % len(chords)]]
            mix.pad(y, pos, notes, length, act, rng)
            if act in (1, 2) or (act == 3 and bar == 0):
                place(y, pos + 0.082, mix.bass(root, min(length, beat * 2)) * 0.73)
            for k in range(8):
                at = pos + k * beat / 2
                if at > b - 0.09 or 32.95 < at < 34.35 or 67.28 < at < 68.11:
                    continue
                if (act in (1, 2) or busy and act == 0) and k in (
                    (0, 3, 6) if busy else (0, 4) if act == 2 else (0,)
                ):
                    place(y, at, mix.kick(rng) * (0.72 if busy else 0.54))
                if busy and act in (1, 2):
                    if k in (2, 6):
                        place(y, at, mix.rim(rng) * 0.52, 0.13 * (-1) ** bar)
                    if k % 2:
                        t = axis(0.09)
                        place(
                            y,
                            at,
                            0.013
                            * wind(t, rng, 6030, 1420)
                            * env(t, 0.002, 0.045)
                            * np.exp(-39 * t),
                            0.36 * (-1) ** bar,
                        )
                    if k == 5:
                        place(y, at, mix.bass(root + 7, beat * 0.78) * 0.75)
                if k in (
                    (0, 2, 3, 5, 7) if busy else (0, 3, 6) if act == 2 else (0, 5)
                ):
                    # Call and answer, with the first V7 chord returning under the candle.
                    p = notes[(k + bar) % 3] + (12 if k == 3 else 0)
                    if act == 0 and bar == 0 or end:
                        p = {0: 62, 2: 64, 3: 69, 5: 66, 7: 74}.get(k, p)
                    place(
                        y,
                        at,
                        mix.pulse(p, 0.61 if busy else 0.94, 0.1 if k == 0 else 0.069),
                        0.29 * (-1) ** (k + bar),
                    )
    dry = y.copy()
    for sec, level in ((0.047, 0.09), (0.138, 0.06), (0.213, 0.04)):
        j = round(sec * SR)
        y[j:] += dry[:-j, ::-1] * level
    # Room for the key question, with a deliberate dip before the flame returns.
    for a, b, depth in [(7.64, 8.77, 0.73), (57.75, 58.62, 0.65), (66.99, 68.22, 0.78)]:
        y[round(a * SR) : round(b * SR)] *= (1 - depth * env(axis(b - a), 0.18, 0.23))[
            :, None
        ]
    y[:960] *= np.linspace(0, 1, 960)[:, None]
    y[-SR:] *= np.linspace(1, 0, SR)[:, None] ** 2
    return y


def ambience(sheet):
    rng = np.random.default_rng(911)
    y = np.zeros((N, 2), np.float32)
    for key, a, b, hz, why in [
        ("room", 0, 7.3, 320, "Không khí căn phòng sinh nhật."),
        ("street", 11.85, 17.97, 185, "Tiếng đường phố sau cửa sổ."),
        ("open_air", 39, 45.13, 1040, "Mở ra không gian ngoài trời."),
        ("room_return", 58, 70, 320, "Trở lại cùng căn phòng sinh nhật."),
    ]:
        t = axis(b - a)
        for pan in (-0.64, 0.64):
            tone = wind(t, rng, hz, 0.58 * hz) * (0.8 + 0.16 * np.sin(2 * t + pan))
            place(y, a, gain(-47) * tone * env(t, 0.55, 0.72), pan)
        sheet.append(cue("ambience", key, a, b - a, -47, (0.55, 0.72), why, 4))
    return y


def effects(variant, shots, sheet):
    rng = np.random.default_rng(912)
    y = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)

    def event(
        asset,
        at,
        sound,
        db,
        reason,
        scene,
        fade=(0.003, 0.014),
        center=None,
        priority=2,
        pan=0,
    ):
        t = axis(len(sound) / SR)
        z = gain(db) * sound * env(t, *fade)
        sync = at if center is None else center
        if center is None:
            measured = at + np.flatnonzero(abs(z) > 0.001)[0] / SR
        else:
            # Maximum 10 ms energy, independent of nominal center.
            w = np.convolve(z * z, np.ones(480), mode="same")
            measured = at + np.argmax(w) / SR
        frame = round(sync * FPS)
        actual = round(measured * FPS)
        if abs(actual - frame) > 2 or at < 0 or at + len(z) / SR > 70:
            raise ValueError("SFX timing " + asset)
        place(y, at, z, pan)
        sheet.append(
            cue(
                "SFX",
                asset,
                at,
                len(z) / SR,
                db,
                fade,
                reason,
                priority,
                scene=scene,
                frame=frame,
                measured_frame=actual,
                sync="onset" if center is None else "peak",
            )
        )
        if priority == 1:
            mix.v7.add(
                duck, at - 0.055, -0.33 * env(axis(len(t) / SR + 0.26), 0.075, 0.24)
            )

    for shot in shots:
        key = shot["id"]
        for c in shot["sfx"]:
            asset = c["kind"]
            event(
                asset,
                shot["start"] + c["at"],
                mix.v7.foley(asset, axis(c["duration"]), rng),
                5 if asset in ("coast", "pulse") else 2,
                WHY[asset],
                key,
                priority=1,
            )
    # V8 transition sounds shortened, with intentional rests at match cuts.
    for shot in shots:
        key = shot["id"]
        if (
            key not in ("engine", "lungs", "sky", "return")
            or variant == "A"
            and key == "lungs"
        ):
            continue
        kind, old, pan, level = mix.MOVES[key]
        d = round(old * 0.69, 3)
        t = axis(d)
        u = t / d
        mid = np.sin(np.pi * u) ** 3
        center = {"focus": 750, "punch": 1340, "whip": 2650, "air": 1900, "lift": 3200}[
            kind
        ]
        z = (
            0.043
            * level
            * mid
            * (
                mid * wind(t, rng, center, center * 0.48)
                + (1 - mid) * wind(t, rng, 360, 218)
            )
        )
        cut = shot["start"]
        event(
            kind + "_" + key,
            cut - d / 2,
            z,
            -1,
            SCENES[key],
            key,
            (0.012, 0.012),
            center=cut,
            pan=pan * np.tanh(5 * (u - 0.5)),
        )
    # Hook, and a short swell resolving exactly on the return of oxygen.
    t = axis(0.205)
    event(
        "question",
        0.4,
        0.096 * np.sin(mix.TAU * t * (229 + 516 * t)) * np.exp(-15 * t),
        -2,
        "Nhấn câu hỏi trước lúc thổi nến.",
        "hook",
    )
    t = axis(0.84)
    event(
        "lead_return",
        51.26,
        0.031 * wind(t, rng, 1160, 680) * (0.24 + 0.76 * t / 0.84),
        -1,
        "Lấy đà trước khi oxy quay lại.",
        "return",
        (0.07, 0.07),
    )
    if variant == "B":
        event(
            "cake",
            3.7,
            mix.pulse(67, 0.143, 0.097),
            -1,
            "Bánh sinh nhật hiện ra.",
            "hook",
        )
        t = axis(0.18)
        event(
            "surprise",
            10.1,
            0.075 * np.sin(mix.TAU * t * (308 + 1050 * t)) * env(t, 0.005, 0.14),
            -1,
            "Giật mình khi nhìn khói.",
            "fire",
        )
        t = axis(0.213)
        event(
            "piston_stop",
            15,
            0.105
            * (np.sin(mix.TAU * 171 * t) + 0.33 * wind(t, rng, 1300, 530))
            * np.exp(-24 * t),
            0,
            "Pít-tông ngừng chuyển động.",
            "engine",
        )
        t = axis(0.117)
        event(
            "dial",
            20.067,
            0.088 * np.sin(mix.TAU * t * (614 - 660 * t)) * np.exp(-25 * t),
            -2,
            "Đồng hồ chỉ còn 79%.",
            "pressure",
        )
        t = axis(0.43)
        event(
            "ear",
            22.4,
            0.024 * np.sin(mix.TAU * t * (996 - 68 * t)) * env(t, 0.047, 0.32),
            -2,
            "Minh họa cảm giác ù tai.",
            "pressure",
        )
        t = axis(0.139)
        event(
            "glance",
            68.2,
            0.085 * np.sin(mix.TAU * t * (463 - 910 * t)) * np.exp(-21 * t),
            -1,
            "Cục Lạ liếc mắt sau khi thổi.",
            "ending",
        )
    return y, duck


def read(path):
    with wave.open(str(path), "rb") as f:
        if (
            f.getnframes() != N
            or f.getsampwidth() != 2
            or f.getframerate() != SR
            or f.getnchannels() not in (1, 2)
        ):
            raise ValueError("Expected aligned 70 s 48 kHz PCM16")
        x = np.frombuffer(f.readframes(N), "<i2").reshape(N, f.getnchannels()) / 32768
        return np.broadcast_to(x, (N, 2))


def voice(path, sheet):
    v = read(path)
    rms = np.sqrt(np.mean(v.reshape(-1, 480, 2) ** 2, axis=(1, 2)))
    if max(rms) < 0.01 or abs(v).max() >= 0.999:
        raise ValueError("Silence or clipped VO")
    # 10 ms analysis blocks, smooth gain interpolation, 30/350 ms attack/release.
    d = 0
    control = []
    for val in rms:
        target = float(val > 0.008)
        d = target + (d - target) * np.exp(-0.01 / (0.03 if target > d else 0.35))
        control.append(d)
    duck = gain(-4 * np.interp(np.arange(N) / 480, np.arange(len(control)), control))
    sheet.append(
        cue(
            "VO",
            "aligned_wav",
            0,
            70,
            0,
            (0, 0),
            "Lời đã căn theo hình.",
            1,
            sha256=sha(path),
        )
    )
    return v, duck, np.sqrt(np.mean(rms[rms > 0.008] ** 2))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def measure(path):
    p = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-i",
            str(path),
            "-af",
            "loudnorm=I=-15:TP=-1:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = json.loads(p.stderr[p.stderr.rindex("{") : p.stderr.rindex("}") + 1])
    return {k: float(m[k]) for k in ("input_i", "input_tp", "input_lra")}


def build(root, variant="A", vo=None):
    out = Path(root) / variant
    out.mkdir(parents=True, exist_ok=True)
    sheet = []
    shots = placements()
    bgm = music(variant, {s["id"]: s["start"] for s in shots}, sheet)
    amb = ambience(sheet)
    sfx, duck = effects(variant, shots, sheet)
    bgm *= duck[:, None]
    files = ["bgm.wav", "sfx.wav", "ambience.wav", "mix.wav"]
    if vo is not None:
        v, sidechain, rms = voice(vo, sheet)
        bgm *= ((0.22 * rms / np.sqrt(np.mean(bgm**2))) * sidechain)[:, None]
        sfx *= 0.38 * abs(v).max() / abs(sfx).max()
        amb *= min(1, 0.04 * rms / np.sqrt(np.mean(amb**2)))
        mix.write(out / "vo.wav", v)
        files.append("vo.wav")
    else:
        if (out / "vo.wav").exists():
            raise ValueError("Use a separate directory for unvoiced mixes")
        v = 0
    for f, y in zip(files, (bgm, sfx, amb)):
        mix.write(out / f, y)
    mix.master(out, bgm + sfx + amb + v)
    final = out / "mix.wav"
    initial = measure(final)
    correction = min(-15 - initial["input_i"], -2.4 - initial["input_tp"])
    mix.write(final, read(final) * gain(correction))
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        trial = Path(tmp) / "check.m4a"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(final),
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(trial),
            ],
            check=True,
        )
        qc = {"wav": measure(final), "aac192": measure(trial)}
    if any(abs(m["input_i"] + 15) > 1 or m["input_tp"] > -1 for m in qc.values()):
        raise ValueError(qc)
    count = sum(c["bus"] == "SFX" for c in sheet)
    report = dict(
        status="HOLD",
        variant=variant,
        preferred=variant == "A",
        duration=70,
        channels=2,
        fps=FPS,
        sample_rate=SR,
        voice_present=vo is not None,
        vo_bus="vo.wav" if vo else None,
        voice_duck_db=4 if vo else 0,
        voice_alignment="external, unverified" if vo else None,
        source="Original V7/V8 synthetic instruments, Foley and V9 arrangement. No samples.",
        notes="Seconds, zero-based frames. Cue gains before bus automation and mastering. Priority 1 is highest.",
        qc=qc,
        master_trim_db=correction,
        sfx_count=count,
        sfx_per_minute=round(count * 60 / 70, 2),
        files_sha256={f: sha(out / f) for f in files},
        cues=sorted(sheet, key=lambda c: c["timestamp"]),
    )
    (out / "events.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(variant, count, qc, report["files_sha256"]["mix.wav"], flush=True)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--variant", choices=("A", "B"))
    p.add_argument("--aligned-vo", type=Path)
    args = p.parse_args()
    for variant in ([args.variant] if args.variant else ["A", "B"]):
        build(args.root, variant, args.aligned_vo)
