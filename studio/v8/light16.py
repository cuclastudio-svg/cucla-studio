"""Shared practical lights, metal edge light and a two-point ground contact.

World lights cross the camera once. All shading is local to the final actor
layer and precedes the V15 visibility proof. No state from a previous frame.
"""

from dataclasses import dataclass
from math import hypot, atan2, exp, isfinite
import cairocffi as ca
import sets14
from ink import rgb, glow, smooth, src


@dataclass(frozen=True)
class Key:
    source: tuple
    tint: tuple
    power: float
    depth: float
    phase: float = 0.0


def daylight(action, u):
    if action == "cover":
        return 0.92 - 0.90 * smooth(u / 0.87)
    if action == "corona":
        return 0.02
    if action == "filter":
        return 0.02 + 0.93 * smooth(u)
    if action == "crescent":
        return 1 - 0.66 * smooth(u)
    return 1.0


def resolve(c, b, t, u, shift, brake_at, solar):
    """Solar position comes from the drawing, including the orbit diagram."""
    place = b["place"]
    if place == "market":
        x, y, p = sets14.market_lamp(520, t, shift)
        return Key(c.user_to_device(x, y), rgb("FFDA76"), p, 0.15)
    if place == "tram":
        phase = (-sets14.tram_travel(t, brake_at) * 901) % 635
        return Key(
            c.user_to_device(740 + 0.36 * shift, 688), rgb("ABECFF"), 0.90, 0.13, phase
        )
    if place == "ridge":
        v = daylight(b["action"], u)
        tint = tuple(a + (z - a) * v for a, z in zip(rgb("93CCFF"), rgb("FFDA87")))
        return Key(
            c.user_to_device(*(solar or (634, 770))), tint, 0.44 + 0.55 * v, 0.19
        )
    if place == "orbit":
        return Key(
            c.user_to_device(*(solar or (780, 575))),
            rgb("FFD69B") if solar else rgb("98D7FF"),
            0.82 if solar else 0.57,
            0,
        )
    raise ValueError("Missing lighting for set")


def _glass(c, m, key, dx, dy, power):
    # Specular stripes slide within each actual lens as its normal rotates.
    # The clip is inset from the existing brass rim in avatar._lens space.
    c.save()
    c.set_matrix(m)
    c.move_to(-27, -10)
    for xy in [(-20, -15), (21, -15), (27, -9), (27, 4), (16, 14), (-16, 14), (-27, 4)]:
        c.line_to(*xy)
    c.close_path()
    c.clip()
    normal = (m.xx * dx + m.yx * dy) / hypot(m.xx, m.yx)
    x = 21 * normal
    g = ca.LinearGradient(x - 10, -5, x + 10, 5)
    for k, a in [(0, 0), (0.32, 0.14), (0.45, 0.66), (0.57, 0.76), (0.62, 0.2), (1, 0)]:
        g.add_color_stop_rgba(k, *key.tint, a * power)
    c.set_source(g)
    c.paint()
    glow(c, x + 4, -6, 7, "FFFFFF", 0.87 * power)
    c.restore()


def illuminate(actor, key, place, c, shift):
    x, y = actor.xy
    fx, fy, r = actor.anchors["face"]
    dx, dy = key.source[0] - x - fx, key.source[1] - y - fy
    length = max(1, hypot(dx, dy))
    dx, dy = dx / length, dy / length
    power = key.power
    if place == "tram":
        # A passing post interrupts the window key, never the ceiling fill.
        wx, wy = c.device_to_user(x + fx, y + fy)
        distance = (
            wx - 0.36 * shift + (wy - 1062) * 108 / 408 - key.phase + 317.5
        ) % 635 - 317.5
        power *= 1 - 0.53 * exp(-((distance / 62) ** 2))
    layer = actor.layer
    h = actor.feet[2]
    pen = ca.Context(layer)
    pen.set_operator(ca.OPERATOR_ATOP)
    # The inverted shifted silhouette yields a clean inward rim, with no
    # expansion of the approved outline or modification of the face and grip.
    rim = ca.ImageSurface(ca.FORMAT_A8, layer.get_width(), layer.get_height())
    mask = ca.Context(rim)
    mask.set_source_rgba(1, 1, 1, 1)
    mask.paint()
    mask.set_operator(ca.OPERATOR_DEST_OUT)
    mask.mask_surface(layer, -dx * h * 0.012, -dy * h * 0.012)
    pen.set_source_rgba(*key.tint, 0.77 * power)
    pen.mask_surface(rim, 0, 0)
    for m in actor.glass:
        _glass(pen, m, key, dx, dy, power)
    return power


def ground(c, actor, key, power):
    """Foreshorten the actor silhouette around the line through both soles."""
    (lx, ly), (rx, ry) = actor.soles
    x, y, h = actor.feet
    if actor.motion:
        # Contact and cast shadow have different positions during flight.
        c.save()
        c.identity_matrix()
        lift = actor.motion["air"] * h / 380
        for i, (px, py) in enumerate(actor.soles):
            dy = actor.motion["shoes"][i][1]
            c.save()
            c.translate(
                px,
                (
                    py + lift + max(0, -dy) * h / 380
                    if actor.motion["move"] == "run"
                    else py + lift
                ),
            )
            c.scale(0.16 * h + lift * 0.22, 0.029 * h + 0.04 * lift)
            glow(c, 0, 0, 1, "010719", 0.95 / (1 + lift / 55 + max(0, -dy) / 14))
            c.restore()
        c.restore()
        return
    angle = atan2(ry - ly, rx - lx)
    if key.depth == 0:
        return
    c.save()
    c.identity_matrix()
    c.translate(x, y)
    c.rotate(angle)
    # Very short floor projection. The tip fades before the counter edge.
    sx, sy = key.source
    side = max(-0.38, min(0.38, (x - sx) / max(140, y - sy) * 0.42))
    c.save()
    c.rectangle(-h * 1.4, -2, h * 2.8, h * key.depth + 3)
    c.clip()
    grad = ca.LinearGradient(0, 0, 0, h * key.depth)
    for t, a in [(0, 0.54), (0.48, 0.31), (1, 0)]:
        grad.add_color_stop_rgba(t, *rgb("030B20"), a * power)
    c.set_source(grad)
    c.transform(ca.Matrix(1, 0, -side, -key.depth, 0, 0))
    c.rotate(-angle)
    c.mask_surface(actor.layer, actor.xy[0] - x, actor.xy[1] - y)
    c.restore()
    for px, py in actor.soles:
        c.save()
        c.translate(*c.device_to_user(px, py))
        c.scale(0.145 * h, 0.026 * h)
        glow(c, 0, 0, 1, "010719", 0.98)
        c.restore()
    c.restore()


def apply(c, actor, b, key, shift):
    pose41 = getattr(actor, "pose41", False)
    # V41: khi quay lưng không thấy mắt kính (0 kính là hợp lệ); chân có thể nhấc/xoay.
    if len(actor.soles) != 2 or len(actor.glass) not in ((2,) if not pose41 else (0, 2)):
        raise ValueError("Incomplete rig")
    x, y, h = actor.feet
    (lx, ly), (rx, ry) = actor.soles
    width = hypot(rx - lx, ry - ly) / h
    if pose41:
        if not all(isfinite(v) for v in (lx, ly, rx, ry, width)):
            raise ValueError("Invalid sole plane")
    elif actor.motion:
        (ax, ay), (bx, by) = actor.motion["shoes"]
        expected = hypot(101 + bx - ax, by - ay) / 380
        if (
            abs(width - expected) > 0.0001
            or abs(ly - ry) > (abs(ay - by) / 380 + 0.006) * h
        ):
            raise ValueError("Incorrect stride")
    elif not (0.24 < width < 0.36 and abs(ly - ry) < 0.006 * h):
        raise ValueError("Invalid sole plane")
    if not (
        all(isfinite(z) for z in (*key.source, *key.tint, key.power))
        and 0 < key.power <= 1
    ):
        raise ValueError("Invalid sole plane or light")
    power = illuminate(actor, key, b["place"], c, shift)
    ground(c, actor, key, power)
    return dict(key=round(power, 5), sole_span=round(width, 5), shadow=bool(key.depth))
