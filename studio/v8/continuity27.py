"""Detect duplicate pictures before compression, including across worker boundaries."""

from hashlib import blake2b
import numpy as np


def edge(pixels):
    return blake2b(pixels, digest_size=16).hexdigest()


class Sequence:
    def __init__(self, b):
        self.b = b
        self.previous = None
        self.held = 0
        self.cursor = b["start_frame"]

    def add(self, f, surface):
        if f != self.cursor:
            raise ValueError("V27 frame order")
        surface.flush()
        current = np.frombuffer(surface.get_data(), np.uint32)
        cue = self.b.get("still24")
        if self.previous is None:
            self.first = edge(current)
        else:
            expected = bool(cue and cue["start"] < f < cue["stop"])
            if np.array_equal(current, self.previous) != expected:
                raise ValueError(
                    f'V27 {self.b["beat_id"]} unexpected repeat or broken hold at {f}'
                )
        if cue and cue["start"] <= f < cue["stop"]:
            self.held += 1
        # Cairo owns the buffer. Keep its surface alive until the next comparison.
        self.owner = surface
        self.previous = current
        self.cursor += 1

    def finish(self):
        if self.previous is None or self.cursor != self.b["end_exclusive"]:
            raise ValueError("V27 missing pictures")
        return dict(
            first27=self.first, last27=edge(self.previous), held_frames=self.held
        )


def boundaries(rows):
    for a, b in zip(rows, rows[1:]):
        if a["last27"] == b["first27"]:
            raise ValueError("V27 repeated frame across cut " + b["beat_id"])


def editorial(beats):
    """Structural location continuity, not a substitute for viewing the film."""
    prev = None
    for b in beats:
        x = b.get("continuity")
        if not isinstance(x, dict) or any(not isinstance(x.get(k),str) or not x[k].strip() for k in ("world","location","transition","why")):
            raise ValueError("HOLD continuity: missing world/location/transition/why at "+b["beat_id"])
        kind=x["transition"]
        here=(x["world"],x["location"])
        if prev is None:
            if kind!="open":
                raise ValueError("HOLD continuity: first beat must open")
        elif kind not in ("same","travel","cutaway","return","time_jump"):
            raise ValueError("HOLD continuity: unknown transition "+kind)
        elif kind=="same" and here!=prev:
            raise ValueError("HOLD continuity: unexplained location change at "+b["beat_id"])
        prev=here
    return len(beats)
