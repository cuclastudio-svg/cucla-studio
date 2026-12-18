import unittest, json
from pathlib import Path
import numpy as np
import color21 as C, director14 as D, stage14 as S, sound14, ambient21

PATH = Path(__file__).parent / "stories21/sau_canh.json"


class Color(unittest.TestCase):
    def test_transition(self):
        p = D.read(PATH)
        self.assertEqual(set(C.SETS), {b["place"] for b in p["beats"]})
        for a, b in zip(p["beats"], p["beats"][1:]):
            same = a["place"] == b["place"]
            self.assertEqual(b["tone_from"], a["emotion"] if same else b["emotion"])
            self.assertEqual(b["residue_from"], a["residue"] if same else 0)

    def test_tone(self):
        d = json.loads(PATH.read_bytes())
        p = D.direct(d)
        d["beats"][0]["emotion"] = "tense"
        q = D.direct(d)
        f = p["beats"][0]["hit_frame"]
        a, x = S.frame(p, 0, f)
        b, y = S.frame(q, 0, f)
        self.assertEqual(x["presence"], y["presence"])
        self.assertEqual(x["boxes"], y["boxes"])
        self.assertNotEqual(bytes(a.get_data()), bytes(b.get_data()))
        d["beats"][0]["emotion"] = "oops"
        with self.assertRaises(ValueError):
            D.direct(d)

    def test_tracks(self):
        for fmt in ("short", "long"):
            p = D.read(PATH, fmt)
            y, r = sound14.build(p)
            self.assertEqual(len(y), 1600 * p["frames"])
            self.assertLess(np.max(abs(y)), 0.881)
            self.assertEqual(set(C.SETS), {q["place"] for q in r["ambience"]})
            self.assertIsNone(r["voice"])

    def test_no_bleed(self):
        for place in C.SETS:
            y = np.zeros((48000, 2), np.float32)
            ambient21.apply(
                [dict(place=place, start=0.1, end=0.9, level_from=0.2, level=1)],
                y,
                48000,
            )
            self.assertTrue(y.any())
            self.assertFalse(y[:4800].any() or y[43200:].any())
