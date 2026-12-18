"""V14 full-size actor with optional V15 acting cues in the original rig space."""

from math import sin, cos, radians, exp, pi, hypot
import avatar as a, action22
import reaction23, acting29
from ink import line, dot, poly
from comedy import hand_open
import cast41

# Normalized action peaks. The shot clock stages the action, the master
# clock keeps cloth, breathing and the free fingers moving through a cut.
PEAK = dict(
    idle=0.61,
    point=0.34,
    think=0.42,
    shock=0.23,
    brace=0.30,
    tug=0.41,
    idea=0.36,
    pay=0.51,
    hungry=0.49,
    sky=0.31,
)
PEAK.update(cast41.PEAK)  # V41: tư thế toàn thân, đạo cụ và gag


def _bill(c):
    # A small folded note with a graphic medallion, no type or denomination.
    a.path(
        c,
        "42B895",
        [(-11, -4), (-15, -53), (29, -59), (78, -51), (74, -2), (29, -9)],
        5,
    )
    poly(c, [(-9, -47), (29, -53), (72, -46), (69, -9), (29, -16), (-7, -10)], "B0F4C1")
    poly(c, [(29, -53), (72, -46), (69, -9), (29, -16)], "81DCAE")
    dot(c, 30, -34, 16, "087264")
    dot(c, 30, -34, 11, "68D6A4")
    poly(c, [(30, -43), (37, -34), (30, -25), (23, -34)], "D5FFCB")
    for x, y in ((0, -38), (61, -37)):
        line(c, [(x - 2, y), (x + 5, y)], "087264", 4)
        line(c, [(x - 2, y + 8), (x + 4, y + 8)], "087264", 3)
    line(c, [(31, -55), (31, -51)], "E9FFE2", 2)


def _reach(c, shoulder, elbow, wrist):
    # Curves travel through a rounded elbow. Avoid the dangling wrist
    # tangent of the low grip when the hand is above eye level.
    sx, sy = shoulder
    ex, ey = elbow
    wx, wy = wrist
    for col, thick, bias in ((a.INK, 32, 0), (a.STEEL, 21, 0), (a.ICE, 7, -4)):
        a.curve(
            c,
            [
                (sx + bias, sy),
                (
                    sx + 0.44 * (ex - sx) + bias,
                    sy + 0.50 * (ey - sy),
                    ex + 0.13 * (sx - ex) + bias,
                    ey + 0.13 * (sy - ey),
                    ex + bias,
                    ey,
                ),
                (
                    ex + 0.16 * (wx - ex) + bias,
                    ey + 0.16 * (wy - ey),
                    wx + 0.35 * (ex - wx) + bias,
                    wy + 0.35 * (ey - wy),
                    wx + bias,
                    wy,
                ),
            ],
            col,
            thick,
        )


def _anchor(c, emit, name, x, y, radius):
    """Inscribed screen circle even with a sheared, mirrored or rotated camera."""
    xx, yx = c.user_to_device_distance(1, 0)
    xy, yy = c.user_to_device_distance(0, 1)
    # Lesser singular value of the linear part of the final transform.
    stretch = abs(hypot(xx + yy, yx - xy) - hypot(xx - yy, yx + xy)) / 2
    emit(name, *c.user_to_device(x, y), radius * stretch)


def _pulse(seconds, center, attack, release):
    width = attack if seconds < center else release
    return exp(-(((seconds - center) / width) ** 2))


class _Cue:
    """Time relative to the authored event, independent of the shot length."""

    def __init__(self, pose, u, data):
        duration = max(0.01, float(data.get("duration", 2.15)))
        hit = min(1.0, max(0.0, float(data.get("hit", PEAK[pose]))))
        self.dt = d = (u - hit) * duration
        role = data.get("role")
        energy = min(1.0, max(0.0, float(data.get("energy", 0.65))))
        seed = int(data.get("seed", 0))
        same = data.get("previous_pose") == pose
        keep = data.get("next_pose") == pose
        self.gaze_y = data.get("gaze_y")
        # Repeated camera angles retain most of the existing gesture.
        self.level = level = (0.52 + 0.48 * energy) * (0.64 if same else 1.0)
        pace = 1.13 - 0.29 * energy
        if role in ("turn", "hook"):
            pace *= 0.88
        elif role in ("detail", "explain"):
            pace *= 1.09
        prep = 0.23 * pace
        self.load = _pulse(d, -0.15 * pace, 0.13 * pace, 0.087 * pace)
        self.impact = _pulse(d, 0, 0.082 * pace, 0.145 * pace)
        self.follow = _pulse(d, 0.108 * pace, 0.078 * pace, 0.218 * pace)
        self.release = _pulse(d, 0.26 * pace, 0.115 * pace, 0.25 * pace)
        self.snap = level * (self.impact - 0.38 * self.load - 0.22 * self.release)
        self.drag = level * self.follow
        self.act = a._step((d + prep) / prep)
        if same and pose not in ("tug", "pay"):
            self.act = 0.69 + 0.31 * self.act
        self.rest = a._step((d - 0.25 * pace) / (0.76 * pace)) * (0.16 if keep else 1.0)
        # The eye finds the next target several frames before the hand.
        self.fix = a._step((d + 0.285 * pace) / (0.103 * pace))
        self.search = _pulse(d, -0.242 * pace, 0.115, 0.076)
        self.after = a._step((d - 0.42) / 0.12) * a._step((0.91 - d) / 0.14)
        self.pending = (
            a._step((u * duration - duration + 0.22) / 0.19)
            if data.get("next_pose") and not keep and d > 0.3
            else 0.0
        )
        self.pending *= a._step((d - 0.3) / 0.14)
        self.rebound = data.get("previous_pose") in ("brace", "shock", "tug")
        self.settle = 1 - a._step(u * duration / 0.29)
        # A single return blink only in a long enough pause. Clocked in
        # seconds to avoid stretching closed lids over a long held frame.
        self.blink = 0.0
        j = ((seed * 1103515245 + 12345) >> 16) & 255
        pause = 0.59 + 0.40 * j / 255
        if (j % 3 == 1 or role == "payoff") and (1 - hit) * duration > pause + 0.29:
            self.blink = _pulse(d, pause, 0.038, 0.063)
        self.side = 1 if (j & 1) else -1
        self.phase = min(1.0, max(0.0, PEAK[pose] + d / (2.15 * pace)))


def draw(
    c,
    pose,
    t,
    u,
    x,
    y,
    h,
    lean,
    look,
    *,
    acting=None,
    on_anchor=None,
    on_sole=None,
    on_glass=None
):
    """Return the number of pinned hands. Optional anchors are in device pixels.

    Without acting data use the original V14 timing. V15 accepts a normalized
    hit, duration in seconds, role, energy, seed, previous_pose, next_pose and
    gaze_y (negative is up). The shot clock remains normalized on input.
    """
    if pose in cast41.POSES:
        return cast41.draw(
            c, pose, t, u, x, y, h, lean, look,
            acting=acting, on_anchor=on_anchor, on_sole=on_sole, on_glass=on_glass,
        )
    peak = PEAK[pose]
    u = max(0.0, min(1.0, u))
    cue = _Cue(pose, u, acting) if acting is not None else None
    if cue is not None:
        u = cue.phase

    def hit(at, w):
        return exp(-(((u - at) / w) ** 2))

    def ease(a, b):
        return a_step((u - a) / (b - a))

    a_step = a._step
    beat = u - peak
    breath = sin(t * 2.87)
    act = ease(peak - 0.18, peak)
    rest = ease(peak + 0.14, 0.99)
    snap = (
        hit(peak, 0.071)
        - 0.42 * hit(peak - 0.135, 0.079)
        - 0.21 * hit(peak + 0.125, 0.064)
    )
    drag = hit(peak + 0.06, 0.095)
    if cue is not None:
        act, rest, snap, drag = cue.act, cue.rest, cue.snap, cue.drag
    drift = 0.75 * sin(t * 2.08) + 0.25 * sin(t * 4.22)
    gaze = max(-1, min(1, look)) * 29
    dy = -2
    lid = 0.97
    focus = 0.36
    roll = -0.038 + 0.025 * drift
    shift = 2 * drift
    bend = 3 * breath
    pull = 0.09 * breath + 0.14 * snap
    feet = 0
    hand = "hold"
    angle = 0
    wrist = elbow = None
    blink = hit(peak - 0.13, 0.028) if cue is None else cue.blink
    if pose == "idle":
        glance = ease(0.24, 0.33) - ease(0.66, 0.72)
        if cue is not None:
            glance = cue.after
        gaze *= 1 - 0.55 * glance
        roll += 0.10 * glance
        shift += 6 * glance
        lid -= 0.17 * glance
        pull += 0.34 * snap
    elif pose == "point":
        drive = act - 0.23 * rest
        shift += 12 * drive
        bend += 6 - 9 * drive
        roll += 0.12 * drive - 0.085 * snap
        dy -= 5 * drive
        lid -= 0.19 * (1 - drive)
        focus += 0.28
        hand = "point"
        wrist = (297 + 34 * drive + 7 * snap, 236 - 46 * drive - 13 * snap + 4 * breath)
        elbow = (258 + 25 * drive, 276 - 46 * drive)
        angle = 0.91 - 0.31 * drive - 0.18 * snap
    elif pose == "think":
        nod = hit(0.73, 0.11)
        roll += 0.16 - 0.26 * act + 0.13 * nod
        shift += 9 - 18 * act
        bend += 12 - 10 * act + 8 * nod
        focus = 0.94
        dy = 5 - 14 * ease(0.18, 0.32) + 7 * nod
        lid = 0.76 - 0.17 * act + 0.19 * nod
        hand = "point"
        wrist = (235 + shift + 34 * (1 - act), 236 + bend + 13 * (1 - act))
        angle = -0.98 - 0.23 * act + 0.18 * nod
        elbow = (283 + shift, 284 + bend)
    elif pose == "shock":
        back = act - 0.37 * rest
        roll += 0.16 - 0.34 * back - 0.065 * drag
        shift -= 18 * back + 7 * drag
        bend += 10 - 19 * back - 5 * snap
        pull += 0.52 * back + 0.32 * drag
        gaze *= 1 - 0.48 * hit(peak + 0.07, 0.14)
        dy = -7
        lid = 0.73 + 0.49 * back + 0.12 * snap
        focus = 0.02
        hand = "open"
        wrist = (315 + 10 * back, 225 - 89 * back - 18 * snap + 5 * breath)
        elbow = (272 + 14 * back, 274 - 54 * back)
        angle = 0.72 - 0.57 * back + 0.15 * drag
    elif pose == "brace":
        # Shoulder reacts first, then the weight returns through the hips.
        load = 0.56 + 0.44 * act - 0.26 * rest + 0.16 * hit(0.77, 0.087)
        shift += 31 * load + 9 * snap
        bend += 24 * load + 5 * drag
        roll += 0.22 * load - 0.11 * drag
        pull += 0.50 * load
        focus = 0.95
        lid = 0.84 - 0.27 * load - 0.16 * snap
        feet = 13
        hand = "open"
        wrist = (349 + 15 * load - 15 * drag, 221 - 40 * load + 11 * snap + 3 * breath)
        elbow = (288 + 16 * load, 273 - 29 * load + 18 * drag)
        angle = 0.21 + 0.16 * drag
    elif pose == "tug":
        # Hands never leave the fabric. Sharp pull, elastic slap, recoil.
        pull += 1.21 * snap - 0.27 * hit(0.56, 0.049) + 0.28 * hit(0.66, 0.063)
        bend += 12 - 22 * snap - 9 * act + 8 * drag
        shift -= 6 * drag
        roll += 0.22 - 0.29 * act - 0.12 * drag
        dy = 12 - 17 * ease(0.49, 0.60)
        gaze *= 0.45 + 0.55 * act
        lid = 0.74 + 0.31 * act - 0.52 * hit(0.53, 0.052)
        focus = 0.82 - 0.48 * act
    elif pose == "idea":
        roll += 0.18 - 0.34 * act + 0.07 * rest
        shift += 7 - 19 * act
        bend += 13 - 18 * act - 5 * snap
        lid = 0.56 + 0.61 * act - 0.19 * rest
        focus = 0.86 - 0.79 * act
        dy = 5 - 15 * ease(0.13, 0.26)
        pull += 0.53 * drag
        hand = "point"
        wrist = (
            299 + 8 * act + 7 * snap,
            237 - 108 * act - 17 * snap + 11 * rest + 4 * breath,
        )
        elbow = (284 + 8 * act, 280 - 61 * act)
        angle = -0.68 + 0.27 * act + 0.16 * snap
    elif pose == "pay":
        offer = act - 0.11 * rest
        shift += 16 * offer
        bend += 8 * offer
        roll += 0.17 - 0.25 * offer
        dy = 8 - 13 * ease(0.21, 0.39)
        gaze += 3 * offer
        lid = 0.81 + 0.20 * offer
        hand = "bill"
        wrist = (294 + 48 * offer + 6 * snap, 270 - 56 * offer - 8 * snap + 4 * breath)
        elbow = (264 + 26 * offer, 296 - 45 * offer)
        angle = -0.48 + 0.38 * offer + 0.09 * drag + 0.04 * drift
    elif pose == "hungry":
        rub = sin((u - 0.04) * pi * 3.4)
        shift += 14 + 11 * act
        bend += 13 + 9 * act
        roll += 0.19 - 0.17 * act + 0.08 * rest
        dy = 6 - 9 * act
        lid = 0.67 + 0.40 * act - 0.30 * rest
        focus = 0.26
        hand = "open"
        wrist = (200 + 17 * rub, 282 + 7 * cos((u - 0.04) * pi * 3.4))
        elbow = (290 + 5 * rub, 300)
        angle = -1.43
    else:  # sky retained as a neutral two-handed stance for diagrams.
        roll += 0.05 * act
        shift += 4 * drift

    if cue is not None:
        # The hip and near arm counter the shoulder action. Delay the head
        # and free wrist slightly, without moving either waistband grip alone.
        level = cue.level
        intent = acting.get("intent")
        if intent == "question":
            roll += 0.083 * cue.fix * (1 - cue.rest)
            dy -= 4 * cue.follow
        elif intent == "surprise":
            lid += 0.11 * cue.impact
            bend -= 3 * cue.follow
        elif intent == "explain":
            bend += 4 * cue.release
        direction = -1 if pose in ("idea", "shock", "think", "tug") else 1
        carry = cue.settle if cue.rebound else 0.0
        weight = level * (5 * cue.load - 3 * cue.impact + 2 * cue.release)
        bend += weight + 3 * carry
        shift += direction * level * (-5 * cue.load + 3 * cue.follow - 2 * cue.release)
        roll += (
            direction
            * level
            * (0.045 * cue.follow - 0.03 * cue.release - 0.022 * cue.load)
        )
        roll += 0.035 * carry
        pull += level * (0.12 * cue.follow - 0.05 * cue.release)
        if pose in ("point", "idea", "brace", "pay", "shock"):
            lag = level * (cue.follow - 0.51 * cue.release)
            wrist = (wrist[0] + 3 * lag, wrist[1] + weight * 0.48 - 4 * lag)
            elbow = (elbow[0] + level * 2 * cue.load, elbow[1] + weight * 0.68)
            angle += 0.059 * lag
        if pose in ("idle", "pay", "hungry", "think"):
            gaze += cue.side * 5 * cue.after
        gaze *= 0.69 + 0.31 * cue.fix
        gaze += cue.side * 3.5 * cue.search
        gaze *= 1 - 0.26 * cue.pending
        if cue.gaze_y is not None and pose != "sky":
            target = min(1.0, max(-1.0, float(cue.gaze_y)))
            dy = 0.40 * dy + (8 + 4 * cue.fix) * target
        dy += 2.4 * cue.load - 1.6 * cue.impact
        dy = max(-14, min(14, dy))
        gaze = max(-33, min(33, gaze))
        lid += level * (-0.13 * cue.search + 0.075 * cue.impact - 0.07 * cue.release)
        lid -= 0.045 * cue.pending
        if acting.get("acting29") is not None:
            gaze, dy, roll, lid, focus, bend, shift, blink = acting29.perform(
                acting["acting29"],
                cue.dt,
                gaze,
                dy,
                roll,
                lid,
                focus,
                bend,
                shift,
                blink,
            )
        if acting.get("comic"):
            blink = 0.0 if cue.dt >= 0 else blink
            gaze, dy, roll, lid, focus, pull, blink = reaction23.perform(
                acting["comic"], cue.dt, gaze, dy, roll, lid, focus, pull, blink
            )
        lid = max(0.22, min(1.32, lid))
        focus = min(1, max(0, focus + 0.12 * cue.search - 0.09 * cue.impact))

    c.save()
    c.new_path()
    c.set_line_join(1)
    c.set_line_cap(1)
    c.translate(x, y)
    # Keep the shoe plane parallel to the set. The torso rotates about the
    # belt, while the trousers deform between the two grips and planted hems.
    motion = (acting or {}).get("kinematics", {})
    bend += motion.get("compress", 0)
    if motion:
        feet = 0
    if motion.get("move") == "pendulum":
        wrist = (341, 224)
        elbow = (276, 262)
        angle = 0
    floor = acting.get("floor_angle", radians(lean)) if acting else radians(lean)
    tilt = radians(lean) - floor
    c.rotate(floor)
    c.scale(h / 380, h / 380)
    c.translate(-176, -412)
    left = (96 - 8 * pull, 271 - 27 * pull + 3 * breath)
    corner = (
        (255 + 5 * pull, 269 - 23 * pull - 3 * breath)
        if hand == "hold"
        else (249 + 2 * drift, 290 - 7 * pull)
    )
    pivot = 176 + 40 * sin(tilt)
    c.save()
    c.translate(pivot, 290)
    c.rotate(tilt)
    c.translate(-176, -290)
    a.ribbon(c, t, pull)
    c.restore()
    for index, (sx, shoe_angle) in enumerate(
        [(123 - feet, -0.024), (224 + feet, 0.01)]
    ):
        dx, shoe_dy = motion.get("shoes", ((0, 0), (0, 0)))[index]
        if dx or shoe_dy:
            for color, width in [(a.INK, 29), (a.STEEL, 19)]:
                line(c, [(sx, 355), (sx + dx, 389 + shoe_dy)], color, width)
        c.save()
        c.translate(dx, shoe_dy)
        if on_sole is not None:
            on_sole(*c.user_to_device(sx + 5, 412))
        # A small, hidden steel socket bridges the lifted cuff on a hard tug.
        if pull > 0.5:
            line(c, [(sx, 360), (sx, 384)], a.INK, 31)
            line(c, [(sx, 360), (sx, 384)], a.STEEL, 22)
        a.foot(c, sx, 394, shoe_angle)
        c.restore()
    lower = c.get_matrix()
    c.translate(pivot, 290)
    c.rotate(tilt)
    c.translate(-176, -290)
    upper = c.get_matrix()
    # V12's hip-pivot transform keeps shoulder sockets and neck together.
    c.save()
    c.translate(0, 300)
    c.transform(a.ca.Matrix(1, 0, -shift / 100, 1 - bend / 100, 0, 0))
    c.translate(0, -300)
    a.torso(c)
    c.restore()
    a.arm(
        c,
        (140 + 0.79 * shift, 221 + 0.79 * bend),
        (78 - 10 * pull, 233 - 14 * pull),
        left,
    )
    shoulder = (211 + 0.77 * shift, 223 + 0.77 * bend)
    if hand == "hold":
        a.arm(c, shoulder, (277 + 6 * pull, 229 - 12 * pull), corner)
    elif pose in ("think", "hungry"):
        _reach(c, shoulder, (230, 231 + bend), (244, 239 + bend))
    else:
        _reach(c, shoulder, elbow, wrist)
    # Use the exact same transformed corners even during maximum lean.
    pins = [c.user_to_device(*point) for point in (left, corner)]
    c.set_matrix(lower)
    # V41: each trouser leg follows its own shoe instead of floating above it.
    a.pants(
        c,
        *(c.device_to_user(*point) for point in pins),
        pull,
        t,
        legs=motion.get("shoes"),
    )
    c.set_matrix(upper)
    if hand == "hold":
        a.grip(c, corner, -1)
    a.grip(c, left, 1)
    c.save()
    c.translate(48 + shift, 14 + bend)
    a.head(
        c,
        t,
        2.15 * beat if cue is None else cue.dt,
        0,
        roll,
        gaze,
        dy,
        lid * (1 - 0.97 * blink),
        focus,
        on_glass=on_glass,
    )
    if on_anchor is not None:
        # Reproduce avatar._portrait's pivot. The geometric eye center
        # remains over opaque graphite even during a complete blink.
        c.translate(123, 190)
        c.rotate(roll)
        _anchor(c, on_anchor, "face", 142 - 123, 137 - 190, 26)
    c.restore()
    if on_anchor is not None:
        _anchor(c, on_anchor, "grip", left[0] - 4, left[1] - 1, 11)
    if pose in ("think", "hungry"):
        _reach(c, (244, 239 + bend), elbow, wrist)
    if hand != "hold":
        c.save()
        c.translate(*wrist)
        c.rotate(angle)
        if motion.get("move") == "pendulum":
            action22.prop(c, motion["dt"], motion.get("experiment"))
        elif hand == "point":
            a.point(c, (0, 0))
        elif hand == "open":
            hand_open(c, 0, 0)
        elif hand == "bill":
            _bill(c)
            a.grip(c, (0, 0), -1)
        c.restore()
    c.restore()
    return 2 if hand == "hold" else 1
