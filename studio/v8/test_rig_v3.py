import unittest, cairocffi as cairo
import rig_v3 as R


class RigV3(unittest.TestCase):
    def test_bip_all_actions(self):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 300); c = cairo.Context(s)
        for a in R.BIP_ACTIONS:
            for u in (0, .3, .7, 1):
                j, lift, _, _ = R.bip_pose(a, u, u * 2)
                self.assertTrue(all(abs(v) <= 35 for v in j.values()), a)
                R.draw(c, "bip", a, u, 150, 280, 200, t=u * 2)

    def test_unknown_holds(self):
        with self.assertRaises(ValueError):
            R.bip_pose("moonwalk", .5, 0)


if __name__ == "__main__":
    unittest.main()


class SkinV3(unittest.TestCase):
    def test_bip_skin_seamless_single_piece(self):
        import numpy as np, cv2, skin_v3 as S
        for a in R.BIP_ACTIONS:
            for u in (.2, .5, .8):
                j, *_ = R.bip_pose(a, u, u * 2.2)
                img, _ = S.frame("bip", j)
                n, *_ = cv2.connectedComponentsWithStats((img[..., 3] > 30).astype(np.uint8))
                self.assertEqual(n, 2, a)  # nền + đúng một khối liền, không mảnh rời


class PeopleV3(unittest.TestCase):
    def test_people_all_actions_single_piece(self):
        import numpy as np, cv2, skin_v3 as S, people_v3 as P
        for cid, acts in P.ACTIONS.items():
            for a in acts:
                j, *_ = R.POSES[cid][0](a, .5, .55)
                img, _ = S.frame(cid, j)
                n, *_ = cv2.connectedComponentsWithStats((img[..., 3] > 30).astype(np.uint8))
                self.assertEqual(n, 2, (cid, a))
