"""Validate hand contacts and the unframed silhouette over the complete master timeline."""

import sys, json, math
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, avatar as a, cairocffi as ca
from unittest.mock import patch
from collections import Counter
from dataclasses import replace


def validate(out):
    # Offscreen alpha masks of the actual waist and each glove. Detect a grip
    # that has been translated away, even if the logical anchors still agree.
    def track(fn, key):
        def paint(c, *args):
            fn(c, *args)
            if key == "grip" and args[-1] not in (1, -1):
                return
            surface = ca.ImageSurface(ca.FORMAT_A8, 420, 440)
            probe = ca.Context(surface)
            probe.set_matrix(c.get_matrix())
            probe.set_line_join(ca.LINE_JOIN_ROUND)
            probe.set_line_cap(ca.LINE_CAP_ROUND)
            fn(probe, *args)
            surface.flush()
            layers.setdefault(key, []).append(
                np.frombuffer(surface.get_data(), np.uint8).copy().reshape(440, 420)
            )

        return paint

    counts = Counter()
    minima = {}
    edge = 100
    with patch.object(a, "grip", track(a.grip, "grip")), patch.object(
        a, "pants", track(a.pants, "waist")
    ):
        for i, row in enumerate(board.STORY):
            for n in range(row[1] * 30):
                layers = {}
                target = ca.ImageSurface(ca.FORMAT_A8, 420, 440)
                p = a.actor(ca.Context(target), i, n / 30)
                target.flush()
                pixels = np.frombuffer(target.get_data(), np.uint8).reshape(440, 420)
                yy = np.flatnonzero(np.any(pixels, axis=1))
                xx = np.flatnonzero(np.any(pixels, axis=0))
                edge = min(
                    edge, int(xx[0]), int(yy[0]), 419 - int(xx[-1]), 439 - int(yy[-1])
                )
                assert edge > 0 and not pixels[0, 0]
                assert replace(p, left_hand=(0, 0)).gripping == p.gripping - 1
                counts[p.mode] += 1
                assert (
                    len(layers["grip"]) == p.gripping == (2 if p.mode == "hold" else 1)
                )
                for j, mask in enumerate(layers["grip"]):
                    x, y = (p.left, p.corner)[j]
                    x, y = round(x), round(y)
                    roi = np.s_[y - 10 : y + 12, x - 17 : x + 18]
                    overlap = int(
                        np.sum((mask[roi] > 200) & (layers["waist"][0][roi] > 200))
                    )
                    assert overlap >= 140, (i, n, j, overlap)
                    key = ["left", "right"][j]
                    minima[key] = min(minima.get(key, 999), overlap)
    result = dict(
        frames=sum(counts.values()),
        by_action=dict(counts),
        minimum_overlap_px=minima,
        minimum_sprite_padding_px=edge,
        scope="Cairo 420x440 source. Count opaque pixels shared by each glove and waistband at each grip. Final MP4 framing checked separately.",
    )
    (out / "grip.json").write_text(json.dumps(result, indent=2))
    print(result)


if __name__ == "__main__":
    validate(Path(sys.argv[1]))
