from pathlib import Path
import json, hashlib, sys

sys.path.insert(0, "studio/v8")
import science25, director14, review26

# V41 thoi_loi: ranh giới đo trên bản thu Elio đã lưu (khoảng lặng + đếm âm tiết khớp số chữ từng câu).
cuts = [0.0, 3.94, 9.0, 13.36, 17.52, 20.14, 25.17, 29.82, 31.92, 35.02, 40.57, 42.78, 48.63, 52.73, 59.03, 63.75, 70.31, 73.46, 76.69, 80.29, 85.06, 89.69, 91.6, 96.32, 99.69, 102.88, 107.94, 116.96]


def align_story(path, take):
    assert (
        hashlib.sha256((take / "Elio.wav").read_bytes()).hexdigest()
        == "45941266892fda1b21a3c3027cd538bfb2fe44beff35aa40a9252af56547b316"
    )
    story = json.loads(path.read_bytes())
    science25.review(story)
    if (
        "\n".join(b["spoken"] for b in story["beats"])
        != (take / "transcript.txt").read_text()
    ):
        raise ValueError("HOLD narration mismatch")
    for beat, a, b in zip(story["beats"], cuts[:-1], cuts[1:], strict=True):
        beat["seconds"] = (round(b * 30) - round(a * 30)) / 30
    story["science"]["review_hash"] = science25.digest(story)
    return story
