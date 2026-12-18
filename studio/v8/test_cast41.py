import unittest

import cairocffi as ca

import avatar
import cast41
import logic41
import presence15


def beat(pose, n=20):
    return {
        "beat_id": "b%02d" % n,
        "logic41": True,
        "pose": pose,
        "place": "jungle",
        "performance": {"fmt": "short", "hit": 0.4, "role": "explain", "energy": 0.5,
                        "duration": 5, "intent": "explain", "seed": 1},
    }


class Cast41Test(unittest.TestCase):
    def test_every_pose_passes_presence_qa(self):
        # Mặt (hoặc gáy khi quay lưng) và một bàn tay luôn rõ; chỉ gag FREE_HANDS được buông cả hai tay.
        for pose in cast41.POSES:
            for i in range(0, 21, 2):
                u = i / 20
                for x, y, h, est in ((215, 1299, 286, True), (275, 1248, 400, False), (275, 1248, 490, False),
                                     (445, 1268, 522, False), (445, 1268, 600, False)):
                    c = ca.Context(ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920))
                    actor = presence15.direct_actor(c, beat(pose), u * 5, u, x, y, h, 0, 1, target=(680, 1100))
                    actor.inspect(ca.ImageSurface(ca.FORMAT_ARGB32, 1080, 1920), establishing=est)
                    if pose not in cast41.FREE_HANDS:
                        self.assertGreaterEqual(actor.grip, 1, (pose, u))

    def test_turn_rotates_whole_body_not_only_head(self):
        st = cast41.turn_back(0.27, 1.0, {})
        self.assertGreater(st.yaw, 0.3)
        self.assertLess(st.yaw, 0.9)
        self.assertGreater(st.head_yaw, st.yaw)  # đầu dẫn trước một nhịp
        self.assertEqual(cast41.turn_back(1.0, 1.0, {}).yaw, 1.0)

    def test_pants_drop_falls_with_gravity_then_is_pulled_up(self):
        drops = [cast41.pants_drop(u / 100, 1, {}).drop for u in range(25, 40)]
        steps = [b - a for a, b in zip(drops, drops[1:]) if b > a]
        self.assertTrue(steps and steps[-1] > steps[0])  # nhanh dần
        self.assertEqual(cast41.pants_drop(0.0, 1, {}).drop, 0)
        self.assertEqual(cast41.pants_drop(0.75, 1, {}).drop, 0)

    def test_suggest_props_from_narration(self):
        self.assertEqual(cast41.suggest("Cục Lạ lấy kính lúp soi kỹ"), "magnify")
        self.assertEqual(cast41.suggest("Rồi nhìn căn nhà phía sau"), "look_back")
        self.assertIsNone(cast41.suggest("Một buổi sáng đẹp trời"))

    def test_trouser_cuffs_follow_shoes(self):
        f = avatar.leg_field(((30, -20), (-10, 0)))
        self.assertEqual(f(120, 300), (120, 300))  # hông đứng yên
        x, y = f(120, 392)
        self.assertAlmostEqual(x, 150)
        self.assertAlmostEqual(y, 372)


class Logic41Test(unittest.TestCase):
    def test_stones_span_the_river_at_foot_height(self):
        pts, left, right = logic41.stones()
        self.assertTrue(all(left < x < right for x, _ in pts))
        for x, _ in pts:
            lift, q = logic41.hop(x)
            self.assertLess(lift, 1e-6)  # chạm đất đúng tâm viên đá
        self.assertEqual(logic41.hop(left - 200), (0.0, None))

    def test_uplift_keeps_layer_thickness(self):
        from math import hypot

        rows = logic41._centerline(1.0)
        for r in rows[::6]:
            a = logic41._pos(r, 0, 0)
            b = logic41._pos(r, 0, 5 * logic41.THICK)
            self.assertAlmostEqual(hypot(a[0] - b[0], a[1] - b[1]), 5 * logic41.THICK, places=6)

    def test_dinosaurs_stand_on_mud_not_water(self):
        for x in range(0, 1100, 50):
            self.assertGreater(logic41.shore_y(x) + 58, logic41.shore_y(x))

    def test_legacy_episode_unchanged_without_flag(self):
        import geo38

        b = {"beat_id": "b13"}
        s1 = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
        geo38.back(ca.Context(s1), b, 0.5, 1.0)
        s2 = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
        geo38.back(ca.Context(s2), dict(b, logic41=True), 0.5, 1.0)
        self.assertNotEqual(bytes(s1.get_data()), bytes(s2.get_data()))
        self.assertIsNone(geo38.shoes({"beat_id": "b05"}, 0.5))


if __name__ == "__main__":
    unittest.main()
