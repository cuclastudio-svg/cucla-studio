from pathlib import Path
import json, unittest
import numpy as np
import director14, world20, sound14, ambient20

P = Path(__file__).parent / "stories20"


class Worlds(unittest.TestCase):
    def test_levels(self):
        for name in ("reef", "crater"):
            b = director14.read(P / (name + ".json"))["beats"]
            for a, z in zip(b, b[1:]):
                self.assertAlmostEqual(world20.sample(a, 1), world20.sample(z, 0))
            self.assertEqual(world20.sample(b[-1], 0.5), 0)
            if name == "crater":
                self.assertGreater(b[-1]["soot"], 0.5)
                self.assertEqual(b[-1]["soot"], b[-2]["soot"])

    def test_range(self):
        data = json.loads((P / "reef.json").read_bytes())
        for bad in (None, False, -1, 2, float("nan")):
            data["beats"][1]["level"] = bad
            with self.assertRaises(ValueError):
                director14.direct(data)

    def test_silence(self):
        y = np.zeros((96000, 2), np.float32)
        ambient20.apply(
            [
                dict(place="crater", start=0, end=1, level_from=1, level=0),
                dict(place="crater", start=1, end=2, level_from=0, level=0),
            ],
            y,
            48000,
        )
        self.assertTrue(np.any(y[:48000]))
        self.assertFalse(np.any(y[48000:]))

    def test_premix(self):
        for fmt in ("short", "long"):
            for p in director14.batch(sorted(P.glob("*.json")), fmt):
                y, r = sound14.build(p)
                self.assertEqual(len(y), 1600 * p["frames"])
                self.assertTrue(np.max(abs(y)) < 0.881)
                self.assertEqual(len(r["ambience"]), len(p["beats"]))
                self.assertIsNone(r["voice"])
