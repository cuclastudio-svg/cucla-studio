
import unittest,json,re
from pathlib import Path
import cairocffi as ca
import egg_sets as F
import continuity27
ROOT=Path(__file__).resolve().parents[2]
STORY=ROOT/"episodes/luoc_nguoc_qua_trung/story.json"
class EggSetsTest(unittest.TestCase):
    def test_actual_draw_and_grounding(self):
        story=json.loads(STORY.read_text())
        beats=[dict(b,beat_id=f"b{i+1:02}") for i,b in enumerate(story["beats"])]
        continuity27.editorial(beats);F.prepare(beats,"short")
        for b in beats:
            for u in (0,.5,.99):
                s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
                self.assertEqual(F.back(c,b,u,3+u),b["bank_background"])
                self.assertEqual(F.scene(c,b,u,3+u)[1],F.GY)
                self.assertNotEqual(bytes(s.get_data()),bytes(len(s.get_data())))
        F.cover_background(c,2)
    def test_protected_reveals(self):
        story=json.loads(STORY.read_text())
        for b in (b for b in story["beats"] if b.get("protected_reveal")):
            early=dict(b,reveal_frame=121);late=dict(b,reveal_frame=120)
            self.assertFalse(F._ready(early,.99,4.0));self.assertTrue(F._ready(late,.1,4.0))
            s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
            F.back(c,early,.5,4.0);before=bytes(s.get_data());F.back(c,late,.5,4.0)
            self.assertNotEqual(before,bytes(s.get_data()),b["shot"])
    def test_actual_pose_diversity_and_voice_integrity(self):
        import director14,science25
        story=json.loads(STORY.read_text())
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story)
        self.assertGreaterEqual(len({b["pose"] for b in plan["beats"]}),min(8,len(plan["beats"])//2))
        self.assertEqual([b["spoken"] for b in story["beats"]],[b["spoken"] for b in plan["beats"]])
    def test_style_contract(self):
        p=(ROOT/"studio/v8/props25.py").read_text()
        suffix=p[p.index("# Egg / protein reusable props."):]
        self.assertFalse(re.search(r"set_source_rgba?\(\s*[0-9.]",suffix))
        self.assertTrue(all(float(w)<=6 for w in re.findall(r"set_line_width\(\s*([0-9.]+)\s*\)",suffix)))
