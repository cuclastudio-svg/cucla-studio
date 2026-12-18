import json, unittest
from pathlib import Path
import numpy as np
import director14 as D, stage14, reaction23 as R, sound14

ROOT = Path(__file__).parent


def wallet():
    return json.loads((ROOT / "topics14/quen_vi.json").read_bytes())


class Comedy(unittest.TestCase):
    def test_plan(self):
        for fmt, span in [("short", 23), ("long", 30)]:
            p = D.direct(wallet(), fmt)
            q = [b["performance"]["comic"] for b in p["beats"][2:]]
            self.assertEqual([v["kind"] for v in q], ["double_take", "waistband"])
            self.assertEqual(q[0]["span"], span)
            self.assertFalse(any("comic" in b["performance"] for b in p["beats"][:2]))
        p = D.read(ROOT / "stories21/sau_canh.json")
        kinds = [
            b["performance"]["comic"]["kind"]
            for b in p["beats"]
            if "comic" in b["performance"]
        ]
        self.assertIn("deadpan", kinds)
        self.assertTrue(all(a != b for a, b in zip(kinds, kinds[1:])))

    def test_protected(self):
        d = json.loads((ROOT / "stories22/ice.json").read_bytes())
        d["mood"] = "comedy"
        p = D.direct(d)
        self.assertFalse(any("comic" in b["performance"] for b in p["beats"]))
        d["beats"][0]["reaction"] = "deadpan"
        with self.assertRaises(ValueError):
            D.direct(d)
        d = wallet()
        d["beats"][2]["hit"] = 0.97
        self.assertNotIn("comic", D.direct(d)["beats"][2]["performance"])
        d["beats"][2]["reaction"] = "fake"
        with self.assertRaises(ValueError):
            D.direct(d)

    def test_return(self):
        base = (26, 1, 0, 1, 0.4, 0, 0)
        for kind in R.KINDS:
            c = dict(kind=kind, span=30)
            for t in (-1, 0, 1, 1.3):
                self.assertEqual(R.perform(c, t, *base), base)
            self.assertNotEqual(R.perform(c, 0.31, *base), base)
        self.assertGreater(
            R.perform(dict(kind="waistband", span=30), 0.44, *base)[5], 0.3
        )

    def test_motion_during_hold(self):
        p = D.read(ROOT / "stories21/sau_canh.json")
        b = p["beats"][-1]
        frames = []
        for f in range(b["hit_frame"] + 6, b["hit_frame"] + 15):
            s, q = stage14.frame(p, len(p["beats"]) - 1, f)
            x, y, r, d = q["presence"]["box"]
            frame = np.frombuffer(s.get_data(), np.uint32).reshape(1920, 1080)
            frames.append(frame[y:d, x:r].tobytes())
        self.assertEqual(len(set(frames)), len(frames))

    def test_rest_and_clock(self):
        for fmt in ("short", "long"):
            d = wallet()
            p = D.direct(d, fmt)
            for b in d["beats"]:
                b["reaction"] = "off"
            off = D.direct(d, fmt)
            a, qa = sound14.build(p)
            z, qz = sound14.build(off)
            self.assertEqual(qa["events"], qz["events"])
            self.assertEqual(a.shape, z.shape)
            self.assertFalse(np.array_equal(a, z))
            self.assertTrue(np.isfinite(a).all())
            self.assertIsNone(qa["voice"])
            for b, r in zip(p["beats"][2:], qa["rests"], strict=True):
                hit = b["hit_frame"]
                self.assertAlmostEqual(
                    hit - r["start"] * 30, b["performance"]["comic"]["rest_frames"]
                )
                self.assertGreater(r["end"] * 30, hit)
