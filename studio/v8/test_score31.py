from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
import action22, audio26, director14, sound14, score13, score31


class Score(unittest.TestCase):
    def test_jump(self):
        p = director14.read(Path(__file__).parent / "pilots27/san_bang.json")
        p["edition32"] = True
        mix, r = sound14.build(p)
        self.assertEqual(audio26.check(p, mix, r), [])
        self.assertEqual(r["audio_edition"], 31)
        jumps = r["gestures31"]
        self.assertEqual(len(jumps), 2)
        lookup = {b["beat_id"]: b for b in p["beats"]}
        notes = {c["beat_id"]: c for c in r["phrases"]}
        self.assertNotEqual(
            notes[jumps[0]["beat_id"]]["voice"], notes[jumps[1]["beat_id"]]["voice"]
        )
        for q in jumps:
            b = lookup[q["beat_id"]]
            self.assertAlmostEqual(q["landing"] * 30, b["hit_frame"])
            u = (q["apex"] * 30 - b["start_frame"]) / (
                b["end_exclusive"] - b["start_frame"]
            )
            self.assertGreater(action22.sample(b, u)["air"], 90)
            call = notes[q["beat_id"]]
            self.assertAlmostEqual(call["start"] + 2 * call["step"], q["apex"])

    def test_freeze(self):
        p = director14.read(Path(__file__).parent / "topics14/quen_vi.json", "long")
        p["edition32"] = True
        with patch.object(score13, "combine", wraps=score13.combine) as mix:
            y, r = sound14.build(p)
            self.assertEqual(audio26.check(p, y, r), [])
            cue = p["beats"][2]["still24"]
            self.assertFalse(
                mix.call_args.args[0][cue["start"] * 1600 : cue["stop"] * 1600].any()
            )

    def test_dry_gesture(self):
        g = [dict(launch=0.1, apex=0.4, landing=0.7, end=1, place="ice")]
        music = np.ones((48000, 2))
        fx = np.zeros_like(music)
        score31.perform(g, music, fx)
        self.assertLess(music[19200, 0], 0.5)
        self.assertFalse(fx[:4800].any())
        self.assertTrue(fx[33600:35000].any())
        self.assertFalse(fx[-1000:].any())
