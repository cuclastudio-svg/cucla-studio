"""Small Oxygen presenter. Local seconds, in the 420 × 440 V8.1 box."""

from math import sin, exp, pi

import avatar as a
import props
from comedy import drop, splats
from ink import line, C, W

# Local action cues also drive the delayed belt snap and goggle recoil.
CUES = (
    (0.40, 1.53, 3.85),
    (1.30, 2.54, 3.81),
    (1.30, 3.05, 4.67),
    (1.10, 2.07, 4.40),
    (1.10, 4.30),
    (1.00, 3.80),
    (1.00, 2.20, 4.83),
    (1.10, 3.30),
    (1.10, 3.55),
    (0.59, 2.20, 4.25),
    (1.20, 2.10, 4.40, 5.20),
)


def host(c, x, y, sz, i, t):
    """Pose the original parts, retaining a common waistband/hand anchor."""
    c.save()
    c.new_path()
    c.translate(x, y)
    c.scale(sz / a.H, sz / a.H)
    c.set_line_join(1)
    c.set_line_cap(1)
    p = _perform(c, i, t)
    c.restore()
    return p


def _perform(c, i, t):
    def hit(at, width):
        return exp(-(((t - at) / width) ** 2))

    def hold(start, stop, rise=0.18, fall=0.27):
        return a._step((t - start) / rise) * a._step((stop - t) / fall)

    mode = a.CAST[i]
    cue = min(CUES[i], key=lambda k: abs(t - k))
    beat = t - cue
    clock = t + 4.271 * i
    bob = sin(2.8 * clock)
    snap = (
        hit(cue + 0.10, 0.135)
        - 0.44 * hit(cue - 0.10, 0.09)
        - 0.24 * hit(cue + 0.34, 0.13)
    )
    pull = 0.76 * snap + 0.12 * bob
    eye = 1
    tension = 0.35
    gaze, dy = 23, -6
    roll, dx, bend = -0.07, 0, 0
    angle = 0
    wrist = None
    fx = None

    if i == 0:
        # A quick look to camera before squeezing the eye shut to wish.
        doubt = hold(0.44, 1.48)
        wish = hold(1.31, 3.81, 0.32, 0.25)
        roll += -0.15 * doubt + 0.22 * wish + 0.18 * hold(3.75, 5.6)
        gaze -= 29 * doubt
        eye -= 0.42 * doubt + 0.94 * wish
        bend += 13 * wish
        dx += 15 * hold(3.75, 5.6)
        fx = ("pop", 0.43)
    elif i == 1:
        # Follow the shrinking flame, flinch, then look for the culprit.
        peer = hold(1.12, 2.62, 0.46, 0.13)
        recoil = hold(2.5, 3.78, 0.11, 0.40)
        roll += 0.26 * peer - 0.185 * recoil
        dx += 19 * peer - 18 * recoil
        eye += 0.28 * recoil - 0.46 * peer
        gaze -= 53 * hold(3.32, 4.32)
        bend += 12 * peer - 5 * recoil
        fx = ("drop", 2.58)
    elif i == 2:
        # The crank stalls. Inspect it, then lift the lens to the fuel dial.
        scan = hold(0.99, 2.98, 0.39, 0.25)
        check = hold(2.96, 5.66, 0.28, 0.44)
        wrist = (303 + 19 * scan - 9 * check, 253 + 29 * scan - 43 * check)
        angle = -0.16 * scan + 0.28 * check
        roll += 0.235 * scan - 0.115 * check
        eye -= 0.38 * scan
        gaze, dy = 29 - 27 * hold(4.57, 5.33), 9 * scan - 9 * check
        tension += 0.52 * scan
        dx += 14 * scan
    elif i == 3:
        # Finger follows the needle and folds back to the side of the head.
        dial = hold(1.10, 4.56, 0.96, 0.23)
        ring = hold(4.31, 6.76, 0.19, 0.47)
        wob = sin(27 * (t - 4.42)) * hit(4.66, 0.37)
        wrist = (310 + 18 * dial - 24 * ring, 192 + 52 * dial + 5 * ring)
        angle = 0.67 * dial - 1.19 * ring
        dy += 15 * dial
        roll += 0.21 * dial - 0.11 * ring + 0.07 * wob
        eye -= 0.68 * ring
        dx -= 11 * ring
        fx = ("ring", 4.40)
    elif i == 4:
        # A single deliberate breath, shoulders drop on flow reversal.
        inhale = hold(1.1, 5.40, 1.61, 1.1)
        flat = hold(4.48, 6.86, 0.34, 0.24)
        bend += 17 - 29 * inhale
        roll += 0.14 - 0.19 * inhale + 0.10 * flat
        eye += 0.17 * inhale - 0.49 * flat
        gaze -= 39 * flat
        pull += 0.34 * inhale
        dx += 12 * flat
    elif i == 5:
        # Read while pages turn. Lower the book and follow the marked cell.
        read = hold(0.04, 3.94, 0.42, 0.25)
        track = hold(3.66, 6.92, 2.51, 0.23)
        wrist = (316 - 9 * read, 311 - 47 * read)
        angle = -0.17 * read + 0.06
        roll += 0.25 * read - 0.09 * track
        dy += 17 * read + 7 * track
        gaze = 9 + read * (11 + 8 * sin(6 * t)) + 22 * track
        eye -= 0.31 * read
        tension += 0.42 * read
        dx += 12 * read
        fx = ("pop", 3.87)
    elif i == 6:
        # Shade against direct light, trace the scattered ray.
        glare = hold(0.94, 2.31, 0.28, 0.21)
        trace = hold(2.13, 5.03, 0.46, 0.54)
        wrist = (298 + 21 * trace, 185 + 73 * trace)
        angle = -0.49 * glare + 0.89 * trace
        roll += -0.12 * glare + 0.23 * trace
        dy = -10 + 19 * trace
        eye -= 0.71 * glare
        tension += 0.52 * glare
        dx -= 12 * glare
        fx = ("pop", 2.26)
    elif i == 7:
        # Lift the flask to eye level and tip it back once.
        raise_glass = hold(0.9, 5.32, 0.37, 0.63)
        tip = hold(2.84, 4.11, 0.43, 0.40)
        wrist = (319 + 14 * tip, 282 - 77 * raise_glass)
        angle = 0.16 * raise_glass - 0.43 * tip
        roll += 0.17 * raise_glass - 0.21 * tip
        dy = 11 - 14 * raise_glass
        gaze = 30 - 34 * hold(4.15, 5.2)
        eye -= 0.40 * tip
        dx += 11 * raise_glass
    elif i == 8:
        # Confirm oxygen is back, let the lens fall, remember the candle.
        search = hold(0.0, 1.71, 0.29, 0.48)
        relief = hold(1.35, 3.29, 0.45, 0.40)
        wrist = (308 - 10 * search, 265 - 57 * search + 27 * relief)
        angle = 0.29 * search - 0.15 * relief
        roll += -0.10 * search + 0.21 * relief
        eye -= 0.64 * relief
        bend += 17 * relief
        gaze -= 44 * hold(3.26, 4.19)
        fx = ("pop", 1.14)
    elif i == 9:
        # Stare at the cold wick and give the viewer a dry double take.
        wait = hold(0.27, 2.39, 0.56, 0.21)
        aside = hold(2.24, 4.31, 0.12, 0.26)
        dx += 20 * wait - 10 * aside
        bend += 18 * wait
        roll += 0.28 * wait - 0.11 * aside
        gaze -= 55 * aside
        tension += 0.48 * aside
        eye -= 0.50 * aside + 0.22 * wait
        fx = ("drop", 2.4)
    else:
        # Wind up on the relit candle. Follow through as the flame bends.
        wind = hold(3.41, 4.49, 0.69, 0.12)
        blow = hold(4.35, 5.07, 0.15, 0.30)
        dx += 24 * blow - 17 * wind
        roll += 0.36 * blow - 0.15 * wind
        bend += 23 * blow - 6 * wind
        eye += 0.14 * wind - 0.89 * blow
        gaze -= 52 * hold(5.15, 6.67)
        fx = ("puff", 4.38)

    # Shear the chest about the hips. Shoulders and neck follow the same
    # transform, with the goggles dragging briefly behind the head.
    dx += 2 * bob - 6 * snap
    bend += 3 * bob - 8 * snap
    roll += 0.025 * bob - 0.055 * snap
    gaze += 3 * snap
    blink = max(hit(k - 0.11, 0.055) for k in CUES[i])
    lid = max(0.06, eye + 0.105 * snap) * (1 - 0.96 * blink)
    left = (97 - 7 * pull, 273 - 29 * pull + 3 * bob)
    corner = (255 + 6 * pull, 270 - 22 * pull - 4 * bob)
    if wrist is None:
        wrist = corner
    else:
        corner = (249 + 2 * bob, 291 - 6 * pull)
        wrist = (wrist[0] + 4 * snap, wrist[1] - 12 * snap + 4 * bob)
    a.ribbon(c, clock, pull)
    a.foot(c, 123, 394, -0.045 + 0.06 * snap)
    a.foot(c, 224, 394, 0.02 - 0.09 * snap)
    c.save()
    c.translate(0, 300)
    c.transform(a.ca.Matrix(1, 0, -dx / 100, 1 - bend / 100, 0, 0))
    c.translate(0, -300)
    a.torso(c)
    c.restore()
    a.arm(
        c, (140 + 0.79 * dx, 221 + 0.79 * bend), (81 - 11 * pull, 233 - 14 * pull), left
    )
    elbow = (
        (274 + 7 * pull, 230 - 10 * pull)
        if mode == "hold"
        else (260 + 6 * snap, 268 + 0.50 * (wrist[1] - 232))
    )
    a.arm(c, (211 + 0.77 * dx, 223 + 0.77 * bend), elbow, wrist)
    a.pants(c, left, corner, pull, clock)
    a.grip(c, left, 1)
    if mode == "hold":
        a.grip(c, wrist, -1)
    c.save()
    c.translate(48 + dx, 14 + bend)
    a.head(c, clock, beat, 0, roll, gaze, dy, lid, tension)
    c.restore()
    if mode != "hold":
        c.save()
        c.translate(*wrist)
        c.rotate(angle + 0.03 * sin(3 * clock) + 0.055 * hit(cue + 0.22, 0.12))
        if mode == "point":
            a.point(c, (0, 0))
        else:
            props.draw(c, mode, t)
            a.grip(c, (0, 0), -1, mode)
        c.restore()
    if fx:
        _accent(c, fx[0], t - fx[1])
    return a.Pose(mode, left, left, corner, wrist, pull, snap, beat, clock, tension)


def _accent(c, kind, u):
    if not 0 < u < 0.70:
        return
    v = u / 0.70
    k = a._step(v * 5) * a._step((1 - v) * 3)
    if kind == "pop":
        splats(c, 320, 88 - 19 * v, k)
    elif kind == "drop":
        drop(c, 36, 96 + 96 * v * v, 17 * k)
    elif kind == "ring":
        for j in range(2):
            x = 319 + 21 * j + 23 * v
            a.curve(c, [(x, 89), (x + 19, 104, x + 19, 130, x, 145)], C, 7 * k)
    else:
        for j in range(3):
            x = 316 + 41 * v
            y = 137 + j * 19
            line(c, [(x, y), (x + 42 * k, y - 5)], W if j == 1 else C, 7 * k)
