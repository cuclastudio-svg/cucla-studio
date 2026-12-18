"""Exercise actual drawings, every shot, cover and exact narration suffixes."""
import unittest,json,tempfile
from pathlib import Path
import cairocffi as ca
import automation_sets as A
ROOT=Path(__file__).resolve().parents[2]
def story():return json.loads((ROOT/"episodes/neu_nhan_loai_khong_can_lam_viec/story.json").read_text())
class AutomationTests(unittest.TestCase):
    def test_assets(self):
        from library.atlas import render_object
        objs=json.loads((ROOT/"library/objects.json").read_text())["objects"]
        selected=[o for o in objs if o["module"]=="automation_sets"]
        self.assertEqual(len(selected),5)
        for o in selected:
            with self.subTest(asset=o["id"]):
                self.assertGreater(len(render_object(o).getcolors(1000000)),1)
    def test_every_shot(self):
        from library.atlas import _png
        import reveal47
        d=story();self.assertTrue(reveal47.validate(d))
        A.prepare(d["beats"],"short")
        for b in d["beats"]:
            for u in (.2,.9):
                with self.subTest(shot=b["shot"],u=u):
                    s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
                    self.assertEqual(A.back(ca.Context(s),b,u,2),b["scene_ids"][0])
                    self.assertGreater(len(_png(s,(180,320)).getcolors(1000000)),15)
    def test_actual_cover(self):
        import cover
        with tempfile.TemporaryDirectory() as tmp:r=cover.make(story(),Path(tmp)/"cover.jpg")
        spec=cover.rules()
        x,y,xx,yy=r["mascot_bounds"];l,t,rr,bb=spec["mascot"]["safe_box"]
        self.assertTrue(l<=x<xx<=rr and t<=y<yy<=bb)
        self.assertGreaterEqual(r["title_gap_px"],22)
        for k in ("mean_luma","median_luma","mean_saturation"):
            self.assertTrue(cover.within(r["color"][k],spec["color"][k+"_range"]))
if __name__=="__main__":unittest.main()
