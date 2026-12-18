"""Proof of actor visibility from the actual composited layers, independent of the watermark."""

from math import atan2, degrees, hypot, isfinite
from dataclasses import dataclass
import numpy as np
import cairocffi as ca
import player14

# Keep the entire rig, not only its pivot, between the two text lanes.
SAFE = {"short": (53, 567, 951, 1338), "long": (901, 124, 1814, 915)}
CANVAS = {"short": (1080, 1920), "long": (1920, 1080)}
OFFSET = (859, -432)
MIN_HEIGHT = 325
MIN_AREA = 34000
MIN_FACE = 23
MIN_GRIP = 9
MAX_COVER = 0.12
VERSION = "cucla.presence.15"


def mask(surface):
    surface.flush()
    a = np.ndarray(
        (surface.get_height(), surface.get_width()),
        np.uint32,
        buffer=surface.get_data(),
        strides=(surface.get_stride(), 4),
    )
    return (a >> 24).astype("uint8")


def limits(establishing):
    return (
        (158, 10800, 10, 4)
        if establishing
        else (MIN_HEIGHT, MIN_AREA, MIN_FACE, MIN_GRIP)
    )


def check_patch(ink, over, anchor, minimum):
    x, y, r = anchor
    if not all(map(isfinite, anchor)) or r < minimum:
        raise ValueError("Anchor too small")
    k = int(r * 0.8)
    x, y = round(x), round(y)
    if x - k < 0 or y - k < 0 or y + k >= ink.shape[0] or x + k >= ink.shape[1]:
        raise ValueError("Clipped anchor")
    box = np.s_[y - k : y + k + 1, x - k : x + k + 1]
    grid = np.arange(-k, k + 1) ** 2
    disk = (grid[:, None] + grid[None, :]) <= k * k
    if np.min(ink[box][disk]) < 235:
        raise ValueError("Missing actor pixels")
    if np.max(over[box][disk]) > 88:
        raise ValueError("Occluded face or waistband")
    return round(r, 2)


@dataclass
class Actor:
    layer: object
    xy: tuple
    anchors: dict
    grip: int
    feet: tuple
    fmt: str = "short"
    soles: tuple = ()
    glass: tuple = ()
    motion: object = None
    free: bool = False
    pose41: bool = False
    safe_bounds: tuple = None  # opt-in native longform only

    def paint(self, c):
        c.save()
        c.identity_matrix()
        c.set_source_surface(self.layer, *self.xy)
        c.paint()
        c.restore()

    def inspect(self, foreground, *, establishing=False):
        height, area_min, face_min, grip_min = limits(establishing)
        # V41: gag có chủ đích (cast41.FREE_HANDS) được buông cả hai tay khỏi lưng quần.
        if (self.grip not in (1, 2) and not (self.free and self.grip == 0)) or set(self.anchors) != {"face", "grip"}:
            raise ValueError("One visible lead with a hand on the waistband required")
        bounds = self.safe_bounds or SAFE[self.fmt]
        if (foreground.get_width(), foreground.get_height()) != CANVAS[self.fmt]:
            raise ValueError("Wrong foreground")
        ink = mask(self.layer)
        x, y = self.xy
        h, w = ink.shape
        if (
            x < bounds[0]
            or y < bounds[1]
            or x + w > bounds[2]
            or y + h > bounds[3]
            or h < height
        ):
            raise ValueError("Lead outside safe frame")
        foreground.flush()
        top = np.ndarray(
            (h, w),
            np.uint32,
            buffer=foreground.get_data(),
            offset=y * foreground.get_stride() + 4 * x,
            strides=(foreground.get_stride(), 4),
        )
        over = (top >> 24).astype("uint8")
        for sx, sy in self.soles:
            i, j = round(sx - x), round(sy - y)
            if not (
                4 <= i < w - 4
                and 8 <= j <= h
                and np.min(ink[j - 8 : j - 3, i - 3 : i + 4]) >= 220
            ):
                raise ValueError("Shoe detached from sole")
        solid = ink >= 224
        area = int(np.count_nonzero(solid))
        if area < area_min:
            raise ValueError("Lead silhouette too small")
        cover = np.count_nonzero(solid & (over > 100)) / area
        if cover > MAX_COVER:
            raise ValueError("Lead hidden by foreground")
        face = check_patch(ink, over, self.anchors["face"], face_min)
        grip = check_patch(ink, over, self.anchors["grip"], grip_min)
        return dict(
            box=[x, y, x + w, y + h],
            pixels=area,
            face_r=face,
            grip_r=grip,
            occluded=round(cover, 5),
        )


def direct_actor(c, b, t, u, x, y, h, lean, look, target=None, locked=False):
    """Apply the camera, then contain the unbounded vector rig before rasterizing."""
    if not b.get("pose"):
        raise ValueError("No lead assigned")
    fmt = b["performance"]["fmt"]
    native = fmt == "long" and b["performance"].get("layout") == "longform_full_v1"
    bounds = (64, 136, 1856, 930) if native else SAFE[fmt]
    if locked and fmt == "long" and not native:
        x += OFFSET[0]
        y += OFFSET[1]
    ground = 0.0
    if not locked:
        x, y = c.user_to_device(x, y)
        dx, dy = c.user_to_device_distance(1, 0)
        ground = atan2(dy, dx)
        lean += degrees(ground)
        h *= hypot(dx, dy)
    if target:
        tx, ty = c.user_to_device(*target)
        vx, vy = tx - x, ty - (y - h * 0.7)
        distance = max(1, hypot(vx, vy))
        look = vx / distance
        gaze = vy / distance
    else:
        gaze = None
    data = dict(b["performance"], gaze_y=gaze, floor_angle=ground)
    shoes, lenses = [], []
    rec = ca.RecordingSurface(ca.CONTENT_COLOR_ALPHA, None)
    pen = ca.Context(rec)
    anchors = {}

    def mark(name, x, y, r):
        if name in anchors:
            raise ValueError("Multiple actors")
        anchors[name] = x, y, r

    hands = player14.draw(
        pen,
        b["pose"],
        t,
        u,
        x,
        y,
        h,
        lean,
        look,
        acting=data,
        on_anchor=mark,
        on_sole=lambda x, y: shoes.append((x, y)),
        on_glass=lenses.append,
    )
    left, top, w, ht = rec.ink_extents()
    if min(w, ht) < 1 or not all(map(isfinite, (left, top, w, ht))):
        raise ValueError("Empty actor")
    l, r = bounds[0], bounds[2]
    a, d = bounds[1], bounds[3]
    # Scale about the feet, then trim camera travel only where needed.
    k = min(1, (r - l - 4) / w, (d - a - 4) / ht)
    width, height = int(np.ceil(w * k)) + 2, int(np.ceil(ht * k)) + 2
    px = max(l, min(r - width, round(x + (left - x) * k) - 1))
    py = max(a, min(d - height, round(y + (top - y) * k) - 1))
    surface = ca.ImageSurface(ca.FORMAT_ARGB32, width, height)
    draw = ca.Context(surface)
    draw.translate(1, 1)
    draw.scale(k, k)
    draw.translate(-left, -top)
    draw.set_source_surface(rec, 0, 0)
    draw.paint()
    local = {
        key: (1 + (xx - left) * k, 1 + (yy - top) * k, radius * k)
        for key, (xx, yy, radius) in anchors.items()
    }
    feet = (px + 1 + (x - left) * k, py + 1 + (y - top) * k, h * k)
    soles = tuple(
        (px + 1 + (sx - left) * k, py + 1 + (sy - top) * k) for sx, sy in shoes
    )
    glass = tuple(
        ca.Matrix(
            m.xx * k,
            m.yx * k,
            m.xy * k,
            m.yy * k,
            1 + (m.x0 - left) * k,
            1 + (m.y0 - top) * k,
        )
        for m in lenses
    )
    import cast41

    free = b["pose"] in cast41.FREE_HANDS
    return Actor(
        surface, (px, py), local, hands, feet, fmt, soles, glass, free=free, pose41=b["pose"] in cast41.POSES, safe_bounds=bounds if native else None
    )


def verify_composite(actor, final, foreground):
    """Verify samples in the RGB output after all overlays, including the UI.

    At fully opaque pixels in the measured disks the foreground's premultiplied
    color and alpha are sufficient to predict the final RGB to rounding error.
    This also catches an actor layer that was measured but never composited.
    """

    def pixels(surface):
        surface.flush()
        return np.ndarray(
            (surface.get_height(), surface.get_width(), 4),
            np.uint8,
            buffer=surface.get_data(),
            strides=(surface.get_stride(), 4, 1),
        )

    lead = pixels(actor.layer)
    top = pixels(foreground)
    out = pixels(final)
    px, py = actor.xy
    for name, (x, y, r) in actor.anchors.items():
        k = int(0.44 * r)
        i, j = round(y), round(x)
        sample = np.s_[i - k : i + k + 1, j - k : j + k + 1]
        screen = np.s_[i + py - k : i + py + k + 1, j + px - k : j + px + k + 1]
        base = lead[sample].astype(np.int32)
        fg = top[screen].astype(np.int32)
        if np.min(base[..., 3]) < 254:
            raise ValueError("Incomplete lead patch")
        expected = fg[..., :3] + (base[..., :3] * (255 - fg[..., 3:]) + 127) // 255
        if np.max(np.abs(out[screen][..., :3] - expected)) > 2:
            raise ValueError("Lead missing in composite: " + name)


class Evidence:
    """One contiguous beat, summarized without retaining image data."""

    def __init__(self, beat):
        if not beat.get("pose"):
            raise ValueError("Lead required")
        self.beat = beat
        self.cursor = beat["start_frame"]
        self.grips = {"1": 0, "2": 0}
        # V41: gag buông cả hai tay có chủ đích được ghi riêng số khung 0 tay.
        self.free = beat["pose"] in __import__("cast41").FREE_HANDS
        if self.free:
            self.grips["0"] = 0
        self.minimum = {}
        self.cover = 0.0
        self.worst = None
        self.optical_frames = 0
        self.key_min, self.key_max = 1.0, 0.0

    def add(self, index, qa):
        allowed = (0, 1, 2) if self.free else (1, 2)
        if index != self.cursor or qa["grip"] not in allowed or not qa.get("boxes"):
            raise ValueError("Missing or out of order frame")
        optics = qa.get("optics", {})
        stride = self.beat.get("performance", {}).get("move22")
        power = optics.get("key", 0)
        if not (
            0 < power <= 1
            and (
                (0.11 < optics.get("sole_span", 0) < 0.46)
                if stride in ("run", "climb")
                else (0.04 < optics.get("sole_span", 0) < 0.6)
                if self.beat.get("pose") in __import__("cast41").POSES
                else 0.24 < optics.get("sole_span", 0) < 0.36
            )
            and optics.get("shadow") is (self.beat["place"] != "orbit")
        ):
            raise ValueError("Missing optical check")
        self.key_min = min(power, self.key_min)
        self.key_max = max(power, self.key_max)
        self.optical_frames += 1
        p = qa["presence"]
        for field in ("pixels", "face_r", "grip_r"):
            self.minimum[field] = min(self.minimum.get(field, float("inf")), p[field])
        if p["occluded"] >= self.cover:
            self.worst = index
            self.cover = p["occluded"]
        self.grips[str(qa["grip"])] += 1
        self.cursor += 1

    def finish(self):
        if self.cursor != self.beat["end_exclusive"]:
            raise ValueError("Incomplete lead coverage")
        n = self.cursor - self.beat["start_frame"]
        return dict(
            beat_id=self.beat["beat_id"],
            frames=n,
            grips=self.grips,
            pose=self.beat["pose"],
            safe_text_frames=n,
            lead_frames=n,
            optical_frames=self.optical_frames,
            key_range=[self.key_min, self.key_max],
            minima=self.minimum,
            maximum_cover=self.cover,
            most_covered_frame=self.worst,
        )


def validate(plan, rows):
    if plan.get("visual_setup") == "cucla_v22":
        from v22_sets import engine
        return engine.validate_rows(plan, rows)
    if (
        plan.get("edition") not in (15, 16)
        or plan.get("lead_required") is not True
        or not rows
    ):
        raise ValueError("Missing V15 lead policy")
    if CANVAS.get(plan["fmt"]) != (plan["width"], plan["height"]):
        raise ValueError("Framing mismatch")
    start = 0
    for b, row in zip(plan["beats"], rows, strict=True):
        n = b["end_exclusive"] - b["start_frame"]
        _, area_min, face_min, grip_min = limits(b.get("wide34", False))
        if not (
            b["start_frame"] == start
            and n > 0
            and row["beat_id"] == b["beat_id"]
            and row["pose"] == b["pose"]
            and b["pose"] in player14.PEAK
            and row["frames"] == row["lead_frames"] == row["safe_text_frames"] == n
            and set(row["grips"])
            == ({"0", "1", "2"} if b["pose"] in __import__("cast41").FREE_HANDS else {"1", "2"})
            and all(type(v) == int and v >= 0 for v in row["grips"].values())
            and sum(row["grips"].values()) == n
            and row["minima"]["pixels"] >= area_min
            and row["minima"]["face_r"] >= face_min
            and row["minima"]["grip_r"] >= grip_min
            and 0 <= row["maximum_cover"] <= MAX_COVER
        ):
            raise ValueError("Lead coverage gap at " + b["beat_id"])
        if plan["edition"] == 16 and not (
            row.get("optical_frames") == n
            and len(row.get("key_range", [])) == 2
            and 0 < row["key_range"][0] <= row["key_range"][1] <= 1
        ):
            raise ValueError("Incomplete lighting evidence")
        start += n
    if start != plan["frames"]:
        raise ValueError("Wrong total frame count")
    return start
