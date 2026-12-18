"""Oxygen speech stage. No network unless --stage voice --free-tier-confirmed.
Use real word timings only. All outputs still require listening and picture review.
"""

import argparse
import base64
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unicodedata
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if __package__:
    from .story import STORY
    from .story_revision import LINES
else:
    sys.path.insert(0, str(ROOT))
    from story import STORY
    from story_revision import LINES
from engine import voice

MODEL = "gemini-3.8-flash-tts"
VOICE = "Elio"
SCENES = tuple(row[0] for row in STORY)


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text.lower()))


def request_data():
    cfg = json.loads((ROOT / "config/voice.json").read_text(encoding="utf8"))
    if (cfg["voice"], cfg["model"], cfg["api_version"], cfg["temperature"]) != (
        VOICE,
        MODEL,
        "v1beta",
        1,
    ):
        raise ValueError("Unexpected voice configuration")
    if set(LINES) != set(SCENES) or not all(words(line) for line in LINES.values()):
        raise ValueError("Incomplete Oxygen transcript")
    transcript = "\n".join(
        unicodedata.normalize("NFC", LINES[s].strip()) for s in SCENES
    )
    # 3.8 reads inline directions aloud. Namespace this cache separately from V1.
    # https://ai.google.dev/gemini-api/docs/speech-generation
    block = dict(
        type="text",
        text=transcript,
        annotations=[dict(type="speech_metadata", style=cfg["style"])],
    )
    body = dict(
        model=MODEL,
        input=[dict(type="user_input", content=[block])],
        response_format=dict(type="audio", mime_type="audio/wav"),
        generation_config=dict(speech_config=[dict(voice=VOICE)], temperature=1),
        store=False,
    )
    key = hashlib.sha256(
        json.dumps(["v1beta/interactions", cfg, body], sort_keys=True).encode()
    ).hexdigest()
    return body, key


def verify(wav, key):
    if not voice.cache_hit(wav, key):
        raise ValueError("HOLD missing, corrupt or obsolete voice cache")
    m = json.loads(wav.with_suffix(".sha256").read_text())
    if (
        m.get("model") != MODEL
        or m.get("voice") != VOICE
        or m.get("duration") != voice.wav_info(wav)
    ):
        raise ValueError("HOLD narration metadata mismatch")
    if not 60 <= m["duration"] <= 90:
        raise ValueError("HOLD narration outside 60–90 seconds, WAV retained")
    return m


def record(wav, body, key):
    """Read only. Provision this approved script through voice-bank."""
    import shutil
    source=ROOT/'voice-bank'/'takes'/key/'Elio.wav'
    if not voice.cache_hit(source,key):
        raise ValueError('HOLD missing archived Elio WAV')
    wav.parent.mkdir(parents=True,exist_ok=True)
    for ext in ('.wav','.sha256'):
        shutil.copyfile(source.with_suffix(ext),wav.with_suffix(ext))


def caption_phrases(path):
    """Prefer sentence breaks. Split at word boundaries before measuring ASR."""
    from PIL import ImageFont
    from fontTools.ttLib import TTFont

    with TTFont(path) as f:
        if f["OS/2"].usWeightClass != 700 or not f["name"].getDebugName(1).startswith(
            "Nunito"
        ):
            raise ValueError("Nunito Bold 700 required")
        cmap = f.getBestCmap()
    font = ImageFont.truetype(str(path), 56)
    phrases = []
    for sid in SCENES:
        text = unicodedata.normalize("NFC", LINES[sid].strip())
        if any(ord(c) not in cmap for c in text):
            raise ValueError("Missing caption glyph in " + sid)
        parts = text.split()
        start = 0
        while start < len(parts):
            line, count, ends = "", 1, []
            for i in range(start, min(start + 11, len(parts))):
                trial = (line + " " + parts[i]).strip()
                if font.getlength(trial) > 710:
                    count += 1
                    trial = parts[i]
                if count > 2 or font.getlength(trial) > 710:
                    break
                line = trial
                ends.append(i + 1)
                if i - start >= 2 and line.endswith((".", "?", "!", "…")):
                    break
            if not ends:
                raise ValueError("Unsplittable caption")
            end = ends[-1]
            if end != len(parts) and not parts[end - 1].endswith((".", "?", "!", "…")):
                commas = [
                    k for k in ends if k - start >= 4 and parts[k - 1].endswith(",")
                ]
                if commas:
                    end = commas[-1]
                elif len(parts) - end < 5 and len(ends) > 6:
                    end = len(parts) - 5
                # Keep prepositions attached to the phrase they introduce.
                while end - start > 4 and parts[end - 1].lower() in (
                    "từ",
                    "đến",
                    "trong",
                    "với",
                    "của",
                    "chẳng",
                    "mắt",
                    "nhắm",
                ):
                    end -= 1
            phrases.append((sid, " ".join(parts[start:end])))
            start = end
    return phrases


def match(phrases, observed, duration):
    """V1 SequenceMatcher with strict cue boundaries and insertion protection."""
    if not 60 <= duration <= 90:
        raise ValueError("Duration outside episode range")
    target, spans, tokens, times = [], [], [], []
    for sid, text in phrases:
        a = len(target)
        target.extend(words(text))
        spans.append((sid, text, a, len(target)))
    for text, a, b in observed:
        if not 0 <= a < b <= duration or times and a < times[-1][0]:
            raise ValueError("Invalid ASR timestamp")
        for tok in words(text):
            tokens.append(tok)
            times.append((a, b))
    matcher = difflib.SequenceMatcher(None, target, tokens, autojunk=False)
    hits = {i + k: j + k for i, j, n in matcher.get_matching_blocks() for k in range(n)}
    match_rate = len(hits) / max(len(target), len(tokens), 1)
    if match_rate < 0.90:
        raise ValueError("HOLD ASR match below 90%")
    cues = []
    for sid, text, a, b in spans:
        found = [hits[k] for k in range(a, b) if k in hits]
        if (
            a not in hits
            or b - 1 not in hits
            or len(found) / max(b - a, hits[b - 1] - hits[a] + 1) < 0.80
        ):
            raise ValueError("HOLD uncertain ASR cue: " + text)
        start, end = times[found[0]][0], times[found[-1]][1]
        if not start < end or cues and start < cues[-1]["end"]:
            raise ValueError("HOLD overlapping cues")
        cues.append(dict(scene=sid, text=text, start=start, end=end))
    return dict(
        match_rate=match_rate,
        cues=cues,
        words=[dict(token=w, start=a, end=b) for w, (a, b) in zip(tokens, times)],
    )


def align(wav, meta, font, model):
    phrases = caption_phrases(font)
    from faster_whisper import WhisperModel

    recognizer = WhisperModel(
        str(model),
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
        local_files_only=True,
    )
    segments, _ = recognizer.transcribe(
        str(wav), language="vi", beam_size=5, word_timestamps=True, vad_filter=False
    )
    observed = [
        (w.word, w.start, w.end)
        for seg in segments
        for w in seg.words or []
        if w.start is not None and w.end is not None
    ]
    timeline = match(phrases, observed, meta["duration"])
    if verify(wav, request_data()[1]) != meta:
        raise ValueError("Narration changed during ASR")
    starts = [
        next(c["start"] for c in timeline["cues"] if c["scene"] == sid)
        for sid in SCENES
    ]
    starts[0] = 0.0
    timeline.update(
        narration=meta,
        scene_ids=SCENES,
        scene_starts=starts + [meta["duration"]],
        status="HOLD",
        publish=False,
        timing="Vietnamese ASR word boundaries, review required",
        caption_font_sha256=voice.digest(font),
    )
    path = wav.with_suffix(".timeline.json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf8",
    )
    tmp.replace(path)
    return path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", choices=("check", "voice", "align"), default="check")
    p.add_argument("--out", type=Path, default=Path("output/v7/voice"))
    p.add_argument(
        "--free-tier-confirmed",
        action="store_true",
        help="Only after checking project and quota",
    )
    p.add_argument("--font", type=Path, default=HERE / "assets/fonts/Nunito-Bold.ttf")
    p.add_argument(
        "--asr", default="small", help="Cached faster-whisper model or local directory"
    )
    args = p.parse_args()
    body, key = request_data()
    wav = args.out / key / "narration.wav"
    if args.stage == "voice" and not voice.cache_hit(wav, key):
        record(wav, body, key)
    meta = verify(wav, key)
    print(wav, meta["duration"], "seconds")
    if args.stage == "align":
        print(align(wav, meta, args.font, args.asr))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None
