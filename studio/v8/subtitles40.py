"""Verified Elio phrases. Times are absolute frames, end exclusive."""
import json
from ink import mask

TAKE = "5b5fa00efa16b4e7258c9ade1579e3e139afca6909387273a6d3b357c2b634d5"


def attach(plan, path, wav_digest):
    if (wav_digest != TAKE or plan["slug"] != "vach_da"
            or plan["fps"] != 30 or plan["frames"] != 2976):
        raise ValueError("HOLD: subtitle alignment belongs to another take")
    beats = [dict(b, subtitles=[]) for b in plan["beats"]]
    last = 0
    for a, z, text in json.loads(path.read_bytes()):
        if (type(a) is not int or type(z) is not int or not last <= a < z <= plan["frames"]
                or z - a < 15 or not text.strip() or mask(text, 53, "inter", 808)[3] < 46):
            raise ValueError(("HOLD: subtitle timing or width", a, z, text))
        beat = next(b for b in beats if b["start_frame"] <= a < b["end_exclusive"])
        if z > beat["end_exclusive"]:
            raise ValueError(("HOLD: subtitle exceeds shot", text))
        beat["subtitles"].append([a, z, text])
        last = z
    for b in beats:
        # Heard in this recording: Elio says "ngàn" for scripted "nghìn".
        expected = b["spoken"].replace("mười hai nghìn", "mười hai ngàn")
        if " ".join(t for _, _, t in b["subtitles"]) != expected:
            raise ValueError(("HOLD: subtitle differs from narration", b["beat_id"]))
    return dict(plan, beats=beats)


def at(beat, frame):
    if "subtitles" not in beat:
        return ""  # Silent storyboard preview. Voiced exports require attach().
    return next((t for a, z, t in beat["subtitles"] if a <= frame < z), "")


def timestamp(frame):
    seconds, ms = divmod(round(frame * 1000 / 30), 1000)
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def srt(plan):
    rows = (row for b in plan["beats"] for row in b["subtitles"])
    return "".join(f"{i}\n{timestamp(a)} --> {timestamp(z)}\n{t}\n\n"
                   for i, (a, z, t) in enumerate(rows, 1))
