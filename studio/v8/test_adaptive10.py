"""Offline regression. No TTS calls and no delivery credentials."""
import unittest, tempfile, json
from pathlib import Path
import numpy as np
from adaptive10 import score, SR, sha, validate
from review10 import evaluate, AXES, CHECKS


class MusicTest(unittest.TestCase):
    def test_loop(self):
        segs = [dict(start=0, end=3, role='hook'), dict(start=3, end=7, role='reveal')]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            voice = .1*np.sin(2*np.pi*172*np.arange(SR*7)/SR)
            def music(**kwargs):
                return score(root, 7, segs, voice=voice, impacts=[1.25], sync=[1.25, 3.4], **kwargs)
            first = music()
            self.assertTrue(np.array_equal(first, music()))
            plan = json.loads((root/'music_plan.json').read_text())['music_director']
            self.assertEqual([x['target_s'] for x in plan['sync_events']], [3.4])
            self.assertFalse(np.array_equal(first, music(variant='A')))
            self.assertFalse(np.array_equal(first, music(brand='cucla')))
            with self.assertRaises(ValueError):
                validate([segs[0], dict(segs[1], start=2)], 7)
            with self.assertRaises(ValueError):
                score(root, 7, segs, voice=np.zeros(SR*7))
            (root/'mix_report.json').write_text('{}')
            master = root/'fixture'
            master.write_text('fixture')
            self.assertTrue(evaluate(root, master, {}))
            review = dict.fromkeys(CHECKS, True)
            review.update(sha256=sha(master), scores=dict.fromkeys(AXES,4),
                          reviewer='test fixture', lufs=-15, dbtp=-2, technical_pass=True)
            self.assertFalse(evaluate(root, master, review))
            review['scores']['sync'] = 2
            self.assertTrue(evaluate(root, master, review))
            review['scores']['sync'] = 4
            master.write_text('changed')
            self.assertTrue(evaluate(root, master, review))


if __name__ == '__main__':
    unittest.main()
