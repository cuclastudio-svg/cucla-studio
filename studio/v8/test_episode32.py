import json, unittest
from pathlib import Path
import director14, action22, stage14, review26, cinema24
from tools import qa27
from visual30 import flight

EPISODE = Path(__file__).parent / "stories32/cu_nhay.json"


class Episode(unittest.TestCase):
    def test_distance(self):
        for k in range(17):
            x, y = flight(k / 16, 1)
            xx, yy = flight(k / 16, 2)
            self.assertEqual(2 * (x - 302), xx - 302)
            self.assertEqual(y, yy)
        self.assertEqual(flight(0.5, 1)[1], 1152)

    def test_replay(self):
        plans = [director14.read(EPISODE, f) for f in ("short", "long")]
        self.assertEqual(qa27.clock(plans[0]), qa27.clock(plans[1]))
        for p in plans:
            review26.preflight(p)
            self.assertTrue(1800 <= p["frames"] <= 2700)
            self.assertEqual(1, sum("still24" in b for b in p["beats"]))
            jumps = [b for b in p["beats"] if b["move"] == "jump"]
            self.assertEqual([b["trial_speed"] for b in jumps], [1, 1, 2])
            for b in jumps:
                for k in range(17):
                    u = (
                        b["performance"]["hit"]
                        + (0.64 * (k / 16 - 1)) / b["performance"]["duration"]
                    )
                    self.assertEqual(stage14.camera(b, u), (1, 0, 0, 0))
                    q = action22.sample(b, u)
                    x, y = flight(k / 16, b["trial_speed"])
                    self.assertAlmostEqual(q["x"], x)
                    self.assertAlmostEqual(q["y"], y)

    def test_trial_protection(self):
        import lens28

        b = director14.read(EPISODE)["beats"][4]
        with self.assertRaises(ValueError):
            lens28.prepare(dict(b, shot="chase"))
        with self.assertRaises(ValueError):
            lens28.prepare(dict(b, trial_speed=3))

    def test_frame_samples(self):
        for fmt in ("short", "long"):
            p = director14.read(EPISODE, fmt)
            for i, b in enumerate(p["beats"]):
                s, q = stage14.frame(p, i, b["hit_frame"])
                self.assertGreaterEqual(q["grip"], 1)
