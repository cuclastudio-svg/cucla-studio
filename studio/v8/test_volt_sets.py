import unittest
import cairocffi as ca
import volt_sets as V


class VoltSetsTest(unittest.TestCase):
    def draw(self, shot, u=.5, **kw):
        s = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
        b = dict(shot=shot, **kw)
        return V.back(ca.Context(s), b, u, 3.0), V.scene(ca.Context(s), b, u, 3.0)

    def test_every_shot_draws_registered_background(self):
        for shot, bid in V.SHOTS.items():
            got, (x, y, h, _) = self.draw(shot)
            self.assertEqual(got, bid)
            self.assertEqual(y, V.GY)          # mascot luôn trên mặt đất chung

    def test_prepare_rejects_wrong_scene_id(self):
        with self.assertRaises(ValueError):
            V.prepare([dict(shot="eel", scene_ids=["volt_tree"], performance={})], "short")

    def test_sign_stops_on_bank_not_water(self):
        # ván trượt dừng ở 510..670; mép nước tại mặt đất ≈ 686
        k = V.win(1.0, 0, .28)
        sx = 510 + 570 * (1 - k)
        self.assertLessEqual(sx + 160, 686)

    def test_tree_label_waits_for_measured_reveal(self):
        b = dict(protected_reveal="x", reveal_frame=300)
        self.assertFalse(V.revealed(b, .99, 9.0))
        self.assertTrue(V.revealed(b, .1, 10.0))


if __name__ == "__main__":
    unittest.main()
