"""Behavior contracts for the reusable friction set, independent of story version."""
import unittest
import friction_sets as F

class FrictionMotionTests(unittest.TestCase):
    def test_wall_sequence_continuous(self):
        for a,b in zip(("idea","push","glide","danger"),("push","glide","danger","restore")):
            self.assertAlmostEqual(F._x(a,1),F._x(b,0))
    def test_slide_not_reverse(self):
        for shot in ("push","glide","danger","restore"):
            values=[F._x(shot,i/30) for i in range(31)]
            self.assertTrue(all(a<=b for a,b in zip(values,values[1:])))
    def test_footing_contract(self):
        self.assertEqual(F._asset("curve"),"urban_transit")
        self.assertEqual(F._asset("push"),"gravity_lab")
        self.assertEqual(F._asset("slip"),"friction_bedroom")

class FrictionAtlasTests(unittest.TestCase):
    def test_registered_prop_demos_render(self):
        import json
        from pathlib import Path
        from library.atlas import render_object
        root=Path(__file__).resolve().parents[2]
        objects=json.loads((root/"library/objects.json").read_text())["objects"]
        props=[o for o in objects if o["kind"]=="prop"]
        self.assertTrue(props)
        for prop in props:
            with self.subTest(prop=prop["id"]):
                image=render_object(prop)
                self.assertGreater(image.width,0)
                self.assertGreater(image.height,0)
                self.assertGreater(len(image.getcolors(1000000)),1)

if __name__=="__main__": unittest.main()
