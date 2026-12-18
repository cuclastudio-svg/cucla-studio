"""V41 thoi_loi: câu phụ đề theo mốc âm tiết đo trên bản thu Elio. Khung tuyệt đối, end exclusive."""
import json
from ink import mask

TAKE = "45941266892fda1b21a3c3027cd538bfb2fe44beff35aa40a9252af56547b316"
FRAMES = 3509


def attach(plan, path, wav_digest):
    if (wav_digest != TAKE or plan["slug"] != "thoi_loi"
            or plan["fps"] != 30 or plan["frames"] != FRAMES):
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
        expected = b["spoken"]
        if " ".join(t for _, _, t in b["subtitles"]) != expected:
            raise ValueError(("HOLD: subtitle differs from narration", b["beat_id"]))
    return dict(plan, beats=beats)


from subtitles40 import at, timestamp, srt  # noqa: E402,F401
