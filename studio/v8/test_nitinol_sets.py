"""Check real Atlas demos and shape recovery / safe contact contracts without TTS."""
import unittest,json
from pathlib import Path
import nitinol_sets as N
class NitinolTests(unittest.TestCase):
    def test_shape_recovery_is_continuous(self):
        values=[N._recovery(i/60) for i in range(61)]
        self.assertEqual(values[0],1)
        self.assertAlmostEqual(values[-1],0)
        self.assertTrue(all(a>=b for a,b in zip(values,values[1:])))
        self.assertLess(max(abs(a-b) for a,b in zip(values,values[1:])),.08)
    def test_context(self):
        self.assertEqual(N._asset("expand"),"hospital_corridor")
        self.assertEqual(N._asset("robot"),"robot_workshop")
        self.assertEqual(N._asset("pants"),"living_room")
    def test_new_prop_demos_render(self):
        from library.atlas import render_object
        root=Path(__file__).resolve().parents[2]
        objs=json.loads((root/"library/objects.json").read_text())["objects"]
        selected=[o for o in objs if o["id"].startswith("nitinol_")]
        self.assertEqual(len(selected),6)
        for o in selected:
            with self.subTest(asset=o["id"]):
                im=render_object(o)
                self.assertGreater(len(im.getcolors(1000000)),1)
                self.assertGreater(im.width,0)
if __name__=="__main__":unittest.main()
