"""Check the actual painted hand coordinates on the presenter timeline."""

import sys, json, bisect
from pathlib import Path
from unittest.mock import patch
import numpy as np
import cairocffi as ca

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, avatar, acting12, host12, pacing12


def audit():
    total = {"one": 0, "two": 0, "lead": 0, "host": 0}
    sizes = {}
    pants, grip = avatar.pants, avatar.grip

    def belt(c, left, right, *args):
        anchors.extend([c.user_to_device(*left), c.user_to_device(*right)])
        pants(c, left, right, *args)

    def hand(c, wrist, *args):
        hands.append(c.user_to_device(*wrist))
        grip(c, wrist, *args)

    with patch.object(avatar, "pants", belt), patch.object(avatar, "grip", hand):
        for n in range(2100):
            i = bisect.bisect_right(board.CUTS, n / 30) - 1
            t = n / 30 - board.CUTS[i]
            lead = pacing12.is_lead(i, t)
            w, h = (480, 480) if lead else (avatar.W, avatar.H)
            pad = 64
            anchors, hands = [], []
            surf = ca.ImageSurface(ca.FORMAT_ARGB32, w + 2 * pad, h + 2 * pad)
            c = ca.Context(surf)
            c.translate(pad, pad)
            if lead:
                kind = "lead"
                count = acting12.draw(c, lead[2], (n - lead[0]) / 30)
            else:
                kind = "host"
                count = host12.host(c, 0, 0, h, i, t).gripping
            actual = sum(p in hands for p in anchors)
            if (
                len(anchors) != 2
                or count != actual
                or not actual
                or anchors[0] not in hands
            ):
                raise ValueError(f"Grip mismatch at frame {n}")
            a = (
                np.frombuffer(surf.get_data(), np.uint32).reshape(
                    h + 2 * pad, w + 2 * pad
                )
                >> 24
            )
            xs = np.flatnonzero(a.any(axis=0)) - pad
            ys = np.flatnonzero(a.any(axis=1)) - pad
            if xs[0] < 0 or xs[-1] >= w or ys[0] < 0 or ys[-1] >= h:
                raise ValueError(f"Clipped at frame {n}")
            bounds = sizes.setdefault(kind, [w, h, 0, 0])
            sizes[kind] = [
                min(bounds[0], int(xs[0])),
                min(bounds[1], int(ys[0])),
                max(bounds[2], int(xs[-1])),
                max(bounds[3], int(ys[-1])),
            ]
            total[kind] += 1
            total["two" if actual == 2 else "one"] += 1
    return dict(frames=2100, grips=total, alpha_bounds=sizes)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
