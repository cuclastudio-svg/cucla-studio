"""Offline per-story voice package. No synthesis, credentials or inferred speech timing."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import normalize

CONFIG = Path(__file__).resolve().parents[2] / "config/voice.json"
STYLE_SHA = "1400adc8810d30f1b068ad9d60bc6438028c0fd491868e5d0881fedbd74849de"
NOTES = {
    "hook": "Gợi tò mò ngay ở câu đầu. Ngắt nhẹ để người nghe kịp đoán.",
    "setup": "Kể tự nhiên như đang chỉ cho một người bạn xem.",
    "turn": "Đổi nhịp ở chi tiết bất ngờ. Tránh lên giọng quá mức.",
    "detail": "Đọc rõ tên và số liệu. Để người nghe kịp hình dung.",
    "explain": "Chậm lại ở nguyên nhân, nối liền với hệ quả.",
    "payoff": "Ngắt nhẹ trước ý chốt. Kết gọn, có chút tinh nghịch.",
}


def digest(data):
    return sha256(data).hexdigest()


def encoded(data):
    return (
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode()


def elio(transcript, brand=False):
    """Match the V7/V13 content identity exactly, independent of picture and timing."""
    cfg = json.loads(CONFIG.read_bytes())
    if (
        cfg["model"],
        cfg["voice"],
        cfg["temperature"],
        cfg["api_version"],
        digest(cfg["style"].encode()),
    ) != ("gemini-3.8-flash-tts", "Elio", 1, "v1beta", STYLE_SHA):
        raise ValueError("Elio profile changed")
    if brand:
        cfg = dict(
            cfg,
            style=cfg["style"]
            + " Tên riêng Cục Lạ đọc rõ hai tiếng liền mạch. Cục như trong cục đá. Lạ như trong kỳ lạ, dấu nặng, kết thúc ở nguyên âm a, không thêm âm c, k hay ng. Chỉ đọc lời kể.",
        )
    block = dict(
        type="text",
        text=transcript,
        annotations=[dict(type="speech_metadata", style=cfg["style"])],
    )
    body = dict(
        model=cfg["model"],
        input=[dict(type="user_input", content=[block])],
        response_format=dict(type="audio", mime_type="audio/wav"),
        generation_config=dict(speech_config=[dict(voice=cfg["voice"])], temperature=1),
        store=False,
    )
    return cfg, digest(
        json.dumps(["v1beta/interactions", cfg, body], sort_keys=True).encode()
    )


def prepare(plan, out):
    """Write a transcript, display copy, performance guide and HOLD manifest."""
    if plan.get("fps") != 30 or not plan.get("beats"):
        raise ValueError("Expected a nonempty 30 fps story")
    lines, display, notes, seen = [], [], [], set()
    cursor = 0
    for b in plan["beats"]:
        bid, sid, role = b["beat_id"], b["scene_id"], b["role"]
        start, end = b["start_frame"], b["end_exclusive"]
        if (
            not bid
            or bid in seen
            or not sid
            or role not in NOTES
            or type(start) is not int
            or type(end) is not int
            or start != cursor
            or end <= start
        ):
            raise ValueError(f"Invalid beat or frame bounds: {bid}")
        seen.add(bid)
        cursor = end
        line = normalize("NFC", b["spoken"].strip())
        if (
            not line
            or len(line.splitlines()) != 1
            or any(c.isdigit() for c in line)
            or any(c in line for c in "[]<>")
        ):
            raise ValueError(f"Expected one plain line of spoken words: {bid}")
        lines.append(line)
        display.append(
            dict(beat_id=bid, scene_id=sid, copy=b["copy"], caption=b["caption"])
        )
        notes.append(
            dict(
                beat_id=bid,
                scene_id=sid,
                start_frame=start,
                end_exclusive=end,
                role=role,
                energy=b["energy"],
                direction=NOTES[role],
                reaction=b.get("performance", {}).get("comic"),
                delivery=b.get("delivery"),
                hit_frame=b.get("hit_frame"),
            )
        )
    transcript = "\n".join(lines)
    brand = bool(plan.get("geo38") or plan.get("set") or plan.get("thoi41") or plan.get("brand_voice38"))
    cfg, key = elio(transcript, brand)
    files = {
        "transcript.txt": transcript.encode(),
        "style.txt": cfg["style"].encode(),
        "display.json": encoded(display),
        "expression_map.json": encoded(
            dict(anchor="editorial", fps=30, applied_to_tts=False, beats=notes)
        ),
    }
    if brand:
        import re

        cues = []
        for note, line in zip(notes, lines):
            if re.search(r"\bcục\s+lạ(?:c|k|ng)\b", line, re.I):
                raise ValueError("Check spelling of Cục Lạ")
            if "Cục Lạ" in line:
                cues.append(
                    dict(
                        beat_id=note["beat_id"],
                        text=line,
                        count=line.count("Cục Lạ"),
                        request_key=elio(line, True)[1],
                        review="pending",
                    )
                )
        files["pronunciation.json"] = encoded(
            dict(
                status="HOLD", script_sha256=digest(files["transcript.txt"]), cues=cues
            )
        )
    hashes = {name: digest(data) for name, data in files.items()}
    recipe = dict(
        tempo=1.0, operation="identity", sample_rate=24000, channel_count=1, pcm_bits=16
    )
    derivative = digest(
        json.dumps(["voice14.processed", key, recipe], sort_keys=True).encode()
    )
    manifest = dict(
        schema_version="voice.v14",
        status="HOLD",
        publish=False,
        anchor="editorial",
        beat_count=len(lines),
        fps=30,
        picture_frames=cursor,
        model=cfg["model"],
        voice=cfg["voice"],
        temperature=cfg["temperature"],
        api="v1beta/interactions",
        script_sha256=hashes["transcript.txt"],
        style_sha256=hashes["style.txt"],
        request_key=key,
        raw_cache_key=key,
        processing=recipe,
        processed_recipe_key=derivative,
        processed_cache_key=None,
        raw_audio_sha256=None,
        processed_audio_sha256=None,
        request_attempts=0,
        aligned=False,
        accent_verified=False,
        expression_verified=False,
        files_sha256=hashes,
    )
    files["voice_manifest.json"] = encoded(manifest)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as temp:
        for name, data in files.items():
            path = Path(temp) / name
            path.write_bytes(data)
            path.replace(out / name)
    return manifest
