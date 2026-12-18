from pathlib import Path
import json, hashlib, sys

sys.path.insert(0, "studio/v8")
import science25, director14, review26

# Gaps measured on the approved take. Keep time in frames and preserve WAV speed.
cuts = [
    0,
    3.88,
    8.31,
    10.8,
    17.13,
    23.12,
    29.81,
    34.55,
    40.69,
    44.45,
    49.15,
    54.28,
    57.51,
    62.51,
    66.9,
    69.06,
    75.46,
    81.95,
    85.48,
    89.07,
    99.2,
]


def align_story(path, take):
    assert (
        hashlib.sha256((take / "Elio.wav").read_bytes()).hexdigest()
        == "5b5fa00efa16b4e7258c9ade1579e3e139afca6909387273a6d3b357c2b634d5"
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
