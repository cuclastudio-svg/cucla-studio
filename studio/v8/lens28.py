"""Reframe around the feet. Locked trials keep identical scale and origin."""

from ink import smooth
from math import exp
from acting29 import EMOTIONS


def prepare(b):
    if b.get("expression29") not in EMOTIONS or b.get("shot") not in (
        "chase",
        "close",
        "wide",
        "proof",
        "reverse",
    ):
        raise ValueError("V28 shot or expression")
    if b.get("diagram") not in (
        None,
        "start",
        "arc",
        "vertical",
        "horizontal",
        "compare",
        "drop",
        "equal",
    ):
        raise ValueError("V30 diagram")
    if b.get("trial_speed") is not None and (
        b["move"] != "jump" or b["shot"] != "proof" or b["trial_speed"] not in (1, 2)
    ):
        raise ValueError("Invalid flight")
    b["performance"]["acting29"] = b["expression29"]
    b["transition"] = "cut" if b["start_frame"] else "open"
    if b["shot"] == "close" and b["start_frame"]:
        b["transition"] = "dive"
    if b["shot"] == "chase" and b["start_frame"]:
        b["transition"] = "whip"
    b["motion"] = b["shot"]


def camera(b, u):
    p = b["performance"]
    d = (u - p["hit"]) * p["duration"]
    a = smooth(u)
    shot = b["shot"]
    if shot == "proof":
        return 1, 0, 0, 0
    if shot == "chase":
        z = 1.13 + 0.12 * smooth(u / 0.32)
        shift = 104 - 136 * smooth((u - 0.1) / 0.78)
    elif shot == "close":
        z = 1.18 + 0.25 * smooth(u / 0.23) + 0.06 * exp(-(((d - 0.045) / 0.085) ** 2))
        shift = 152 + 22 * a
    elif shot == "reverse":
        z = 1.34 - 0.24 * smooth(u / 0.38)
        shift = 268 - 36 * a
    else:
        z = 1.06 - 0.055 * a
        shift = 22 + 42 * a
    if b["transition"] == "whip":
        shift += 125 * (1 - smooth(u / 0.10))
    if b["exit"] == "whip":
        shift -= 110 * smooth((u - 0.91) / 0.09)
    if b["exit"] == "dive":
        z += 0.12 * smooth((u - 0.82) / 0.18)
    return z, shift + 110 * (z - 1), -338 * (z - 1), 0
