"""Seventh production role: independently reject unsafe or crowded compositions."""

from dataclasses import dataclass

SAFE = (100, 220, 850, 1450)


@dataclass(frozen=True)
class Layout:
    title: tuple
    subject: tuple
    mascot: tuple
    takeaway: tuple


# Slots are absolute portrait coordinates. Neither branding nor debug labels are narrative layers.
LAYOUTS = {
    "hero": Layout(
        (115, 395, 835, 515),
        (125, 535, 825, 1140),
        (110, 1190, 335, 1430),
        (355, 1195, 840, 1425),
    ),
    "reveal": Layout(
        (115, 1055, 835, 1160),
        (125, 345, 825, 1025),
        (110, 1200, 335, 1430),
        (355, 1200, 840, 1425),
    ),
    "split": Layout(
        (115, 395, 835, 515),
        (345, 555, 845, 1160),
        (110, 780, 325, 1030),
        (135, 1230, 815, 1420),
    ),
}
SCENES = {
    "hook": "hero",
    "fire": "hero",
    "engine": "split",
    "pressure": "reveal",
    "lungs": "hero",
    "blood": "reveal",
    "sky": "hero",
    "water": "hero",
    "return": "reveal",
    "limits": "hero",
    "ending": "hero",
}


def rect_ok(a, b=SAFE):
    return b[0] <= a[0] < a[2] <= b[2] and b[1] <= a[1] < a[3] <= b[3]


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def check(kind, actual):
    expected = LAYOUTS[SCENES[kind]]
    assert set(actual) == {"title", "subject", "mascot", "takeaway"}, actual
    for k, b in actual.items():
        assert rect_ok(b, getattr(expected, k)), (kind, k, b, getattr(expected, k))
    for i, (k, a) in enumerate(actual.items()):
        for j, b in list(actual.items())[i + 1 :]:
            assert not overlap(a, b), (kind, k, j, a, b)
    # Actual visible narrative geometry, not just declared slot boundaries.
    assert max(b[3] for b in actual.values()) >= 1330, (kind, "bottom underused")
    assert (
        max(b[3] for b in actual.values()) - min(b[1] for b in actual.values()) >= 850
    ), (kind, "compressed narrative")
    assert actual["subject"][3] - actual["subject"][1] >= 320, (
        kind,
        "subject too small",
    )
    return True


# 7.1 motion-safe staging. Transition paths travel through a free left rail
# only in split shots, while the lower caption/takeaway is absent.
SAFE_BY_FORMAT = {"short": SAFE, "long": (80, 60, 1840, 1020)}


def slots(k, fmt, captions=False):
    layout = SCENES[k]
    if fmt == "long":
        regions = dict(
            title=(110, 166, 862, 318),
            subject=(896, 100, 1825, 970),
            mascot=(130, 565, 760, 1010),
            takeaway=(112, 350, 860, 552),
            watermark=(80, 60, 380, 119),
        )
        if layout == "reveal":
            regions.update(
                title=(900, 84, 1816, 220),
                subject=(878, 238, 1820, 988),
                takeaway=(108, 245, 854, 493),
                mascot=(140, 514, 804, 984),
            )
        if k == "blood":
            regions.update(
                title=(788, 120, 1672, 256),
                subject=(673, 290, 1810, 974),
                takeaway=(95, 220, 655, 498),
                mascot=(97, 540, 646, 1010),
            )
        if k == "sky":
            regions.update(
                title=(558, 103, 1375, 240),
                subject=(910, 245, 1740, 993),
                takeaway=(97, 305, 875, 521),
            )
        return regions
    if fmt != "short":
        raise ValueError(fmt)
    base = LAYOUTS[layout]
    r = dict(
        title=base.title,
        subject=base.subject,
        mascot=(105, 1168, 349, 1448),
        takeaway=base.takeaway,
        watermark=(100, 220, 390, 282),
    )
    if layout == "hero":
        r.update(title=(115, 335, 835, 461), subject=(111, 475, 839, 1156))
    if layout == "split":
        r.update(
            title=(115, 341, 835, 470),
            subject=(351, 500, 845, 1190),
            mascot=(104, 686, 347, 1040),
        )
    if captions:
        r.update(
            caption=(100, 1210, 850, 1448),
            takeaway=(352, 1000, 845, 1198),
            mascot=(104, 956, 345, 1200),
            title=(115, 300, 835, 416),
            subject=(120, 422, 834, 950),
        )
        if layout == "split":
            r.update(subject=(345, 430, 845, 964), mascot=(104, 635, 340, 946))
    return r


def validate_visible(boxes, fmt):
    import itertools

    if not {"subject", "mascot", "watermark"} <= boxes.keys():
        raise ValueError("missing layer")
    for role, box in boxes.items():
        if not rect_ok(box, SAFE_BY_FORMAT[fmt]):
            raise ValueError(("unsafe", role, box))
    for (a, x), (b, y) in itertools.combinations(boxes.items(), 2):
        if overlap(x, y):
            raise ValueError(("overlap", a, x, b, y))
