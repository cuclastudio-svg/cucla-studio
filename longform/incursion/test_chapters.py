import unittest,tempfile
from pathlib import Path
from .chapters import HERE,compile_script,render_cached,key

class TestChapters(unittest.TestCase):
    def test_edit_scope(self):
        original=(HERE/'Incursion_V3.md').read_text()
        plan=compile_script(original)
        self.assertEqual(sum(c['frames_estimate'] for ch in plan for c in ch['cues']),17100)
        edit=compile_script(original.replace('Từ đèn tín hiệu','Từ đèn nhấp nháy'))
        for track in ['voice','score','picture']:
            changes=[a['id'] for a,b in zip(plan,edit) if a[track]!=b[track]]
            self.assertEqual(changes,['c03'] if track=='picture' else [])
    def test_cached(self):
        with tempfile.TemporaryDirectory() as d:
            count=[]
            def produce(p):
                count.append(1)
                p.write_bytes(b'test')
            def render():
                return render_cached(Path(d),'picture',key('scene'),'mp4',produce)
            self.assertEqual(render(),render())
            self.assertEqual(len(count),1)
            render().write_bytes(b'corrupt')
            self.assertEqual(render().read_bytes(),b'test')
            self.assertEqual(len(count),2)
