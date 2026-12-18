import json
import unittest
from pathlib import Path

import cairocffi as ca

import director14
import presence15
import thoi41

STORY = Path(__file__).resolve().parents[2] / "episodes" / "thoi_loi" / "story.json"


class Thoi41Test(unittest.TestCase):
    def setUp(self):
        self.plan = director14.direct(json.loads(STORY.read_bytes()))

    def test_plan(self):
        beats = self.plan["beats"]
        self.assertEqual(len(beats), 27)
        self.assertTrue(all(b["set"] == "thoi41" and b["logic41"] for b in beats))
        self.assertGreaterEqual(len({b["pose"] for b in beats}), 10)  # đa dạng tư thế
        self.assertEqual(beats[-1]["pose"], "slip_fall")

    def test_narration_is_the_approved_text(self):
        approved = (Path(__file__).with_name("stories41") / "transcript.txt").read_text()  # lời chủ kênh đã duyệt
        self.assertEqual("\n".join(b["spoken"] for b in json.loads(STORY.read_bytes())["beats"]), approved)

    def test_mascot_never_stands_in_tide(self):
        for n in (20, 21, 22, 23, 24):
            x, y, h, _ = thoi41.scene(None, {"beat_id": "b%02d" % n}, 0.5, 1)
            self.assertLess(y, thoi41.SURF - 70)  # mực triều cao nhất

    def test_frames_pass_presence(self):
        for b in self.plan["beats"][::3]:
            for u in (0.2, 0.7):
                c = ca.Context(ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920))
                thoi41.back(c, b, u, u * 4)
                x, y, h, target = thoi41.scene(c, b, u, u * 4)
                actor = presence15.direct_actor(c, b, u * 4, u, x, y, h, 0, 1, target=target)
                actor.inspect(ca.ImageSurface(ca.FORMAT_ARGB32, 1080, 1920), establishing=True)


if __name__ == "__main__":
    unittest.main()
