"""Timed expression accents in original rig units. Positive y looks down."""

from ink import smooth

EMOTIONS = ("doubt", "panic", "focus", "relief", "smug")


def perform(emotion, dt, gaze, dy, roll, lid, focus, bend, shift, blink):
    """Use real seconds from contact. Do not change the actor's floor or grips."""

    def window(start, stop, ease_in=0.11, ease_out=0.16):
        return smooth((dt - start) / ease_in) * smooth((stop - dt) / ease_out)

    def mix(value, target, weight):
        return value + (target - value) * weight

    # Eye leads the head. The torso follows a few frames later.
    if emotion == "doubt":
        glance = window(-0.32, 0.23)
        tilt = window(-0.19, 0.54, 0.19, 0.23)
        gaze = mix(gaze, -22, glance)
        dy = mix(dy, 7, glance)
        roll -= 0.14 * tilt
        lid = mix(lid, 0.53, tilt)
        focus = mix(focus, 0.94, tilt)
        shift -= 7 * tilt
    elif emotion == "panic":
        widen = window(-0.15, 0.39, 0.08, 0.18)
        flinch = window(-0.06, 0.28, 0.10, 0.17)
        check = window(0.22, 0.67)
        lid = mix(lid, 1.26, widen)
        focus = mix(focus, 0.03, widen)
        gaze = mix(gaze, 0, widen)
        dy = mix(dy, 12, check)
        roll -= 0.095 * flinch
        shift -= 7 * flinch
        bend -= 6 * flinch
        blink *= 1 - check
    elif emotion == "focus":
        aim = window(-0.48, 0.45, 0.15, 0.23)
        set_body = window(-0.31, 0.31)
        lid = mix(lid, 0.67, aim)
        focus = mix(focus, 0.98, aim)
        # Preserve authored direction toward the physical target.
        gaze = mix(gaze, 29 if gaze >= 0 else -29, aim * 0.4)
        roll += 0.05 * set_body
        shift += 5 * set_body
    elif emotion == "relief":
        breathe = window(0.02, 0.94, 0.31, 0.35)
        blink = max(blink, window(0.12, 0.35, 0.07, 0.11))
        roll += 0.08 * breathe
        bend += 8 * breathe
        lid = mix(lid, 0.72, breathe)
        focus = mix(focus, 0.14, breathe)
        gaze = mix(gaze, 0, breathe)
    elif emotion == "smug":
        aside = window(-0.08, 0.74, 0.14, 0.20)
        lift = window(0.03, 0.67, 0.17, 0.18)
        gaze = mix(gaze, 0, aside)
        dy = mix(dy, 1, aside)
        lid = mix(lid, 0.54, aside)
        focus = mix(focus, 0.85, aside)
        roll -= 0.115 * lift
        bend -= 6 * lift
    else:
        raise ValueError("Unknown acting29 emotion " + str(emotion))
    return gaze, dy, roll, lid, focus, bend, shift, blink
