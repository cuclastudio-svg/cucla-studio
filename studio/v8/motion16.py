"""Camera corrections for stage14. All samples are independent of render order."""

from math import atan, exp, pi, sin, tanh

# Horizontal travel, vertical travel, roll in radians and seconds to the
# first peak. Braking sends the lens forward, so the image travels left.
_KICKS = {
    "brake": (-13.0, 2.8, -0.009, 0.061),
    "newprice": (1.6, 6.5, 0.003, 0.046),
}
_DEFAULT = (6.8, -3.6, 0.005, 0.054)
_ROLE = {
    "turn": 1.0,
    "hook": 0.86,
    "payoff": 0.72,
    "detail": 0.52,
    "setup": 0.42,
    "explain": 0.38,
}
_ZERO = (0.0, 0.0, 0.0)

# Normalize the damped oscillator at its first turning point. Its return
# lobe is just under 18% of the initial displacement.
_DECAY = 0.55
_PEAK = atan(1 / _DECAY)
_GAIN = exp(_DECAY * _PEAK) / sin(_PEAK)


def impulse(b, u):
    """Add to the final camera position in screen pixels and clockwise radians.

    The performance clock uses the same quantized hit as the sound and actor.
    Displacement starts at zero. After one recoil the spring comes to rest.
    """
    if b.get("transition") != "impact" or b.get("place") in ("orbit", "ridge"):
        return _ZERO
    p = b.get("performance", {})
    elapsed = (u - p.get("hit", b.get("hit", 0.0))) * p.get(
        "duration", b.get("seconds", 0.0)
    )
    if elapsed <= 0:
        return _ZERO
    x, y, roll, peak_time = _KICKS.get(b.get("action"), _DEFAULT)
    phase = elapsed * _PEAK / peak_time
    if phase >= 2 * pi:
        return _ZERO
    # Fade the last quarter cycle to zero velocity at the exact end point.
    tail = min(1.0, (2 * pi - phase) / (pi / 2))
    spring = _GAIN * exp(-_DECAY * phase) * sin(phase) * tail**2 * (3 - 2 * tail)
    intensity = max(0.0, min(1.0, p.get("energy", b.get("energy", 0.0))))
    scale = spring * intensity * _ROLE.get(p.get("role", b.get("role")), 0.60)
    if p.get("fmt", b.get("fmt")) == "long":
        scale *= 0.74
    return x * scale, y * scale, roll * scale


def parallax(b, u, z, dx, dy):
    """Additional (far x, far y, near x, near y) translations in world pixels.

    Apply behind and in front of the subject, inside the camera transform.
    The actual lens position at u is the only driver. Holding, retracing or
    retiming the camera therefore introduces no independent background sway.
    """
    place = b.get("place")
    if place == "orbit" or b.get("action") == "shoe":
        # Preserve diagram registration and the shoe's exact rail contact.
        return 0.0, 0.0, 0.0, 0.0
    if z <= 0:
        raise ValueError("Camera zoom must be positive")
    # Project the off-axis scenery relative to the actor plane. In a centred
    # zoom the camera still crosses the nearer framing posts or foliage.
    arm_x, arm_y = {"market": (102.0, 72.0), "ridge": (55.0, -35.0)}.get(
        place, (-104.0, 65.0)
    )
    travel_x = (dx + (z - 1.0) * arm_x) / z
    travel_y = (dy + (z - 1.0) * arm_y) / z
    # A soft limit leaves headroom for a whip. The tram floor and seat seam
    # are on the back layer, so preserve their vertical contact at all times.
    side = tanh(travel_x / 62.0)
    rise = tanh(travel_y / 59.0)
    back_y = 0.0 if place == "tram" else -5.5 * rise
    return -16.0 * side, back_y, 8.0 * side, 3.5 * rise
