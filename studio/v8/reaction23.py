"""A second look, a deadpan aside or a discreet waistband check.
Frames are measured from the existing hit. Never move speech or contact.
"""

from math import exp
from ink import smooth

KINDS = ("double_take", "deadpan", "waistband")


def direct(beats, mood, fmt):
    previous = None
    last = -1000
    for b in beats:
        p = b["performance"]
        choice = b.get("reaction", "auto")
        if choice not in (*KINDS, "auto", "off"):
            raise ValueError("Unknown comic reaction")
        if choice == "off":
            continue
        import cast41

        if b["pose"] in cast41.POSES:
            # V41: tư thế mở rộng tự mang diễn xuất riêng (gag, đạo cụ); không chồng phản ứng phụ.
            continue
        role = b["role"]
        auto = choice == "auto"
        if auto and (mood != "comedy" or role not in ("turn", "payoff")):
            continue
        hit = b["hit_frame"]
        available = b["end_exclusive"] - hit - 1
        # Protect demonstrations, physical contact and late hits.
        if (
            p.get("move22")
            or b["action"]
            in (
                "brake",
                "shoe",
                "cover",
                "filter",
                "corona",
                "crescent",
                "size",
                "distance",
                "apparent",
            )
            or available < 16
        ):
            if auto:
                continue
            raise ValueError("No reaction window at " + b["beat_id"])
        if auto:
            if hit - last < 42:
                continue
            if role == "payoff" and b["pose"] == "tug":
                choice = "waistband"
            elif b["pose"] == "shock":
                choice = "double_take"
            else:
                choice = "deadpan"
            if choice == previous:
                choice = "deadpan" if previous != "deadpan" else "double_take"
        if choice == "waistband" and b["pose"] != "tug":
            raise ValueError("Waistband check requires tug")
        span = min(available, 23 if fmt == "short" else 30)
        pause = min(
            hit - b["start_frame"],
            (6 if fmt == "short" else 9) + (2 if choice == "deadpan" else 0),
        )
        p["comic"] = dict(kind=choice, span=span, rest_frames=pause)
        previous, last = choice, hit


def perform(cue, dt, gaze, dy, roll, lid, focus, pull, blink):
    x = dt * 30 / cue["span"]
    if x <= 0 or x >= 1:
        return gaze, dy, roll, lid, focus, pull, blink

    def window(start, stop, edge):
        return smooth((x - start) / edge) * smooth((stop - x) / edge)

    def blend(a, b, k):
        return a + (b - a) * k

    # Keep the normal breathing and hand animation running through the hold.
    hold = window(0.07, 0.98, 0.13)
    blink *= 1 - hold
    if cue["kind"] == "double_take":
        glance = window(0.08, 0.49, 0.14)
        snap = window(0.48, 0.84, 0.12)
        gaze = blend(gaze, -26, glance)
        roll += 0.125 * window(0.17, 0.56, 0.14) - 0.08 * snap
        lid = blend(lid, 0.53, glance) + 0.17 * snap
        focus = blend(focus, 0.86, glance)
    elif cue["kind"] == "deadpan":
        gaze = blend(gaze, 0, window(0.08, 0.89, 0.1))
        dy = blend(dy, 1, hold)
        roll = blend(roll, -0.025, window(0.2, 0.98, 0.18))
        lid = blend(lid, 0.47, hold)
        focus = blend(focus, 0.93, hold)
        blink = max(blink, hold * exp(-(((x - 0.68) / 0.068) ** 2)))
    else:
        down = window(0.09, 0.62, 0.11)
        gaze = blend(gaze, -13, down)
        dy = blend(dy, 14, down)
        roll += 0.105 * window(0.18, 0.68, 0.15)
        pull += 0.34 * exp(-(((x - 0.44) / 0.081) ** 2))
        gaze = blend(gaze, 0, window(0.63, 0.97, 0.11))
        lid = blend(lid, 0.59, window(0.6, 0.98, 0.13))
    return gaze, dy, roll, lid, focus, pull, blink
