import json, unittest
import director14 as D, sound14, story19
from pathlib import Path
import numpy as np

P = Path(__file__).parent / "stories19"
A = P / "may_rieng.json"
B = P / "nang_mua.json"


class Story(unittest.TestCase):
    def test_structure(self):
        for fmt in ("short", "long"):
            for p in D.batch([A, B], fmt):
                self.assertGreater(p["story_report"]["exploration"], 0.55)
                self.assertTrue(all(b["pose"] for b in p["beats"]))
                y, r = sound14.build(p)
                self.assertTrue(np.isfinite(y).all())
                self.assertEqual(len(y), p["frames"] * 1600)
                self.assertIsNone(r["voice"])

    def test_memory(self):
        rows = D.read(A)["beats"]
        self.assertGreater(rows[-1]["experience"]["wetness"], 0.7)
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(
                story19.sample(a, 1)["experience"]["wetness"],
                story19.sample(b, 0)["experience"]["wetness"],
            )

    def test_history(self):
        with self.assertRaisesRegex(ValueError, "Repeated"):
            D.batch([A, B, A], "short")

    def test_broken(self):
        for i, k, v in [
            (0, "seconds", 6),
            (2, "step", "verify"),
            (4, "cause", "khác"),
            (6, "spoken", "Xong rồi"),
            (3, "act", "problem"),
        ]:
            data = json.loads(A.read_bytes())
            data["beats"][i][k] = v
            with self.assertRaises(ValueError):
                D.direct(data)
