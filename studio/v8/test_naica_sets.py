"""Offline regression for Naica asset demos and geological context."""
import unittest,json
from pathlib import Path
import naica_sets as N
class NaicaTests(unittest.TestCase):
    def test_backgrounds_are_distinct_and_nonblank(self):
        from library.atlas import _png
        a=_png(N._cave_static(False),(180,320));b=_png(N._cave_static(True),(180,320))
        self.assertNotEqual(a.tobytes(),b.tobytes())
        self.assertGreater(len(a.getcolors(1000000)),30)
    def test_context_and_retreat(self):
        self.assertEqual(N._asset("hook"),"naica_crystal_cavern")
        self.assertEqual(N._asset("grow"),"naica_flooded_observation")
        self.assertEqual(N._retreat(1),N._x("scan",0))
        vals=[N._retreat(i/60) for i in range(61)]
        self.assertTrue(all(a>=b for a,b in zip(vals,vals[1:])))
    def test_prop_atlas_demos(self):
        from library.atlas import render_object
        root=Path(__file__).resolve().parents[2]
        objs=json.loads((root/"library/objects.json").read_text())["objects"]
        selected=[o for o in objs if o["module"]=="naica_sets"]
        self.assertEqual(len(selected),6)
        for o in selected:
            with self.subTest(asset=o["id"]):
                im=render_object(o);self.assertGreater(len(im.getcolors(1000000)),1)
    def test_cover_fill_preserves_dark_scene(self):
        import cover
        dark=N._cave_static(False)
        bright=N._cave_static(False,True)
        self.assertGreater(cover.metrics(cover.surface_image(bright))["mean_luma"],cover.metrics(cover.surface_image(dark))["mean_luma"]+.08)
        self.assertIs(N._cave_static(False),dark)
    def test_actual_cover_safe_area(self):
        import tempfile
        import cover
        root=Path(__file__).resolve().parents[2]
        story=json.loads((root/"episodes/hang_dong_dep_den_chet_nguoi/story.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            report=cover.make(story,Path(tmp)/"naica.jpg")
        spec=cover.rules()
        x0,y0,x1,y1=report["mascot_bounds"]
        l,t,r,b=spec["mascot"]["safe_box"]
        self.assertTrue(l<=x0<x1<=r and t<=y0<y1<=b)
        self.assertEqual(report["mascot_rig_height"],spec["mascot"]["rig_height"])
        self.assertGreaterEqual(report["title_gap_px"],22)
        for metric in ("mean_luma","median_luma","mean_saturation"):
            self.assertTrue(cover.within(report["color"][metric],spec["color"][metric+"_range"]),metric)
if __name__=="__main__":unittest.main()
