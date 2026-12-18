import unittest
from pathlib import Path
import director14, road35, stage14


class Continuity(unittest.TestCase):
    def test_planted(self):
        for scale in (0.67, 0.82, 1.02, 1.04):
            for i in range(356):
                contact = 0
                for side in (0, 1):
                    for pair in (0, 1):
                        x, y = road35.step(i, side, pair)
                        x1, y1 = road35.step(i + 1, side, pair)
                        contact += y == 0
                        if y == y1 == 0:
                            self.assertAlmostEqual(scale * (x1 - x), scale)
                self.assertGreaterEqual(contact, 2)
        for dist in (0, 178 * 4, 178 * 5):
            for i in range(4):
                self.assertEqual(road35.step(dist, i // 2, i % 2)[1], 0)

    def test_tracking(self):
        last = 0
        for n in range(1, 14):
            for i in range(101):
                x = road35.pan(n, i / 100)
                self.assertTrue(0 <= x - last <= 15)
                if n != 6:
                    self.assertEqual(x, last)
                last = x
        self.assertEqual(last, 864)

    def test_joins(self):
        plan = director14.read(Path(__file__).parent / "stories35/loi_mon.json")
        last = None
        for i, b in enumerate(plan["beats"]):
            for f in [b["start_frame"], b["end_exclusive"] - 1]:
                s, q = stage14.frame(plan, i, f)
                self.assertEqual(q["presence"]["occluded"], 0)
                x1, y1, x2, y2 = q["presence"]["box"]
                if last and f == b["start_frame"]:
                    self.assertLess(abs(last - (x1 + x2) / 2), 76)
                last = (x1 + x2) / 2

    def test_run_optics(self):
        from tools.studio14 import visit
        plan = director14.read(Path(__file__).parent / "stories35/loi_mon.json")
        self.assertEqual(visit(plan, 5)["optical_frames"], 162)
