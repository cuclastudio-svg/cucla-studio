import json, tempfile, unittest
from pathlib import Path
import export

class Packaging(unittest.TestCase):
    def test_episode(self):
        root=export.ROOT/'episodes'
        cfg=json.loads((root/'vach_da.json').read_bytes())
        self.assertEqual(export.sha(root/'vach_da.jpg'),cfg['thumbnail_sha256'])
        titles=[cfg[k] for k in ('yt_title','fb','tiktok')]
        self.assertEqual(len(set(titles)),3)
        self.assertNotIn('#',''.join(titles))
        self.assertEqual(export.TAG,'#cuclastudio #whatif')

    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)
            def run():
                export.pack(src,src/'out','vach_da',1,'a'*40,'demo')
            with self.assertRaisesRegex(ValueError,'assets'):
                run()
            cfg=json.loads((export.ROOT/'episodes/vach_da.json').read_bytes())
            mp4=src/(cfg['master']+'.mp4')
            mp4.write_bytes(b'invalid')
            mp4.with_suffix('.srt').write_text('-->')
            t=dict(errors=[],decode_ok=True,sha256=export.sha(mp4),checks=dict.fromkeys(export.CHECKS,True))
            qc=dict(technical=t,publish=False,voice_sha256=cfg['voice_sha256'],status='HOLD')
            for patch in [dict(status='HOLD'),dict(checks={}),dict(errors=['bad']),dict(sha256='b'*64)]:
                (src/'qc.json').write_text(json.dumps({**qc,'technical':{**t,**patch}}))
                with self.assertRaisesRegex(ValueError,'technical QC'):
                    run()
            (src/'qc.json').write_text(json.dumps({**qc,'publish':True}))
            with self.assertRaisesRegex(ValueError,'envelope'):
                run()


class Keys(unittest.TestCase):
    def test_stable_separated_keys(self):
        import bootstrap
        original=bootstrap.env
        try:
            bootstrap.env={"TELEGRAM_BOT_TOKEN":"123456:"+"a"*35}
            self.assertEqual(bootstrap.internal("ingest"),bootstrap.internal("ingest"))
            self.assertNotEqual(bootstrap.internal("ingest"),bootstrap.internal("job"))
            self.assertEqual(len(bootstrap.derived("vault")),32)
            bootstrap.env={"TELEGRAM_BOT_TOKEN":"123456:"+"b"*35}
            self.assertNotEqual(bootstrap.internal("ingest"),
                                __import__("hmac").new(
                                    __import__("hmac").new(("123456:"+"a"*35).encode(),
                                       b"cucla-studio/distribution/v1",
                                       __import__("hashlib").sha256).digest(),
                                    b"ingest",__import__("hashlib").sha256).hexdigest())
        finally:
            bootstrap.env=original
