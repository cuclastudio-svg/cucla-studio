import unittest
from math import sin, pi
from pathlib import Path
import director14, stage14, road35


class Road(unittest.TestCase):
    def test_detours(self):
        for d in range(-134, 135):
            x, y = road35.crossing(d)
            self.assertAlmostEqual(x, 289 + 27 * sin((y - 43) * 0.025), places=4)
            self.assertAlmostEqual(y, 332 - d * sin(pi * (x - 15) / 560), places=4)

    def test_board(self):
        plan = director14.read(Path(__file__).parent / "stories35/loi_mon.json")
        self.assertTrue(all(b.get("road35") for b in plan["beats"]))
        self.assertIn(plan["story"]["answer"], plan["beats"][-2]["spoken"])
        for i, b in enumerate(plan["beats"]):
            for p in (0, 0.32, 0.66, 0.97):
                f = b["start_frame"] + int(p * (b["end_exclusive"] - b["start_frame"]))
                _, q = stage14.frame(plan, i, f)
                self.assertEqual(q["presence"]["occluded"], 0)
