import unittest,json
from pathlib import Path
import cairocffi as ca
import portal_sets as F
import continuity27
from props25 import doraemon_guest,magic_door,portal_slipper,portal_paper,portal_airflow
ROOT=Path(__file__).resolve().parents[2]
class PortalSetsTest(unittest.TestCase):
    def test_actual_story_and_geometry(self):
        data=json.loads((ROOT/"episodes/cua_than_ky/story.json").read_text())
        beats=[dict(b,beat_id=f"b{i+1:02}") for i,b in enumerate(data["beats"])]
        continuity27.editorial(beats)
        F.prepare(beats,"short")
        for b in beats:
            for u in (0,.5,.99):
                s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
                c=ca.Context(s)
                self.assertEqual(F.back(c,b,u,3+u),b["bank_background"])
                x,y,h,target=F.scene(c,b,u,3+u)
                self.assertEqual(y,F.GY)
                self.assertLess(x,455)
        self.assertTrue(all(b["contact"]["actors"][0]["surface"]=="indoor" for b in beats))
    def test_reveal_and_assets(self):
        s=ca.ImageSurface(ca.FORMAT_ARGB32,1080,1920)
        c=ca.Context(s)
        for f in (doraemon_guest,magic_door,portal_slipper,portal_paper,portal_airflow):f(c,540,1200,1,2)
        self.assertNotEqual(bytes(s.get_data()),bytes(len(s.get_data())))
        self.assertFalse(F._cue({"protected_reveal":"x","reveal_frame":120},.9,3.9))
        self.assertTrue(F._cue({"protected_reveal":"x","reveal_frame":120},.9,4))
        F.cover_background(c,2)
