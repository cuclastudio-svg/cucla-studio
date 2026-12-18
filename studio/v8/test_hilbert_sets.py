"""Actual prop atlas and cover checks, plus countable mapping contract."""
import unittest,json,tempfile
from pathlib import Path
import hilbert_sets as H
class HilbertTests(unittest.TestCase):
    def test_mappings(self):
        self.assertEqual([H._dest(n,False) for n in range(1,5)],[2,3,4,5])
        self.assertEqual([H._dest(n,True) for n in range(1,5)],[2,4,6,8])
        self.assertTrue(all(H._dest(n,True)%2==0 for n in range(1,100)))
    def test_assets(self):
        from library.atlas import render_object
        root=Path(__file__).resolve().parents[2]
        objs=json.loads((root/"library/objects.json").read_text())["objects"]
        selected=[o for o in objs if o["module"]=="hilbert_sets"]
        self.assertEqual(len(selected),4)
        for o in selected:
            with self.subTest(o=o["id"]):
                self.assertGreater(len(render_object(o).getcolors(1000000)),1)
    def test_all_mapping_modes_and_backgrounds(self):
        import cairocffi as ca
        from library.atlas import _png
        for mode in ("occupied","shift","vacant","double","odd","fill","answer"):
            with self.subTest(mode=mode):
                surf=ca.ImageSurface(ca.FORMAT_RGB24,600,600)
                H.hilbert_mapping(ca.Context(surf),300,320,1.35,2,mode,.5)
                self.assertGreater(len(_png(surf,(180,180)).getcolors(1000000)),1)
        for fn in (H.infinite_hotel_lobby,H.infinite_hotel_hallway,H.infinite_hotel_diagram_room):
            surf=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
            fn(ca.Context(surf),2)
            self.assertGreater(len(_png(surf,(180,320)).getcolors(1000000)),15)
    def test_exact_reveal_suffix(self):
        import reveal47
        root=Path(__file__).resolve().parents[2]
        story=json.loads((root/"episodes/khach_san_khong_bao_gio_het_phong/story.json").read_text())
        self.assertTrue(reveal47.validate(story))
    def test_actual_cover(self):
        import cover
        root=Path(__file__).resolve().parents[2]
        story=json.loads((root/"episodes/khach_san_khong_bao_gio_het_phong/story.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:report=cover.make(story,Path(tmp)/"cover.jpg")
        spec=cover.rules()
        x0,y0,x1,y1=report["mascot_bounds"];l,t,r,b=spec["mascot"]["safe_box"]
        self.assertTrue(l<=x0<x1<=r and t<=y0<y1<=b)
        self.assertGreaterEqual(report["title_gap_px"],22)
        for k in ("mean_luma","median_luma","mean_saturation"):
            self.assertTrue(cover.within(report["color"][k],spec["color"][k+"_range"]))
if __name__=="__main__":unittest.main()
