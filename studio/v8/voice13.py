"""Oxygen V13. Offline Voice Director and portable V7 cache.

python studio/v8/voice13.py --timeline ../v12/timeline.json --out ../v13/voice

Optionally restore the verified raw recording on a fresh runner by adding
--restore elio.zip --sha256 DIGEST. Use the independently recorded archive SHA.
The archive contains <request_key>/narration.wav and narration.sha256.
Approval, alignment, and listening results never transfer automatically.
"""

import argparse
from array import array
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED

if __package__:
    from . import voice11 as base
else:
    import voice11 as base

speech, sha = base.speech, base.sha
VERSION = "oxygen.voice.v13"
# These local review notes never enter the TTS prompt. Each anchor identifies
# a point to check against the actual performance, not a fabricated word time.
DIRECTION = {
    "hook": (
        "Tò mò",
        "tự tắt",
        "Hỏi như đang rủ người nghe đoán. Hạ giọng khi nhắm mắt ước.",
        4,
    ),
    "fire": (
        "Bất ngờ",
        "Phụt!",
        "Ngắt gọn ở tiếng tắt nến. Kể chậm lại khi tua thời gian.",
        4,
    ),
    "engine": (
        "Dí dỏm",
        "Bình xăng vẫn đầy",
        "Đặt cái đầy của bình xăng cạnh tiếng máy hụt hơi.",
        3,
    ),
    "pressure": (
        "Giải thích",
        "khoảng hai mươi mốt phần trăm",
        "Nêu rõ điều kiện. Đọc đủ chữ khoảng và đơn vị.",
        4,
    ),
    "lungs": (
        "Hồi hộp",
        "chẳng mang theo chút oxy nào",
        "Nới nhịp khi hít sâu. Dừng nhẹ trước chữ nhưng.",
        3,
    ),
    "blood": (
        "Khám phá",
        "Ngay trong máu.",
        "Chờ một nhịp sau câu hỏi. Đáp gọn rồi giải thích.",
        3,
    ),
    "sky": (
        "Ngạc nhiên",
        "trời vẫn xanh",
        "Nâng nhẹ chữ vẫn, đọc rõ nitơ và tán xạ.",
        3,
    ),
    "water": (
        "Gợi mở",
        "liên kết với hiđrô",
        "Hỏi về ly nước như đang chỉ tay. Tách rõ tên nguyên tố.",
        3,
    ),
    "return": (
        "Nhẹ nhõm",
        "Oxy quay lại.",
        "Lấy lại sinh khí rồi chuyển sang giọng hỏi khi nhớ tới nến.",
        3,
    ),
    "limits": ("Vỡ lẽ", "Bấc nguội rồi", "Chậm lại, nhấn cái bấc đã nguội.", 2),
    "ending": (
        "Tinh nghịch",
        "Thắp nến hai lần, mới được thổi một lần.",
        "Cười nhẹ trong giọng. Ngắt giữa hai lần và một lần.",
        6,
    ),
}
# Full text for a display layer, distinct from the authored in-picture titles.
READINGS = {
    "fire": ("năm giây", "5 giây"),
    "return": ("năm giây", "5 giây"),
    "pressure": ("hai mươi mốt phần trăm", "21%"),
}
RECIPE = dict(
    tempo=1.0,
    sample_rate=24000,
    channel_count=1,
    pcm_bits=16,
    operation="identity",
    revision=1,
)


def encoded(data):
    return (
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode()


def processed_id(key, audio_sha, recipe):
    payload = [VERSION, "processed", key, audio_sha, recipe]
    return sha(json.dumps(payload, sort_keys=True, allow_nan=False).encode())


def layers(doc):
    scenes = base.scene_plan(doc)
    script, display, expression = [], [], []
    for row in scenes:
        sid, text = row["scene_id"], row["text"]
        tone, emphasis, note, count = DIRECTION[sid]
        if len(row["beat_ids"]) != count or emphasis not in text:
            raise ValueError("Review beat map or emphasis for " + sid)
        script.append(dict(scene_id=sid, text=text))
        copy = text
        if sid in READINGS:
            spoken, shown = READINGS[sid]
            if text.count(spoken) != 1:
                raise ValueError("Reading drift in " + sid)
            copy = text.replace(spoken, shown)
        display.append(dict(scene_id=sid, text=copy, beats=[]))
        for name in row["beat_ids"]:
            beat = doc["beats"][int(name[1:]) - 1]
            screen = beat.get("screen_copy")
            if (
                not isinstance(screen, list)
                or not screen
                or not all(isinstance(x, str) for x in screen)
            ):
                raise ValueError("Missing display copy for " + name)
            display[-1]["beats"].append(dict(beat_id=name, screen_copy=screen))
            start, end = beat["start_frame"], beat["end_exclusive"]
            acting = [
                cue[2]
                for cue in doc.get("acting", [])
                if start <= round(cue[0] * base.FPS) < end
            ]
            expression.append(
                dict(
                    beat_id=name,
                    scene_id=sid,
                    start_frame=start,
                    end_exclusive=end,
                    visual_focus=beat["visual_focus"],
                    semantic_role=beat["semantic_role"],
                    acting=acting,
                    scene_tone=tone,
                    scene_emphasis=emphasis,
                    review_note=note,
                    voice_timestamps=None,
                )
            )
    return (
        script,
        display,
        dict(anchor="editorial", fps=base.FPS, applied_to_tts=False, beats=expression),
    )


def inspect_audio(wav, key):
    meta = speech.verify(wav, key)
    if meta.get("api") != "v1beta/interactions":
        raise ValueError("Unverified API provenance")
    with wave.open(str(wav), "rb") as stream:
        pcm = array("h", stream.readframes(stream.getnframes()))
    if sys.byteorder == "big":
        pcm.byteswap()
    low, high = min(pcm), max(pcm)
    if low == high:
        raise ValueError("Constant recording")
    return dict(
        raw_audio_sha256=meta["wav_sha256"],
        sample_rate=24000,
        duration_s=meta["duration"],
        samples=len(pcm),
        peak_pcm=max(abs(low), abs(high)),
        at_full_scale=low == -32768 or high == 32767,
    )


def package(wav, key):
    """A byte-stable, minimal two-file package for the next offline runner."""
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for path in (wav, wav.with_suffix(".sha256")):
            archive.writestr(
                ZipInfo(key + "/" + path.name),
                path.read_bytes(),
                compress_type=ZIP_DEFLATED,
            )
    return buf.getvalue()


def restore_cache(path, digest, key):
    """Allowlist two entries. Never extract archive paths or overwrite existing audio."""
    if path.stat().st_size > 8_000_000:
        raise ValueError("Unexpected voice bundle size")
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError("Voice bundle SHA-256 mismatch")
    base.CACHE.mkdir(parents=True, exist_ok=True)
    dest = base.CACHE / key
    with TemporaryDirectory(dir=base.CACHE) as folder:
        staged = Path(folder) / "verified"
        staged.mkdir()
        with ZipFile(BytesIO(data)) as archive:
            names = {key + "/narration.wav": 5_000_000, key + "/narration.sha256": 8192}
            if sorted(archive.namelist()) != sorted(names):
                raise ValueError("Unexpected cache entries or wrong request")
            for name, limit in names.items():
                if archive.getinfo(name).file_size > limit:
                    raise ValueError("Unexpected WAV or sidecar size")
                (staged / Path(name).name).write_bytes(archive.read(name))
        qa = inspect_audio(staged / "narration.wav", key)
        if dest.exists():
            if inspect_audio(dest / "narration.wav", key) != qa:
                raise ValueError("Conflicting recording for the same request")
            return "CACHE_HIT"
        staged.rename(dest)
    return "RESTORED"


def prepare(timeline, out, *, restore=None, sha256=None):
    if (restore is None) != (sha256 is None):
        raise ValueError("Supply both --restore and an independently recorded --sha256")
    data = Path(timeline).read_bytes()
    script, display, expression = layers(json.loads(data))
    body, key = speech.request_data()
    if "\n".join(r["text"] for r in script) != body["input"][0]["content"][0]["text"]:
        raise ValueError("Elio transcript drift")
    state = restore_cache(Path(restore), sha256, key) if restore else None
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as folder:
        work = Path(folder)
        # V11 default is strictly offline and verifies the shared V7 cache.
        v11 = base.prepare(timeline, work)
        if v11["timeline_sha256"] != sha(data) or v11["request_key"] != key:
            raise ValueError("Voice inputs changed during preflight")
        report = dict(
            case_id="oxygen",
            schema_version=VERSION,
            status="HOLD",
            publish=False,
            voice=speech.VOICE,
            model=speech.MODEL,
            source_run_id=None,
            request_attempts=0,
            accent_verified=False,
            expression_verified=False,
            aligned=False,
            raw_cache_key=key,
            raw_audio_sha256=None,
            processed_audio_sha256=None,
            processing=RECIPE,
            duration_s=None,
            sample_rate=None,
            bundle_sha256=None,
            **{
                k: v11[k]
                for k in (
                    "script_sha256",
                    "profile_sha256",
                    "style_sha256",
                    "timeline_sha256",
                )
            },
        )
        if v11["narration"]:
            wav = base.CACHE / key / "narration.wav"
            report.update(inspect_audio(wav, key))
            state = state or "CACHE_HIT"
            if report["raw_audio_sha256"] != v11["narration"]["wav_sha256"]:
                raise ValueError("Voice changed during preflight")
            # Unmodified tempo. Only the derivative can later be processed.
            track = wav.read_bytes()
            if sha(track) != report["raw_audio_sha256"]:
                raise ValueError("Recording changed during copy")
            (work / "vo.wav").write_bytes(track)
            report["processed_audio_sha256"] = sha(track)
            bundle = package(wav, key)
            (work / "elio.zip").write_bytes(bundle)
            report["bundle_sha256"] = sha(bundle)
        elif any((out / f).exists() for f in ("vo.wav", "elio.zip")):
            raise ValueError(
                "Prior audio exists in output, verify or restore before reuse"
            )
        report["cache_status"] = state or "CACHE_MISS"
        report["processed_cache_key"] = processed_id(
            key, report["raw_audio_sha256"], RECIPE
        )
        qa = dict(
            status="HOLD",
            scene_count=len(script),
            beat_count=len(expression["beats"]),
            speech_equals_request=True,
            request_attempts=0,
            cache_status=report["cache_status"],
            recording_checked=bool(v11["narration"]),
            one_x_listening=False,
            checks_pending=[
                "Đối chiếu từng cụm với lời đọc thực tế và nhịp hình.",
                "Nghe trên điện thoại ở tốc độ gốc. Soát giọng miền Nam, nhịp và chỗ ngắt.",
                "Kiểm tra năm giây, khoảng 21%, nitơ, hiđrô và câu chốt.",
                "Kiểm tra sót lời, lặp lời, tạp âm, méo tiếng và nhạc lấn giọng.",
            ],
        )
        for filename, obj in (
            ("script", script),
            ("display", display),
            ("expression_map", expression),
            ("qa", qa),
        ):
            (work / (filename + ".json")).write_bytes(encoded(obj))
        report["files_sha256"] = {
            p.name: sha(p.read_bytes()) for p in sorted(work.iterdir())
        }
        for file in work.iterdir():
            file.replace(out / file.name)
        manifest = work / "voice_manifest.json"
        manifest.write_bytes(encoded(report))
        manifest.replace(out / manifest.name)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--restore", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    try:
        result = prepare(**vars(args))
    except (OSError, ValueError, KeyError, BadZipFile, wave.Error) as exc:
        parser.exit(1, f"HOLD {exc}\n")
    print("HOLD", result["cache_status"], "0 TTS", args.out / "voice_manifest.json")
