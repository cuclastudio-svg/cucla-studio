from pathlib import Path
import unittest
import action22 as A, director14 as D, sound14
import numpy as np

P = Path(__file__).parent / "stories22/ice.json"


class Movement(unittest.TestCase):
    def setUp(self):
        self.plan = D.read(P)
        self.beats = {b["move"]: b for b in self.plan["beats"]}

    def state(self, m, d):
        b = self.beats[m]
        p = b["performance"]
        return A.sample(b, p["hit"] + d / p["duration"])

    def test_support(self):
        def foot(d):
            s = self.state("run", d)
            return s["x"] + s["shoes"][0][0] * 420 / 380

        self.assertAlmostEqual(foot(0.02), foot(0.18))

    def test_jump(self):
        self.assertGreater(self.state("jump", -0.32)["air"], 90)
        self.assertEqual(self.state("jump", 0)["air"], 0)
        self.assertGreater(self.state("jump", 0.06)["compress"], 25)

    def test_step(self):
        for dt, count in [(-0.8, 0), (-0.41, 1), (0.01, 2)]:
            s = self.state("climb", dt)
            for i, (dx, dy) in enumerate(s["shoes"]):
                above = s["x"] + (dx + (-48, 53)[i]) * 420 / 380 > 406 + 95 * 420 / 380
                self.assertEqual(above, i >= 2 - count)
                self.assertAlmostEqual(
                    s["y"] + dy * 420 / 380, 1268 - (20 * 420 / 380 if above else 0)
                )

    def test_recover(self):
        self.assertGreater(self.state("fall", 0)["compress"], 60)
        self.assertLess(self.state("fall", 0.9)["compress"], 1)

    def test_clock(self):
        for fmt in ("short", "long"):
            p = D.read(P, fmt)
            y, r = sound14.build(p)
            self.assertTrue(np.isfinite(y).all())
            self.assertEqual(
                [b["hit_frame"] for b in p["beats"]], [q["frame"] for q in r["events"]]
            )
            self.assertEqual(len(r["contacts"]), 6)
