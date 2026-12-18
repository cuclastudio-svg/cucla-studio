import unittest
import numpy as np
import music17, sound14, director14
from test_portable16 import story


class Music(unittest.TestCase):
    def test_response(self):
        for fmt in ("short", "long"):
            plan = director14.direct(story(), fmt)
            mix, log = sound14.build(plan)
            self.assertEqual(log["fmt"], fmt)
            self.assertEqual(len(mix), 1600 * plan["frames"])
            self.assertEqual(
                [p["role"] for p in log["phrases"]], ["hook", "turn", "payoff"]
            )
            self.assertEqual(len(log["transitions"]), 4)
            self.assertLess(log["contrast"]["music_change_db"], 0)
            self.assertTrue(np.max(abs(mix)) < 0.881)
            for cue, b in zip(log["events"], plan["beats"], strict=True):
                self.assertLessEqual(abs(cue["measured_frame"] - b["hit_frame"]), 2)

    def test_no_collision(self):
        p = director14.direct(story())
        for b in p["beats"]:
            b["hit"] = 0
        _, log = sound14.build(p)
        self.assertFalse(log["transitions"])

    def test_secondary_contact(self):
        music = np.ones((48000, 2))
        fx = np.zeros_like(music)
        music17.carve(music, fx)
        self.assertTrue(np.all(music == 1))
        fx[[4000, 28000]] = 0.44
        music17.carve(music, fx)
        self.assertTrue(np.all(music[[4000, 28000]] < 0.72))
        self.assertGreater(music[-1, 0], 0.99)
