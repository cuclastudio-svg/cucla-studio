"""Unit tests for the stateless V16 lens corrections. No media files needed."""

import math
import unittest

from motion16 import impulse, parallax


def beat(duration=2.5, fmt="short", **fields):
    p = dict(duration=duration, hit=0.24, fmt=fmt, energy=1.0, role="turn")
    return dict(
        transition="impact",
        action="brake",
        place="tram",
        seconds=3.0,
        hit=0.20,
        performance=dict(p, **fields),
    )


def sample(b, dt):
    p = b["performance"]
    return impulse(b, p["hit"] + dt / p["duration"])


class CameraMotion(unittest.TestCase):
    def test_performance_clock_and_random_access(self):
        b = beat()
        for dt in [-0.5, -0.02, 0.0, 0.39, 0.5, 1.0]:
            self.assertEqual(sample(b, dt), (0.0, 0.0, 0.0))
        expected = sample(b, 0.061)
        self.assertAlmostEqual(expected[0], -13.0)
        for dt in [0.3, 0.061, 0.012, 0.19, 0.061]:
            for x, y in zip(sample(b, dt), sample(beat(6.2), dt)):
                self.assertAlmostEqual(x, y)
        self.assertEqual(sample(b, 0.061), expected)

    def test_single_damped_return_and_bounds(self):
        for action in ["brake", "newprice", "ask"]:
            b = dict(beat(), action=action)
            frames = [sample(b, n / 30) for n in range(16)]
            for axis, bound in zip(zip(*frames), [13.0, 6.5, 0.009]):
                self.assertLessEqual(max(map(abs, axis)), bound)
                sign = math.copysign(1.0, axis[1])
                directed = [sign * v for v in axis if abs(v) > 1e-8]
                self.assertEqual(
                    sum(x * y < 0 for x, y in zip(directed, directed[1:])), 1
                )
                self.assertLess(-min(directed), 0.21 * max(directed))
                self.assertEqual(axis[-1], 0.0)
        up = sample(dict(beat(), action="newprice"), 0.046)
        self.assertGreater(up[1], abs(up[0]))

    def test_energy_role_format_and_gating(self):
        original = sample(beat(), 0.061)
        for b in [beat(energy=0.3), beat(fmt="long"), beat(role="setup")]:
            for x, y in zip(sample(b, 0.061), original):
                self.assertTrue(0 < abs(x) < abs(y))
        for b in [
            beat(energy=0),
            dict(beat(), transition="cut"),
            dict(beat(), place="orbit"),
            dict(beat(), place="ridge"),
        ]:
            self.assertEqual(sample(b, 0.061), (0.0, 0.0, 0.0))

    def test_depth_opposes_tracking_and_has_no_idle_motion(self):
        b = dict(beat(), place="market")
        for u in [0.4, 0.0, 0.9, 1.0]:
            self.assertEqual(parallax(b, u, 1, 0, 0), (0, 0, 0, 0))
            self.assertEqual(
                parallax(b, u, 1.15, 32, -10), parallax(b, 0, 1.15, 32, -10)
            )
        for dx in [5, 20, 95, 2000]:
            far, y, near, w = parallax(b, 0.2, 1, dx, -dx)
            self.assertTrue(-16 <= far < 0 < near <= 8)
            self.assertTrue(-3.5 <= w < 0 < y <= 5.5)
            self.assertGreater(abs(far), abs(near))
            self.assertEqual(parallax(b, 0.9, 1, -dx, dx), (-far, -y, -near, -w))
        self.assertGreater(abs(parallax(b, 0.5, 1.2, 0, 0)[0]), 2)

    def test_contact_and_diagram_registration(self):
        for b in [dict(beat(), place="orbit"), dict(beat(), action="shoe")]:
            self.assertEqual(parallax(b, 0.5, 1.18, 60, -48), (0, 0, 0, 0))
        self.assertEqual(parallax(beat(), 0.5, 1.17, 21, -140)[1], 0.0)
        with self.assertRaises(ValueError):
            parallax(beat(), 0.5, 0.0, 0.0, 0.0)


if __name__ == "__main__":
    unittest.main()
