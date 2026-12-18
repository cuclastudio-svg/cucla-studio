"""Physical constraints for the current studio, using native-size buffers only."""

import unittest
import json
import numpy as np
import cairocffi as ca
import director14 as D, stage14 as S, sets14, presence15 as P, light16 as L
from test_presence15 import synthetic, canvas
from tools import studio14


def actor(lean=0):
    b = D.read(D.STORIES / "quan_tinh.json")["beats"][2]
    c = ca.Context(canvas())
    return P.direct_actor(c, b, 5.7, 0.3, 361, 1260, 538, lean, 1)


def copy_pixels(layer):
    layer.flush()
    return (
        np.frombuffer(layer.get_data(), np.uint8)
        .reshape(layer.get_height(), layer.get_width(), 4)
        .copy()
    )


class Light(unittest.TestCase):
    def test_lighting_respects_alpha_eye_hand_and_moves_with_key(self):
        layers = []
        for source in [(34, 472), (972, 813)]:
            a = actor(25)
            before = copy_pixels(a.layer)
            key = L.Key(source, (1.0, 0.85, 0.61), 0.94, 0.15)
            L.apply(ca.Context(canvas()), a, {"place": "market"}, key, 0)
            after = copy_pixels(a.layer)
            np.testing.assert_array_equal(before[:, :, 3], after[:, :, 3])
            for x, y, r in a.anchors.values():
                i, j, k = round(x), round(y), int(r * 0.47)
                patch = np.s_[j - k : j + k + 1, i - k : i + k + 1, :]
                np.testing.assert_array_equal(before[patch], after[patch])
            for m in a.glass:
                i, j = round(m.x0), round(m.y0)
                box = np.s_[j - 20 : j + 20, i - 30 : i + 30, :]
                self.assertGreater(np.count_nonzero(before[box] != after[box]), 150)
            layers.append(after)
        self.assertGreater(np.count_nonzero(layers[0] != layers[1]), 1800)

    def test_planted_feet_and_lean(self):
        def location(a):
            return np.add(a.xy, a.anchors["face"][:2])

        flat = actor()
        for tilt in (-18, 23, 29):
            a = actor(tilt)
            np.testing.assert_allclose(a.soles, flat.soles, atol=0.01)
            self.assertGreater(abs(location(a)[0] - location(flat)[0]), 45)
            a.inspect(canvas())
        a.soles = ((0, 0), a.soles[1])
        with self.assertRaises(ValueError):
            a.inspect(canvas())

    def test_projection_opposes_key_and_orbit_has_no_floor(self):
        a = actor()
        centers = []
        for sx, depth in [(40, 0.15), (956, 0.15), (956, 0)]:
            target = canvas()
            L.ground(ca.Context(target), a, L.Key((sx, 737), (1, 1, 1), 1, depth), 1)
            ink = P.mask(target)
            if not depth:
                self.assertFalse(ink.any())
                continue
            cols = np.sum(ink[int(a.feet[1]) + 22 :], axis=0)
            centers.append(np.average(np.arange(len(cols)), weights=cols))
        self.assertGreater(centers[0] - centers[1], 125)

    def test_shared_clock_and_second_train(self):
        for t in (6.1, 6.8, 10.5):
            self.assertAlmostEqual(sets14.tram_travel(t, 5), 5.55)
        data = json.loads((D.STORIES / "quan_tinh.json").read_text())
        data["beats"] *= 2
        b = D.direct(data)["beats"]
        self.assertEqual(b[2]["performance"]["brake_at"], b[2]["hit_frame"] / 30)
        self.assertEqual(b[3]["performance"]["brake_at"], b[2]["hit_frame"] / 30)
        self.assertGreater(b[7]["performance"]["brake_at"], b[7]["end_exclusive"] / 30)
        self.assertEqual(b[9]["performance"]["brake_at"], b[9]["hit_frame"] / 30)

    def test_eclipse_color_tracks_sky(self):
        b = {"action": "cover", "place": "ridge"}
        a, z = [
            L.resolve(ca.Context(canvas()), b, 0, u, 0, 9, (688, 771)) for u in [0, 1]
        ]
        self.assertGreater(a.power, z.power * 1.9)
        self.assertGreater(a.tint[0], a.tint[2])
        self.assertLess(z.tint[0], z.tint[2])
        self.assertAlmostEqual(L.daylight("cover", 1), L.daylight("corona", 0))
        self.assertAlmostEqual(L.daylight("filter", 0), L.daylight("corona", 1))

    def test_seekable_light_and_camera(self):
        p = D.read(D.STORIES / "quan_tinh.json", "long")
        f = p["beats"][2]["hit_frame"] + 2
        s, q = S.frame(p, 2, f)
        S.frame(p, 4, p["beats"][4]["start_frame"])
        z, r = S.frame(p, 2, f)
        self.assertEqual(q, r)
        self.assertEqual(bytes(s.get_data()), bytes(z.get_data()))

    def test_optical_evidence_required_for_new_films(self):
        p = synthetic()
        row = studio14.visit(p, 0)
        self.assertEqual(row["optical_frames"], p["frames"])
        self.assertEqual(p["edition"], 16)
        del row["optical_frames"]
        with self.assertRaisesRegex(ValueError, "lighting evidence"):
            P.validate(p, [row])
        self.assertEqual(P.validate(dict(p, edition=15), [row]), p["frames"])


if __name__ == "__main__":
    unittest.main()
