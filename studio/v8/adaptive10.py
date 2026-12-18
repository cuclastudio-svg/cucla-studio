"""Music Director 1.0. Render original, editable stems against a locked story clock."""

import json, math, hashlib
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import instruments10 as ins

SR = 48000
STEMS = ("percussion", "bass", "melody", "atmosphere")
ROLE = {
    "hook": 0.79,
    "context": 0.48,
    "evidence": 0.46,
    "contrast": 0.67,
    "reveal": 0.80,
    "explanation": 0.46,
    "resolution": 0.54,
    "cta": 0.39,
}
# Bass and upper voicings in D minor. Two common tones smooth most changes.
HARMONY = {
    "i": (38, 53, 57, 60, 64),
    "vi": (34, 53, 57, 60, 62),
    "iv": (31, 53, 58, 62, 69),
    "III": (29, 52, 57, 60, 67),
    "v": (33, 55, 60, 64, 69),
    "VII": (36, 52, 55, 62, 67),
    "V": (33, 55, 58, 61, 64),
    "sus": (33, 55, 57, 62, 64),
    "ii": (40, 55, 58, 62, 65),
}
PATHS = {
    "hook": ["i", "vi", "iv", "sus"],
    "context": ["i", "VII", "vi", "v", "iv", "III", "ii", "sus"],
    "evidence": ["vi", "VII", "i", "v", "vi", "iv", "sus", "i"],
    "contrast": ["iv", "vi", "i", "VII", "iv", "ii", "sus", "V"],
    "reveal": ["i", "vi", "III", "VII", "iv", "i", "vi", "sus"],
    "explanation": ["III", "VII", "vi", "i", "iv", "III", "vi", "v"],
    "resolution": ["vi", "VII", "III", "i", "iv", "VII", "vi", "i"],
    "cta": ["i"],
}
PRESETS = (
    "cinematic_electronic",
    "luxury_minimal_techno",
    "investigative_thriller",
    "orchestral_hybrid",
)


def save(path, obj):
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rms(x):
    return float(np.sqrt(np.mean(x * x, dtype=np.float64) + 1e-15))


def validate(seg, duration):
    end = 0
    if not seg or not math.isfinite(duration) or duration < 2:
        raise ValueError("Missing duration or storyboard")
    for s in seg:
        a, b = float(s["start"]), float(s["end"])
        if not (
            math.isfinite(a + b)
            and b > a >= 0
            and abs(a - end) < 1 / SR
            and s["role"] in ROLE
            and 0 <= s.get("complexity", 0) <= 1
        ):
            raise ValueError("Invalid segment or overlap")
        end = b
    if abs(end - duration) > 1 / SR:
        raise ValueError("Timeline must cover output")


def duck(voice, n):
    if voice is None:
        return np.ones(n, np.float32)
    v = np.asarray(voice, np.float32)
    if v.ndim == 2:
        v = v.mean(1)
    if v.shape != (n,) or not np.isfinite(v).all() or rms(v) < 1e-5:
        raise ValueError("Invalid aligned voice")
    # 10 ms RMS, 30 ms look-ahead, 45 ms attack and 265 ms release.
    env = np.sqrt((np.pad(v, (0, (-n) % 480)).reshape(-1, 480) ** 2).mean(1))
    target = np.clip((env / max(0.0005, np.percentile(env, 83)) - 0.042) * 5, 0, 1)
    x = 0.0
    g = []
    for j in range(len(env)):
        y = float(target[j : j + 4].max())
        x = y + (x - y) * math.exp(-0.01 / (0.045 if y > x else 0.265))
        g.append(10 ** (-6 * x / 20))
    return np.interp(np.arange(n) / 480, np.arange(len(g)), g).astype(np.float32)


def plan(segments, variant):
    result = []
    last = -100
    fast = variant == "B"
    for item in segments:
        s = dict(item)
        role = s["role"]
        complexity = s.get("complexity", 0)
        energy = max(
            0.26, min(0.94, ROLE[role] + (0.09 if fast else -0.02) - 0.23 * complexity)
        )
        if "energy" in s:
            energy = float(s["energy"])
        if not 0 <= energy <= 1:
            raise ValueError("energy")
        palette = (
            s.get("palette")
            or {
                "macro": PRESETS[3],
                "investigation": PRESETS[2],
                "technology": PRESETS[1],
            }.get(s.get("mood"))
            or (
                PRESETS[2] if role == "contrast" else PRESETS[1] if fast else PRESETS[0]
            )
        )
        if palette not in PRESETS:
            raise ValueError("palette")
        # Change tempo at a section boundary, without moving picture or narration.
        if (
            s["start"] - last >= 9
            or s.get("tempo_change")
            or role in ("resolution", "cta")
        ):
            bpm = int(
                s.get(
                    "bpm",
                    (138 if fast else 124)
                    + {
                        "contrast": 6,
                        "reveal": 8,
                        "evidence": -4,
                        "resolution": -4,
                        "cta": -4,
                        "explanation": -4,
                    }.get(role, 0),
                )
            )
            last = s["start"]
        if not 76 <= bpm <= 164:
            raise ValueError("bpm")
        result.append(dict(s, energy=round(energy, 3), palette=palette, bpm=bpm))
    return result


def score(
    root,
    duration,
    segments,
    *,
    brand="stagwarh",
    variant="B",
    impacts=(),
    sync=(),
    voice=None,
    seed=12
):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if variant not in ("A", "B") or brand not in ("stagwarh", "cucla"):
        raise ValueError("Unsupported profile")
    validate(segments, duration)
    if any(not 0 <= a < duration for a in [*impacts, *sync]):
        raise ValueError("event time")
    fast = variant == "B"
    cl = brand == "cucla"
    n = round(duration * SR)
    tracks = {k: np.zeros((n, 2), np.float32) for k in STEMS}
    rng = np.random.default_rng(seed)
    seg = plan(segments, variant)
    starts = [a["start"] for a in seg]

    def at(t):
        return seg[max(0, bisect_right(starts, t + 1e-8) - 1)]

    def room(t, margin=0.118):
        return not any(abs(t - m) < margin for m in impacts)

    offset = -3 if cl else 0
    motif = [71, 73, 78, 74] if cl else [74, 69, 76, 77]
    rhythm = [0, 0.50, 0.875, 1.5] if cl else [0, 0.75, 1.5, 2]
    cues = []
    grid = []
    bars = []
    energy = []

    @lru_cache(104)
    def play(kind, key, d, sid):
        return ins.note(kind, key, d, sid)

    def add(bus, kind, t, key, d, gain, pan=0, why="groove"):
        if t >= duration - 0.025 or t < 0 or gain <= 0.0001:
            return
        start = round(t * SR)
        d = round(d, 3)
        k = int(rng.integers(4)) if kind not in ("bass", "kick") else 0
        sid = seed * 8 + k
        wave = play(kind, key, d, sid)
        length = min(len(wave), n - start)
        tracks[bus][start : start + length] += (
            wave[:length] * np.array([1 - pan, 1 + pan], np.float32) ** 0.5 * gain
        )
        cues.append(
            dict(
                stem=bus,
                asset_id=kind,
                midi=key,
                at=round(t, 6),
                duration=round(length / SR, 5),
                gain=round(gain, 5),
                pan=round(pan, 3),
                seed=sid,
                reason=why,
            )
        )

    def sig(start, scale, vol, tag):
        for j, (k, t) in enumerate(zip(motif, rhythm)):
            add(
                "melody",
                "bell" if j in (0, 3) else "keys",
                start + t * scale,
                k,
                0.96 if j < 3 else 1.75,
                vol * [1, 0.67, 0.82, 0.98][j],
                [-0.10, 0.13, -0.16, 0.04][j],
                tag,
            )

    sig(0.025, 60 / seg[0]["bpm"], 0.133, "signature_open")
    logo = max(0.1, duration - 2.22)
    if duration > 5:
        sig(logo, 0.494 if fast else 0.535, 0.16, "signature_close")
    bar = 0
    t = 0.0
    local = 0
    prior = None
    while t < duration - 0.03:
        s = at(t)
        role = s["role"]
        bpm = s["bpm"]
        bt = 60 / bpm
        e = s["energy"]
        if role != prior:
            local = 0
            prior = role
        rich = s["palette"] == PRESETS[3]
        indigo = s["palette"] == PRESETS[2]
        shortpulse = s["palette"] == PRESETS[1]
        thin = (
            s.get("complexity", 0) > 0.6 or role in ("explanation", "cta") or e < 0.38
        )
        sym = PATHS[role][local % len(PATHS[role])]
        if t + 4 * bt >= logo:
            sym = "i"
        tones = [k + offset for k in HARMONY[sym]]
        rootnote = tones[0] if tones[0] >= 28 else tones[0] + 12
        motif_id = (bar // 3 + len(role) + seed) % 4
        bars.append(
            dict(
                at=round(t, 5),
                bar=bar + 1,
                role=role,
                chord=sym,
                notes=tones,
                bpm=bpm,
                energy=e,
                pattern=motif_id,
                thin=thin,
            )
        )
        for b in range(4):
            if t + b * bt < duration:
                grid.append(round(t + b * bt, 6))
        # Layered harmony. Overlap tails instead of cross-cutting whole files.
        for h, k in enumerate(tones[1:]):
            if h == 3 and thin:
                continue
            kind = "strings" if rich or (h == 2 and (bar // 3) % 2) else "pad"
            add(
                "atmosphere",
                kind,
                t + 0.011 * h,
                k,
                4 * bt + 0.82,
                0.048 * (0.9 + e) * [0.95, 0.75, 0.86, 0.54][h],
                [-0.34, 0.22, 0.08, 0.52][h],
                "harmonic_bed",
            )
        if bar % 4 == 3 and t + 5 * bt < logo and not thin:
            add(
                "atmosphere",
                "swell",
                t + 2 * bt,
                tones[-1],
                2.45 * bt,
                0.051,
                -0.23,
                "phrase_lift",
            )
        if local == 0 and bar > 0 and role in ("reveal", "contrast") and room(t):
            add("percussion", "tom", t, 48 + offset, 0.46, 0.115, 0, "chapter")
        # Groove is articulated in sixteenths. Protect action impacts and speech.
        pat = (
            [0, 4, 8, 12]
            if shortpulse
            else (
                [0, 6, 8, 14]
                if indigo
                else [0, 3, 8, 10] if bar % 4 == 2 else [0, 8, 11]
            )
        )
        if thin:
            pat = [0, 8] if fast else [0]
        if bar % 4 == 3 and not thin:
            pat = pat[:-1] + [13]
        for j in range(16):
            q = t + (j + (0.074 if j % 2 else 0)) * bt / 4
            if q >= logo + 0.05:
                continue
            if j in pat and room(q):
                add(
                    "percussion",
                    "kick",
                    q,
                    rootnote,
                    0.36,
                    (0.20 + 0.2 * e) * (1 if j % 4 == 0 else 0.71),
                )
            if j in ([8] if thin else [4, 12]) and room(q, 0.09):
                add(
                    "percussion",
                    "rim" if thin or bar % 6 < 2 else "snare",
                    q + 0.007,
                    54,
                    0.215,
                    0.08 + 0.092 * e,
                    0.1,
                )
            if (
                j % 4 == 2
                or (j % 4 == 0 and not thin and fast)
                or (j in [7, 15] and bar % 3 == 1)
            ):
                off = j % 4 == 2
                add(
                    "percussion",
                    "hat" if (bar // 3) % 2 == 0 else "shaker",
                    q + rng.uniform(0.001, 0.008),
                    77,
                    0.16 if j == 14 else 0.087,
                    (0.026 + 0.046 * e)
                    * rng.uniform(0.74, 1.13)
                    * (1 if off else 0.54),
                    0.33 if j % 8 == 2 else -0.28,
                )
            if j in (
                [0, 10]
                if thin
                else [[0, 6, 10, 14], [0, 3, 7, 12], [0, 6, 8, 13], [0, 4, 10, 15]][
                    motif_id
                ]
            ) and room(q):
                pitch = rootnote + (
                    12 if j == 14 or j == 3 else 7 if j == 10 and sym != "ii" else 0
                )
                add(
                    "bass",
                    "bass",
                    q + (0.025 if j in pat else 0),
                    pitch,
                    bt * (1.32 if j == 0 else 0.57),
                    0.097 + 0.054 * e,
                )
        # Counterphrase changes contour, register, spacing and articulation.
        seq = [[1, 3, 2, 4, 3], [2, 4, 1, 3, 2], [4, 3, 2, 1, 3], [1, 2, 4, 3, 2]][
            motif_id
        ]
        steps = (
            [2, 10] if thin else [0, 3, 6, 11, 14] if indigo or fast else [0, 6, 9, 14]
        )
        if bar == 0 or (bar % 6 == 5 and not fast):
            steps = []
        for j, step in enumerate(steps):
            q = t + bt * step / 4
            if q >= logo - 0.2 or not room(q, 0.08):
                continue
            pitch = tones[seq[j]] + (12 if (bar % 4 in (0, 1) or j % 2 == 0) else 0)
            add(
                "melody",
                "pluck" if shortpulse or indigo or step % 4 else "keys",
                q,
                pitch,
                bt * (1.2 if step % 4 else 2.38),
                (0.046 + 0.052 * e) * (0.7 if thin else 1) * rng.uniform(0.69, 1.06),
                (-1) ** j * 0.29,
                "answer",
            )
        if bar % 8 == 6 and not thin and t + 4 * bt < logo:
            sig(t, 0.8 * bt, 0.079, "signature_echo")
        t += bt * 4
        bar += 1
        local += 1
    play.cache_clear()

    accents = []
    for j, t in enumerate(sorted(set(sync))):
        if t >= logo or not room(t, 0.115):
            continue
        key = motif[j % 4]
        start = round(t * SR)
        add("melody", "bell", t, key, 0.84, 0.093, 0.17 * (-1) ** j, "sync")
        y = play("bell", key, 0.84, cues[-1]["seed"])
        onset = np.flatnonzero(np.max(abs(y), axis=1) > 0.01)
        shift = int(onset[0]) if len(onset) else 0
        accents.append(
            dict(
                target_s=t,
                frame=round(t * 30),
                onset_frame=round((start + shift) * 30 / SR),
                midi=key,
            )
        )
    # Draw gain lanes in 10 ms blocks. Percussion falls away ahead of key reveals.
    ticks = np.arange(0, n, 480) / SR
    en = np.zeros_like(ticks)
    for a in seg:
        en[ticks >= a["start"]] = a["energy"]
    en = np.convolve(np.pad(en, 17, mode="edge"), np.hanning(35) / 17, "valid")
    space = np.ones_like(en)
    transition = np.ones_like(en)
    for e in impacts:
        space = np.minimum(space, 1 - 0.47 * np.exp(-(((ticks - e) / 0.115) ** 2)))
    for s in seg:
        if s.get("breath", False):
            transition = np.minimum(
                transition,
                np.interp(
                    ticks - s["start"], [-0.66, -0.20, -0.04, 0.3], [1, 0.07, 0.07, 1]
                ),
            )
    main = duck(voice, n)
    for bus, y in tracks.items():
        if bus == "melody":
            # Short, damped ping-pong delay linked to the opening tempo.
            for k, g in [(1, 0.17), (2, 0.095), (3, 0.055)]:
                lag = round(k * SR * 45 / seg[0]["bpm"])
                if lag < n:
                    y[lag:] += g * y[:-lag, ::-1]
        lane = (0.54 + en * 0.65) * space * transition
        if bus == "atmosphere":
            lane = (0.78 + 0.22 * en) * (0.56 + 0.44 * transition)
        if bus == "percussion":
            lane = (0.35 + en * 0.88) * space * transition
        a = np.interp(np.arange(n) / SR, ticks, lane).astype("f")
        if voice is not None and bus in ("melody", "atmosphere"):
            # Keep the presence region free for consonants.
            y -= 0.34 * sosfilt(
                butter(2, [1050, 4100], fs=SR, btype="bandpass", output="sos"),
                y,
                axis=0,
            ).astype("f")
        y *= a[:, None]
        y[:576] *= np.linspace(0, 1, 576)[:, None]
        m = min(n, round(0.61 * SR))
        y[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
    bed = sum(tracks.values())
    gain = min(0.10 / rms(bed), 0.915 / abs(bed).max())
    audio = {}
    for k, y in tracks.items():
        y *= gain * main[:, None]
        wavfile.write(root / (k + ".wav"), SR, y)
        audio[k] = {
            "sha256": sha(root / (k + ".wav")),
            "rms": rms(y),
            "peak": float(abs(y).max()),
        }
    bed = sum(tracks.values())
    if not np.isfinite(bed).all() or rms(bed) < 0.001 or abs(bed).max() >= 1:
        raise ValueError("Invalid audio")
    wavfile.write(root / "music.wav", SR, bed)
    manifest = dict(
        schema_version="1.0",
        music_director=dict(
            brand=brand,
            variant=variant,
            role="Music Director & Composer",
            duration=duration,
            seed=seed,
            key="B minor" if cl else "D minor",
            signature_midi=motif,
            signature_beats=rhythm,
            sr=SR,
            stems=audio,
            segments=seg,
            bars=bars,
            beat_grid_s=grid,
            time_signature="4/4",
            beat_offset_sec=0,
            automation_10hz={
                "energy": en[::10].round(3).tolist(),
                "voice_gain": main[::4800].round(4).tolist(),
                "impact_gain": space[::10].round(4).tolist(),
                "pause_gain": transition[::10].round(4).tolist(),
            },
            sidechain={
                "active": voice is not None,
                "depth_db": 6,
                "attack_ms": 45,
                "release_ms": 265,
            },
            sync_events=accents,
            impact_times=list(impacts),
            target_lufs=-15,
            true_peak_max_dbtp=-1,
            qa_status="HOLD",
        ),
    )
    save(root / "music_plan.json", manifest)
    save(
        root / "cue_sheet.json",
        dict(
            duration=duration,
            cues=sorted(cues, key=lambda s: s["at"]),
            pre_automation_gain=float(gain),
        ),
    )
    save(
        root / "license_manifest.json",
        dict(
            brand=brand,
            source="Original algorithmic composition and synthesized notes. No recording, sample library or third-party music.",
            author=brand + " production team with Codex",
            license="First-party synthesis, no third-party music license required. No Content ID guarantee.",
            third_party_music=[],
            external_downloads=[],
            source_hashes={
                p.name: sha(p) for p in (Path(__file__), Path(ins.__file__))
            },
            audio_sha256=sha(root / "music.wav"),
            scope="Generated score only. Voice, picture and effects are separate.",
            stems=audio,
        ),
    )
    play.cache_clear()
    return bed
