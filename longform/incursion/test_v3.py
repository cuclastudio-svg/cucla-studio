from .physics import countdown, R
from .chapters import compile_script,HERE
from longform.fullframe import overlay,ca,W,H,L
import unittest
import numpy as np

class TestV3(unittest.TestCase):
    def test_clock(self):
        rows=[countdown(t) for t in [48,36,24,14.75,12,6,1,0]]
        self.assertEqual([round(r['facing_surface_echo_s'],2) for r in rows[:2]],[2.20,1.95])
        for a,b in zip(rows,rows[1:]):
            self.assertGreater(a['distance_km'],b['distance_km'])
            self.assertGreater(a['facing_surface_echo_s'],b['facing_surface_echo_s'])
        self.assertAlmostEqual(rows[-1]['distance_km'],2*R,places=5)
    def test_copy(self):
        text=(HERE/'Incursion_V3.md').read_text()
        self.assertEqual(sum(len(c['cues']) for c in compile_script(text)),26)
        with self.assertRaises(ValueError):
            compile_script(text.replace('Cứ mỗi lần','Nó cứ mỗi lần'))
    def test_lock(self):
        self.assertEqual(L['brand']['color'],'#000000')
        result=[]
        for grey in (0.,.5,1.):
            bg=ca.ImageSurface(ca.FORMAT_RGB24,W,H)
            c=ca.Context(bg);c.set_source_rgb(grey,grey,grey);c.paint()
            layer=ca.ImageSurface(ca.FORMAT_ARGB32,W,H)
            overlay(ca.Context(layer),bg,'','')
            layer.flush()
            px=np.frombuffer(layer.get_data(),np.uint8).reshape(H,W,4)
            region=px[44:110,1650:1866]
            self.assertGreater(np.count_nonzero((region[:,:,3]==255)&(region[:,:,:3].sum(axis=2)==0)),200)
            result.append(region.tobytes())
        self.assertEqual(len(set(result)),1)
