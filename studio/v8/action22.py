"""Procedural performance in the actor's local 380-unit space."""

from math import sin, cos, pi, exp
from ink import smooth, dot, line, poly, rect, N, Y, W, C
import avatar

MOVES = {
    "run": ("ask", "shock", "clack"),
    "jump": ("ask", "brace", "thump"),
    "slide": ("ask", "brace", "slide"),
    "fall": ("ask", "shock", "thump"),
    "climb": ("ask", "shock", "clack"),
    "pendulum": ("present", "point", "ding"),
}


def prepare(b):
    m = b.get("move")
    if m not in MOVES:
        return
    if b["pose"] != MOVES[m][1]:
        raise ValueError("Conflicting action and move")
    n = b["end_exclusive"] - b["start_frame"]
    hit = b["hit_frame"] - b["start_frame"]
    if hit < 0.32 * n or hit > 0.82 * n:
        raise ValueError("Leave time for action and recovery")
    if m == "run":
        b["accents"] = sorted(
            set(
                b.get("accents", [])
                + [i / n for i in range(hit % 6, n, 6) if 0 < abs(i - hit) <= 18]
            )
        )
    b["performance"]["move22"] = m


def sample(b, u):
    m = b["move"]
    p = b["performance"]
    d = (u - p["hit"]) * p["duration"]
    h = 420
    scale = h / 380
    x, y, lean = 406, 1268, 0
    lift = compress = 0
    shoes = ((0, 0), (0, 0))
    if m == "run":
        # Stance foot stays fixed through the support phase.
        phase = min(1.5, max(-1.5, d * 2.5))
        x += scale * 52 * phase

        def step(q):
            q %= 1
            swing = max(0, (q - 0.5) * 2)
            return (13 - 52 * q + 52 * smooth(swing), -14 * sin(pi * swing) ** 2)

        shoes = step(phase), step(phase + 0.5)
        lean = 12 + 3 * sin(2 * pi * phase)
        compress = 6 * (1 + cos(4 * pi * phase))
    elif m == "jump":
        flight = min(0.64, p["duration"] * p["hit"] * 0.8)
        k = max(0, min(1, 1 + d / flight))
        lift = 4 * 116 * k * (1 - k)
        x += 165 * (k - 0.5)
        if "trial_speed" in b:
            from visual30 import flight as trajectory

            x, alt = trajectory(k, b["trial_speed"])
            lift = y - alt
            # Keep gliding through takeoff. The coloured pin stays at first contact.
            speed = 195 * b["trial_speed"] / flight
            x += speed * (
                0 if d >= -flight else -0.112 * (1 - exp((d + flight) / 0.112))
            )
            x += speed * 0.11 * (1 - exp(-max(d, 0) / 0.11))
        lean = 9 * cos(pi * k) + 8 * smooth(d / 0.28)
        compress = 23 * exp(-(((d + flight + 0.09) / 0.075) ** 2)) + 28 * exp(
            -(((d - 0.06) / 0.09) ** 2)
        )
    elif m == "slide":
        k = max(0, min(1, (d + 0.16) / 0.88))
        x += 286 * (1 - (1 - k) ** 2 - 0.45)
        lean = -20 * sin(pi * k) + 6 * sin(16 * k) * sin(pi * k)
        compress = 20 * sin(pi * k)
    elif m == "fall":
        k = smooth((d + 0.36) / 0.36)
        recover = smooth((d - 0.31) / 0.54)
        x += 105 * k
        lean = 29 * (k - recover)
        compress = 68 * (k - recover) + 9 * sin(max(d, 0) * 26) * exp(-max(d, 0) * 7)
    elif m == "climb":
        # The lead shoe mounts the ledge before the trailing shoe follows.
        # Close the stance before the step, then bring the back foot across.
        a = smooth((d + 0.69) / 0.28)
        z = smooth((d + 0.41) / 0.41)
        front = 102 * a + 94 * z
        back = 33 * a + 163 * z
        mid = (front + back) / 2
        x += scale * mid
        y -= scale * 10 * (a + z)
        shoes = (
            (back - mid, 10 * (a - z) - 18 * sin(pi * z)),
            (front - mid, -10 * (a - z) - 12 * sin(pi * a)),
        )
        lean = 11 * sin(pi * (a + z) / 2)
    return dict(
        move=m,
        x=x,
        y=y - lift,
        h=h,
        lean=lean,
        air=lift / scale,
        compress=compress,
        shoes=shoes,
        dt=d,
        experiment=b.get("pendulum25"),
    )


def bob(d, model=None):
    # Damped angular release around the hand. The bob never leaves the string.
    phase = max(0, d)
    theta = 0.67 * cos(8 * phase) * exp(-1.18 * phase)
    length = 115
    if model:
        length = model["length"]
        theta = model["angle"] * cos(2 * pi * phase / model["period"])
    return length * sin(theta), length * cos(theta)


def prop(c, d, model=None):
    bx, by = bob(d, model)
    for color, w in [(N, 7), (W, 3)]:
        line(c, [(0, 0), (bx, by)], color, w)
    c.save()
    c.translate(bx, by)
    if model:
        c.scale(0.48, 0.48)
    for r, col in [(22, N), (17, C), (11, "1274A9")]:
        dot(c, 0, 0, r, col)
    dot(c, -6, -7, 5, W)
    c.restore()
    rect(c, -9, -45, 18, 65, N)
    rect(c, -5, -41, 10, 56, Y)
    avatar.grip(c, (0, 0), -1)


def ledge(c):
    x = 406 + 95 * 420 / 380
    y = 1268 - 20 * 420 / 380
    rect(c, x, y, 486, 50, N)
    rect(c, x + 3, y + 3, 480, 9, C)
    for j in range(12):
        xx = x + 12 + j * 39
        line(c, [(xx, y + 39), (xx + 16, y + 19)], Y, 6)
