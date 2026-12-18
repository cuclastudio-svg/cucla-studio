import json
import unittest
from pathlib import Path
import cairocffi as ca
import fossil_sets as F
import continuity27

ROOT=Path(__file__).resolve().parents[2]

class FossilSetsTest(unittest.TestCase):
    def test_actual_story_continuity_and_registered_shots(self):
        story=json.loads((ROOT/"episodes/arthropleura/story.json").read_text())
        beats=[dict(b,beat_id=f"b{i+1:02}") for i,b in enumerate(story["beats"])]
        self.assertEqual(continuity27.editorial(beats),len(beats))
        F.prepare(beats,"short")
        for b in beats:
            for u in (0,.5,.99):
                surface=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
                self.assertEqual(F.back(ca.Context(surface),b,u,3+u),b["bank_background"])
                x,y,h,target=F.scene(ca.Context(surface),b,u,3+u)
                self.assertEqual(y,F.GY)
                self.assertTrue(0<x<1080 and h>0)
    def test_cover_background(self):
        surface=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
        F.cover_background(ca.Context(surface),2)

    def test_measured_elio_clock(self):
        import director14, science25, review26, stage14
        story=json.loads((Path(__file__).parent/"fixtures/arthropleura_v6.json").read_text())
        # Frozen V6 fixture; do not couple historical measured frames to future revisions.
        # Production run 49332038338: actual cached Elio boundaries, in 30 fps frames.
        counts=[130,106,129,133,140,108,100,115,102,93,155,38,91,112,104,118,83,193,131,218]
        for b,n in zip(story["beats"],counts,strict=True):
            b["seconds"]=n/30
        story["science"]["review_hash"]=science25.digest(story)
        plan=director14.direct(story,"short")
        review26.preflight(plan)
        self.assertEqual(plan["frames"],2399)
        self.assertEqual(plan["beats"][11]["pose"],"idea")
        # Check the measured plan at each scene's start/middle/end before TTS or full encode.
        for j,b in enumerate(plan["beats"]):
            a,z=b["start_frame"],b["end_exclusive"]
            for f in (a,(a+z-1)//2,z-1):
                stage14.frame(plan,j,f)
        del story["beats"][11]["quick_reveal"]
        story["science"]["review_hash"]=science25.digest(story)
        with self.assertRaisesRegex(ValueError,"Check timing/intensity"):
            director14.direct(story,"short")

    def test_paleo_real_geometry_and_stance(self):
        from props25 import _paleo_foot, _paleo_profile, arthropleura_paleo
        import library.paleo
        story=json.loads((ROOT/"episodes/arthropleura/story.json").read_text())
        self.assertTrue(library.paleo.validate(story))
        # Test the active visual contract, not the release number or fixed beat indices.
        living=[b for b in story["beats"] if b.get("shot")=="creature"]
        self.assertTrue(living)
        for b in living:
            self.assertEqual(b.get("paleo_visual"),"arthropleura_paleo_v6")
        self.assertTrue(any(b.get("paleo_scale") for b in living))
        # Revision bumps must preserve the contract without editing tests.
        for version in (story["version"],story["version"]+1,story["version"]+10):
            self.assertTrue(library.paleo.validate(dict(story,version=version)))
        # During stance world x is constant as the torso advances.
        speed=25
        for i in (0,5,11):
            for side in (-1,1):
                for pair in (0,1):
                    for k in range(80):
                        a=k*.01;b=a+.005
                        x1,y1=_paleo_foot(a,i,side,pair,speed)
                        x2,y2=_paleo_foot(b,i,side,pair,speed)
                        if y1==y2==0 and abs(x2-x1)<1:
                            self.assertAlmostEqual(speed*a+x1,speed*b+x2,places=6)
        self.assertGreater(_paleo_profile(9)[1],_paleo_profile(0)[1])
        images=[]
        for t in (.0,.2,.4):
            surface=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920)
            F.forest_back(ca.Context(surface),t)
            arthropleura_paleo(ca.Context(surface),680,1198,.95,t,speed=25)
            images.append(bytes(surface.get_data()))
        self.assertNotEqual(images[0],images[1])
