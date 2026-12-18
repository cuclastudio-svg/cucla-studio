"""Offline checks. Run from studio/v8 with python -B -m unittest test_score13."""

import unittest
import numpy as np
from score13 import compose, SR
from stage13 import lens


class TestPictureScore(unittest.TestCase):
    def setUp(self):
        self.chart = dict(
            a=("first", 38, [57, 62, 65], "pizz", "74 77 81 .", "walk"),
            b=("second", None, [], "bell", "79 .", "rest"),
        )

    def perform(self, boundary=16, fmt="short"):
        return compose(
            fmt,
            dict(
                fps=30,
                beats=[
                    dict(beat_id=k, scene_id=k, start_frame=start, end_exclusive=end)
                    for k, start, end in [("a", 0, boundary), ("b", boundary, 45)]
                ],
            ),
            self.chart,
            dict(b=(-0.10, 0.17)),
        )

    def test_retime(self):
        x, c = self.perform()
        y, d = self.perform(21)
        self.assertEqual(len(x), SR * 1.5)
        self.assertEqual(d[1]["notes"][0][0], 0.7)
        self.assertEqual(c[1]["notes"][0][0], 0.53333)
        self.assertNotEqual(c[0]["notes"][2][0], d[0]["notes"][2][0])
        self.assertFalse(np.array_equal(x, y))
        self.assertTrue(np.isfinite(y).all())
        self.assertEqual(np.abs(y[int(0.61 * SR) : int(0.86 * SR)]).max(), 0)

    def test_repeat_and_presets(self):
        x, c = self.perform()
        y, d = self.perform()
        np.testing.assert_array_equal(x, y)
        self.assertEqual(c, d)
        z, e = self.perform(fmt="long")
        self.assertNotEqual(c, e)
        self.assertFalse(np.array_equal(x, z))

    def test_invalid_order(self):
        with self.assertRaises(ValueError):
            self.perform(0)

    def test_match_and_whip(self):
        for fmt in ["long", "short"]:
            for i, t in [(0, 6), (2, 6), (9, 5)]:
                np.testing.assert_allclose(lens(fmt, i, t), lens(fmt, i + 1, 0))
            self.assertLess(lens(fmt, 2, 2.97)[4], -130)
            self.assertGreater(lens(fmt, 2, 3)[4], 250)
