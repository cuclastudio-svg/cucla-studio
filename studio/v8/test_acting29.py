import unittest
from unittest.mock import patch
import cairocffi as ca
import acting29, player14


def sample(emotion, dt):
    return acting29.perform(emotion, dt, 21, -2, 0, 0.9, 0.5, 0, 0, 0)


class Acting(unittest.TestCase):
    def test_windows(self):
        rest = (21, -2, 0, 0.9, 0.5, 0, 0, 0)
        for emotion in acting29.EMOTIONS:
            for dt in (-1.1, 1.1):
                self.assertEqual(sample(emotion, dt), rest)
        self.assertEqual(len({sample(e, 0.16) for e in acting29.EMOTIONS}), 5)
        self.assertLess(sample("doubt", -0.15)[0], 0)
        self.assertGreater(sample("panic", 0.34)[1], 0)
        self.assertGreater(sample("relief", 0.20)[-1], 0.95)
        with self.assertRaises(ValueError):
            sample("unknown", 0)

    def test_eye_independent_of_shoes(self):
        surf = ca.ImageSurface(ca.FORMAT_ARGB32, 512, 512)
        pen = ca.Context(surf)
        for direction in (-1, 1):
            for offset in (0, -12):
                p = dict(gaze_y=direction, kinematics=dict(shoes=((0, 0), (0, offset))))
                with patch.object(player14.a, "head") as head:
                    player14.draw(pen, "idle", 0, 0.61, 250, 450, 380, 0, 1, acting=p)
                    self.assertGreater(head.call_args.args[6] * direction, 8)

    def test_fixed_grip_and_feet(self):
        surf = ca.ImageSurface(ca.FORMAT_ARGB32, 512, 512)
        pen = ca.Context(surf)
        for pose in ("brace", "tug", "shock", "think"):

            def draw(emotion):
                anchors = {}
                soles = []
                hands = player14.draw(
                    pen,
                    pose,
                    0,
                    0.58,
                    250,
                    450,
                    380,
                    0,
                    1,
                    acting=dict(acting29=emotion, duration=2, hit=0.5),
                    on_anchor=lambda k, *p: anchors.update({k: p}),
                    on_sole=lambda *p: soles.append(p),
                )
                return hands, anchors["grip"], soles

            reference = draw(None)
            for emotion in acting29.EMOTIONS:
                self.assertEqual(draw(emotion), reference)
