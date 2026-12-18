"""Editorial timing only. Word intervals are absolute seconds, never inferred."""

import re, unicodedata, hashlib, math
import numpy as np


def tokens(text):
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())


def fingerprint(beats):
    text = "\n".join(unicodedata.normalize("NFC", b["spoken"].strip()) for b in beats)
    return hashlib.sha256(text.encode()).hexdigest()


def focus(b):
    words = tokens(b["spoken"])
    if not words:
        raise ValueError("Empty speech")
    if "focus_word" in b:
        j = b["focus_word"]
        if type(j) != int or not 0 <= j < len(words):
            raise ValueError("Invalid focus_word")
        return j, "authored"
    options = {
        "brake": ["phanh"],
        "tug": ["quần", "cạp"],
        "joke": ["quần", "túi"],
        "ask": ["quên", "hết", "sao"],
        "discover": ["ra", "thấy"],
        "craving": ["đói", "bánh"],
    }.get(b["action"], [])
    for word in options:
        if word in words:
            return words.index(word), "action"
    key = set(tokens(" ".join(b["copy"]))) - set("là thì mà có một cái ở và".split())
    common = [i for i, w in enumerate(words) if w in key]
    return (
        (common[-1] if b["role"] == "payoff" else common[0], "headline")
        if common
        else (None, "editorial")
    )


def direct(data, beats):
    timing = data.get("speech_timing")
    if timing is not None:
        if (
            timing["script_sha256"] != fingerprint(beats)
            or timing["source"] not in ("fixture", "manual", "alignment")
            or set(timing["words"]) != {b["beat_id"] for b in beats}
        ):
            raise ValueError("Speech timeline mismatch")
    for original, b in zip(data["beats"], beats, strict=True):
        index, reason = focus(b)
        text = b["spoken"].strip()
        intent = (
            "question"
            if text.endswith("?")
            else (
                "surprise"
                if text.endswith("!")
                else "explain" if b["role"] == "explain" else "neutral"
            )
        )
        cue = dict(
            intent=intent,
            focus_word=index,
            reason=reason,
            clock="editorial",
            intervals=[],
        )
        b["delivery"] = cue
        if timing is None:
            continue
        rows = timing["words"][b["beat_id"]]
        words = tokens(text)
        if len(rows) != len(words):
            raise ValueError("Word count mismatch")
        last = b["start_frame"] / 30
        for word, (token, start, end) in zip(words, rows, strict=True):
            if (
                tokens(token) != [word]
                or not all(
                    type(v) in (float, int) and math.isfinite(v) for v in (start, end)
                )
                or not last <= start < end <= b["end_exclusive"] / 30
            ):
                raise ValueError("Invalid word timing " + b["beat_id"])
            last = end
            cue["intervals"].append([start, end])
        cue["source"] = timing["source"]
        # An explicit physical cue wins unless the author selects a word.
        if index is not None and ("focus_word" in b or "hit" not in original):
            frame = min(b["end_exclusive"] - 1, round(rows[index][1] * 30))
            b["hit_frame"] = frame
            b["hit"] = (frame - b["start_frame"]) / (
                b["end_exclusive"] - b["start_frame"]
            )
            cue["clock"] = "word"


def room(music, rows, sr):
    gain = np.ones(len(music), np.float32)
    for b in rows:
        for start, end in b.get("delivery", {}).get("intervals", []):
            l = max(0, round((start - 0.055) * sr))
            r = min(len(gain), round((end + 0.16) * sr))
            g = np.interp(
                np.arange(l, r) / sr,
                [start - 0.055, start, end, end + 0.16],
                [1, 0.69, 0.69, 1],
            )
            np.minimum(gain[l:r], g, out=gain[l:r])
    music *= gain[:, None]
    return int(np.count_nonzero(gain < 1))
