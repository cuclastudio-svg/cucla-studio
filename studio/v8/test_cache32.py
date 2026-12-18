"""Use deterministic media stand-ins. No render, no network."""

import tempfile, json, unittest
from pathlib import Path
from unittest.mock import patch
import cache32 as C, review26


class Cache(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.out = Path(t.name)
        self.plan = dict(
            fmt="short",
            fps=30,
            width=1080,
            height=1920,
            lead_required=True,
            edition=16,
            voice=None,
            beats=[
                dict(beat_id=k, start_frame=j * 60, caption="A", sound="pop")
                for j, k in enumerate(["b01", "b02"])
            ],
        )
        self.count = [0, 0]
        self.worker("first")
        p = patch.object(C, "engine", return_value="v1")
        self.engine = p.start()
        self.addCleanup(p.stop)

    def worker(self, name):
        self.tmp = self.out / name / "project"
        self.tmp.mkdir(parents=True)

    def fake_video(self, job):
        p, j, tmp = job
        self.count[0] += 1
        key = p["beats"][j]["beat_id"]
        name = key + ".mp4"
        (tmp / name).write_bytes(b"test " + key.encode())
        return dict(beat_id=key, clip=name, plan26=review26.stamp(p))

    def fake_score(self, job):
        p, tmp = job
        self.count[1] += 1
        name = "audio_mix.wav"
        (tmp / name).write_bytes(b"audio")
        (tmp / "sound.json").write_text(
            json.dumps(dict(master=dict(file=name, sha256=C.digest(b"audio"))))
        )
        return name, review26.stamp(p)

    def render(self):
        rows = [C.video((self.plan, j, self.tmp), self.fake_video) for j in range(2)]
        file, token = C.audio((self.plan, self.tmp), self.fake_score)
        self.assertEqual(token, review26.stamp(self.plan))
        self.assertTrue(all(r["plan26"] == token for r in rows))
        self.assertEqual((self.tmp / file).read_bytes(), b"audio")
        return [r["cache32"] for r in rows]

    def test_caption_change(self):
        self.assertEqual(self.render(), ["miss", "miss"])
        self.worker("second")
        self.plan["beats"][0]["caption"] = "B"
        self.assertEqual(self.render(), ["miss", "hit"])
        self.assertEqual(self.count, [3, 1])

    def test_sound_change(self):
        self.render()
        self.plan["beats"][1]["sound"] = "wind"
        self.assertEqual(self.render(), ["hit", "hit"])
        self.assertEqual(self.count, [2, 2])

    def test_corrupt_entries(self):
        self.render()
        for p in self.out.rglob("*.zip"):
            p.write_bytes(b"truncated")
        self.assertEqual(self.render(), ["miss", "miss"])
        self.assertEqual(self.render(), ["hit", "hit"])
        self.assertEqual(self.count, [4, 2])

    def test_dependencies_and_absolute_time(self):
        self.render()
        self.plan["beats"][1]["start_frame"] += 1
        self.assertEqual(self.render(), ["hit", "miss"])
        self.engine.return_value = "v2"
        self.assertEqual(self.render(), ["miss", "miss"])
        self.assertEqual(self.count, [5, 3])

    def test_failure_does_not_create_entry(self):
        def fail(job):
            raise ValueError("bad clip")

        with self.assertRaisesRegex(ValueError, "bad clip"):
            C.video((self.plan, 0, self.tmp), fail)
        self.assertFalse(list(self.out.rglob("*.zip")))
