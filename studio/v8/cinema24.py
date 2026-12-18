"""Reaction cutaways on the existing clock. World and performance share one sample."""

from math import pi, sin, ceil
import numpy as np
from ink import smooth


def clear_window(b, start, catchup):
    n = b["end_exclusive"] - b["start_frame"]
    incoming = {"settle": 0.25, "dive": 0.22, "whip": 0.10}.get(b["transition"], 0)
    outgoing = {"dive": 0.82, "whip": 0.91}.get(b["exit"], 1)
    return start >= b["start_frame"] + ceil(n * incoming) and catchup <= b[
        "start_frame"
    ] + ceil(n * outgoing)


def plan(beats, fmt):
    # Reserve one accent for the strongest reversal. A directed choice outranks auto.
    candidates = []
    last_whip = False
    for i, b in enumerate(beats):
        if b.get("pendulum25"):
            b["motion"] = "hold"
            b["transition"] = "cut" if i else "open"
        if i and beats[i - 1].get("pendulum25"):
            b["transition"] = "cut"
        b.pop("still24", None)
        p = b["performance"]
        choice = b.get("freeze", "auto")
        if choice not in ("auto", "on", "off"):
            raise ValueError("Unknown freeze setting")
        if b["transition"] == "whip":
            if last_whip and b.get("move") and not p.get("move22"):
                b["transition"] = "match"
            last_whip = b["transition"] == "whip"
        elif b["transition"] not in ("cut", "dive"):
            last_whip = False
    for a, b in zip(beats, beats[1:]):
        a["exit"] = b["transition"]
    for b in beats:
        p = b["performance"]
        kind = p.get("comic", {}).get("kind")
        choice = b.get("freeze", "auto")
        if choice == "off":
            continue
        count = 25 if b.get("commute33") or b.get("geo38") or b.get("set") else (8 if fmt == "short" else 11)
        start = b["hit_frame"] + (6 if fmt == "short" else 8)
        stop = start + count
        protected = (
            not kind
            or p.get("move22")
            or b.get("accents")
            or b["action"] in ("four", "three", "newprice", "change")
            or not clear_window(b, start, stop + 2 * count)
            or stop + count * 2 + 3 >= b["end_exclusive"]
        )
        if protected:
            if choice == "on":
                raise ValueError("No clean frame hold at " + b["beat_id"])
            continue
        if choice == "auto" and (b["role"] != "turn" or b["pose"] != "shock"):
            continue
        candidates.append((choice == "on", b["energy"], b, start, stop))
    if sum(c[0] for c in candidates) > 1:
        raise ValueError("Only one directed freeze per film")
    if candidates:
        _, _, b, start, stop = max(candidates, key=lambda q: q[:2])
        b["still24"] = dict(start=start, stop=stop, catchup=stop + 2 * (stop - start))


def clock(b, f):
    cue = b.get("still24")
    if not cue or not cue["start"] <= f < cue["catchup"]:
        return f, False
    if f < cue["stop"]:
        return cue["start"], True
    # Leave the pose at normal speed and repay the held frames gradually.
    gap = cue["stop"] - cue["start"]
    k = (f - cue["stop"] + 1) / (cue["catchup"] - cue["stop"] + 1)
    return f - (gap - 1) * (1 - smooth(k)), False


def lens(b, u, z, dx, dy, angle):
    # Push toward the face, leave room on the side of the free hand.
    # Avoid disturbing diagrams, exact contacts and props.
    p = b["performance"]
    if (
        p.get("move22")
        or not p.get("comic")
        or b["action"]
        not in ("ask", "joke", "ponder", "discover", "present", "craving")
    ):
        return z, dx, dy, angle
    d = (u - p["hit"]) * p["duration"]
    wide = p["fmt"] == "long"
    speed = 1.22 if wide else 1
    q = smooth((d + 0.075) / (0.19 * speed)) * (
        1 - smooth((d - 0.48 * speed) / (0.43 * speed))
    )
    q *= smooth((1 - u) * p["duration"] / 0.25)
    strength = (0.115 if b.get("still24") else 0.062) * (0.76 if wide else 1)
    dz = min(strength * q, max(0, 1.23 - z))
    # Keep the projected feet close to their original screen height.
    anchor = 368 if b["place"] not in ("market", "ridge", "tram") else 442
    dx += (513 - anchor) * dz + q * 17
    dy -= 335 * dz
    tilt = 0.011 * sin(pi * q) if b["pose"] == "shock" else 0
    return z + dz, dx, dy, angle + tilt


def grey(surface):
    # Cairo native ARGB, including premultiplied alpha on the near plane.
    surface.flush()
    raw = np.ndarray(
        (surface.get_height(), surface.get_width()),
        np.uint32,
        buffer=surface.get_data(),
        strides=(surface.get_stride(), 4),
    )
    y = (
        (raw & 255) * 19 + ((raw >> 8) & 255) * 183 + ((raw >> 16) & 255) * 54 + 128
    ) >> 8
    raw[:] = (raw & 0xFF000000) | y * 65793
    surface.mark_dirty()


# V1 custom-set lens: only bounded, opt-in moves with explicit scene intent.
# Full set and lead use the same matrix; titles remain in screen space.
def set_lens(b,u):
    shot=b.get("camera_intent", "locked")
    k=smooth(u)
    if b.get("editing_standard")=="smooth_v2":
        # Reach neutral framing on both sides of a cut; retain directed motion inside.
        zoom={"locked":1.0,"push":1.0+.045*k*smooth((1-u)/.24),
              "pull":1.0+.045*(1-k)*smooth(u/.24),
              "reaction":1.0+.035*sin(pi*k)**2}[shot]
    else:
        zoom={"locked":1.0,"push":1.0+.045*k,"pull":1.045-.045*k,
              "reaction":1.0+.035*sin(pi*k)**2}[shot]
    return zoom,0,0,0
