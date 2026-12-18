"""Performance track for Oxygen. Sample once per output frame, in seconds."""

import math
import mascot_studio as rig

# Arrival, response, delayed recognition (s), recoil strength, head turn,
# secondary action (s after beat), nod, blink on expression change.
# Each cut inherits the *settled* expression of the preceding shot.
CUES = {
    "hook": ("curious", "surprised", 0.04, 0.75, -3, 2.70, -6, False),
    "fire": ("surprised", "wow", 0.23, 0.95, -5, 1.42, 8, True),
    "engine": ("wow", "confused", 0.10, 0.62, 5, 1.32, 7, False),
    "pressure": ("confused", "thinking", 0.14, 0.63, -4, 1.70, -8, True),
    "lungs": ("thinking", "afraid", 0.06, 0.91, -5, 2.16, 9, False),
    "blood": ("afraid", "skeptical", 0.22, 0.44, 4, 2.54, 5, True),
    "sky": ("skeptical", "curious", 0.05, 0.62, 3, 1.76, -8, False),
    "water": ("curious", "idea", 0.14, 0.47, 5, 2.62, 7, True),
    "return": ("idea", "excited", 0.06, 1.0, -3, 1.55, -7, False),
    "limits": ("excited", "skeptical", 0.04, 0.45, 5, 1.21, 6, True),
    "ending": ("skeptical", "thrilled", 0.12, 0.88, 4, 2.37, 9, False),
}


def bell(t, width):
    return math.exp(-((t / width) ** 2))


def sprite(s, t, gaze):
    """Return the original 300² RGBA rig. Keep registration through every cut."""
    k = s["id"]
    before, after, lag, strength, turn, delay, nod, blink = CUES[k]
    beat = s["events"]["beat"]
    z = t - beat - lag
    # Preserve the rig's subtle head and tail motion on a continuous clock.
    # Offset its demo blink at t=2.3; schedule actual blinks around reactions.
    clock = s["start"] + t + 10
    duration = s["end"] - s["start"]
    window = rig.ease(t / 0.25) * rig.ease((duration - t) / 0.4)
    prep = bell(t - beat + 0.18, 0.145) * strength * window
    hit = bell(z - 0.16, 0.18) * strength * window
    late = max(0, z - 0.14)
    follow = math.sin(late * 12) * math.exp(-late * 4.3) * window * strength
    second = bell(z - delay, 0.28) * window
    observe = rig.ease((z - 0.35) / 0.6) * window
    # Rig E holds nominal eye opening, tilt and squash. Compensate for their
    # discrete change so poses interpolate at full cadence under the face swap.
    u = rig.ease((z + 0.19) / 0.45)
    a, b = rig.E[before], rig.E[after]
    emotion = before if z < 0 else after
    eye, _, _, _, lean, squash = rig.E[emotion]

    def mix(i):
        return a[i] + u * (b[i] - a[i])

    gx, gy = [max(-1.0, min(1.0, x)) for x in gaze]
    close = bell(z, 0.078) if blink else 0.0
    if k in ("hook", "engine", "lungs", "sky", "return", "ending"):
        close = bell(z - delay - 0.14, 0.075) * window
    if k == "ending":
        # Turn back to the audience for the final beat.
        address = rig.ease((z - delay + 0.23) / 0.54)
        gx *= 1 - address
        gy *= 1 - address
    pose = {
        "head_x": 6 * gx * observe - 5 * hit + 3 * follow,
        "head_y": 6 * prep - 11 * hit + 3 * follow + nod * second + 3 * gy * observe,
        "eye": mix(0) / eye * (1 - 0.96 * close) * (1 - 0.14 * prep + 0.1 * hit),
        "lean": mix(4)
        - lean
        + turn * (hit - 0.55 * prep + 0.46 * second)
        + gx * observe,
        "squash": mix(5)
        / squash
        * (1 - 0.10 * prep + 0.105 * hit - 0.035 * follow - 0.005 * nod * second),
        "tail": 8 * prep - 16 * hit + 14 * follow + nod * second,
        "goggles": 3 * prep - 3 * hit + 7 * follow,
        "goggle_angle": -0.6 * turn * hit + 6 * follow,
    }
    if k == "ending":
        puff = bell(t - s["events"].get("wish", 4.4) - 0.18, 0.22)
        pose["tail"] -= 12 * puff
        pose["head_x"] += 8 * puff
        pose["eye"] *= 1 - 0.77 * puff
        pose["goggle_angle"] += 4 * puff
    return rig.mascot(clock, emotion, (gx, gy), pose)
