import unittest,json
from pathlib import Path
import cairocffi as ca
import navigation_sets as F
import continuity27
ROOT=Path(__file__).resolve().parents[2]
class NavigationSetsTest(unittest.TestCase):
    def test_story_footing_and_actual_draw(self):
        story=json.loads((ROOT/"episodes/dong_ho_tau_bien/story.json").read_text())
        beats=[dict(b,beat_id=f"b{i+1:02}") for i,b in enumerate(story["beats"])]
        continuity27.editorial(beats)
        F.prepare(beats,"short")
        for b in beats:
            for u in (0,.5,.99):
                s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
                self.assertEqual(F.back(c,b,u,3+u),b["bank_background"])
                self.assertEqual(F.scene(c,b,u,3+u)[1],F.GY)
                self.assertIn(b["contact"]["actors"][0]["surface"],("vehicle","ground"))
                self.assertNotEqual(bytes(s.get_data()),bytes(len(s.get_data())))
        F.cover_background(c,2)
    def test_protected_reveal(self):
        b={"protected_reveal":"111 cây số.","reveal_frame":120}
        self.assertFalse(F._ready(b,.99,3.99))
        self.assertTrue(F._ready(b,.1,4.0))
        for shot in ("clock","degree","distance","repair"):
            b=dict(b,shot=shot)
            s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
            F.back(c,b,.5,3.0);before=bytes(s.get_data())
            F.back(c,b,.5,4.0);self.assertNotEqual(before,bytes(s.get_data()))

    def test_compiled_pose_diversity(self):
        import director14,science25
        story=json.loads((ROOT/"episodes/dong_ho_tau_bien/story.json").read_text())
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        poses={b["pose"] for b in plan["beats"]}
        self.assertGreaterEqual(len(poses),min(8,len(plan["beats"])//2))
        self.assertTrue({"point","idea","facepalm","shiver"}<=poses,poses)
        self.assertEqual([b["spoken"] for b in story["beats"]],[b["spoken"] for b in plan["beats"]])
