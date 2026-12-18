
import unittest,json
from pathlib import Path
import cairocffi as ca
import rupert_sets as F
import continuity27
ROOT=Path(__file__).resolve().parents[2]
class RupertSetsTest(unittest.TestCase):
    def test_story_draw(self):
        story=json.loads((ROOT/"episodes/thuy_tinh_bat_tu/story.json").read_text())
        beats=[dict(b,beat_id=f"b{i+1:02}") for i,b in enumerate(story["beats"])]
        continuity27.editorial(beats);F.prepare(beats,"short")
        for b in beats:
            for u in (0,.5,.99):
                s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
                self.assertEqual(F.back(c,b,u,3+u),"optics_lab")
                self.assertEqual(F.scene(c,b,u,3+u)[1],F.GY)
                self.assertNotEqual(bytes(s.get_data()),bytes(len(s.get_data())))
        F.cover_background(c,2)
    def test_reveal(self):
        b={"shot":"tail","protected_reveal":"chiếc đuôi!","reveal_frame":120}
        self.assertFalse(F._ready(b,.99,3.99));self.assertTrue(F._ready(b,.1,4.0))
        s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
        F.back(c,b,.5,3.99);before=bytes(s.get_data());F.back(c,b,.5,4.0)
        self.assertNotEqual(before,bytes(s.get_data()))
    def test_pose_diversity(self):
        import director14,science25
        story=json.loads((ROOT/"episodes/thuy_tinh_bat_tu/story.json").read_text())
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        self.assertGreaterEqual(len({b["pose"] for b in plan["beats"]}),min(8,len(plan["beats"])//2))
        self.assertEqual([b["spoken"] for b in story["beats"]],[b["spoken"] for b in plan["beats"]])
