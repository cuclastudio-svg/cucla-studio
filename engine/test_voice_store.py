import unittest, tempfile, json, shutil, wave
from pathlib import Path
from unittest.mock import Mock
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from engine.voice_store import Store, profile, identity, read_profile, valid


class VoiceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.store = Store(self.d)
        self.p = read_profile(Path("approved-voice/vach_da"))
        self.cfg = self.p[1]
        self.text = self.p[2]["input"][0]["content"][0]["text"]
        with wave.open(str(self.d / "mock.wav"), "wb") as f:
            f.setparams((1, 2, 24000, 0, "NONE", "none"))
            f.writeframes(b"aa" * 24000)
        self.api = Mock(return_value=(self.d / "mock.wav").read_bytes())

    def runone(self, p=None):
        return self.store.resolve("vach_da", p or self.p, True, self.api)

    def test_ten_render_restarts(self):
        original = self.runone()
        for i in range(10):
            cfg = dict(
                self.cfg,
                version=i,
                renderer=i,
                font=i,
                layout=i,
                color=i,
                mascot=i,
                caption=i,
                music=i,
                sfx=i,
                commit=i,
            )
            self.assertEqual(
                Store(self.d).resolve("other", profile(self.text, cfg), True, self.api),
                original,
            )
        self.api.assert_called_once()
        self.assertEqual(self.store.report()[1]["saved"], 10)

    def test_mix_failed_and_restore(self):
        path = self.runone()
        with self.assertRaises(RuntimeError):
            Mock(side_effect=RuntimeError("mix"))()
        shutil.copytree(self.d, self.d.parent / (self.d.name + "restore"))
        restored = self.d.parent / (self.d.name + "restore")
        self.addCleanup(shutil.rmtree, restored)
        self.assertEqual(
            Store(restored).resolve("rerun", self.p).read_bytes(), path.read_bytes()
        )
        self.api.assert_called_once()

    def test_parallel(self):
        with ThreadPoolExecutor(6) as pool:
            self.assertEqual(len(set(pool.map(lambda _: self.runone(), range(6)))), 1)
        self.api.assert_called_once()

    def test_429(self):
        self.api.side_effect = HTTPError("url", 429, "limited", {}, None)
        for text in ("one", "one", "two"):
            with self.assertRaises(RuntimeError):
                self.runone(profile(text, self.cfg))
        self.api.assert_called_once()
        self.assertEqual(self.store.report()[0]["http429"], 1)

    def test_limits(self):
        t = [1700000000]
        self.store.clock = lambda: t[0]
        for i in range(10):
            if i == 3:
                with self.assertRaises(RuntimeError):
                    self.runone(profile("four", self.cfg))
            if i % 3 == 0:
                t[0] += 61
            self.runone(profile(str(i), self.cfg))
        with self.assertRaises(RuntimeError):
            self.runone(profile("eleven", self.cfg))
        self.runone(profile("0", self.cfg))
        self.assertEqual(self.api.call_count, 10)

    def test_tpm_and_approval(self):
        with self.assertRaises(RuntimeError):
            self.runone(profile("x" * 10001, self.cfg))
        with self.assertRaises(ValueError):
            self.store.resolve("a", self.p, True, self.api, expected="wrong")
        self.api.assert_not_called()

    def test_corrupt(self):
        wavefile = self.runone()
        wavefile.write_bytes(b"broken")
        with self.assertRaises(RuntimeError):
            self.runone()
        self.api.assert_called_once()

    def test_failed_checkpoint(self):
        self.store.checkpoint = Mock(side_effect=RuntimeError("offline"))
        with self.assertRaises(RuntimeError):
            self.runone()
        self.api.assert_not_called()

    def test_cache_survives_bank_push_failure(self):
        self.store.checkpoint = Mock(side_effect=[None, RuntimeError("offline")])
        with self.assertRaises(RuntimeError):
            self.runone()
        self.assertTrue(self.runone().exists())
        self.api.assert_called_once()

    def test_identity(self):
        self.assertEqual(
            identity(self.p),
            Path("approved-voice/vach_da/approval.sha256").read_text().strip(),
        )
        self.assertNotEqual(
            identity(self.p), identity(profile(self.text + "!", self.cfg))
        )
        self.assertNotEqual(
            identity(self.p),
            identity(profile(self.text, dict(self.cfg, style="different"))),
        )

    def test_real_take(self):
        for folder in [
            Path("studio/v8/stories38/recording"),
            Path("voice-bank/takes") / identity(self.p),
        ]:
            if folder.exists():
                self.assertTrue(valid(folder, self.p))
                self.store.sources = [folder]
                for _ in range(10):
                    self.runone()
                self.api.assert_not_called()


class VoiceIdentityTests(unittest.TestCase):
    def setUp(self):
        from engine.voice_identity import choose_style
        self.choose = choose_style
        self.base = Path("approved-voice/vach_da/style.txt").read_text()
        self.tones = json.loads(Path("config/voice_tones.json").read_text())

    def test_new_shorts_cannot_override_identity(self):
        a = dict(slug="new_topic", version=1, format="short", voice_tone="short_comedy")
        x = self.choose(a, self.base, self.tones)
        self.assertIn("Voice identity lock:", x)
        self.assertEqual(x, self.choose(dict(a, voice_style="different voice", voice_style_note="faster and louder"), self.base, self.tones))
        self.assertEqual(x, self.choose(dict(a, slug="another_topic", voice_tone="long_serious"), self.base, self.tones))

    def test_old_profile_and_revision_cache(self):
        a = dict(slug="ngay_mat_ma_sat", version=1, format="short", voice_tone="short_comedy", voice_style_note="old note")
        old = self.base.rstrip()+" "+self.tones["short_comedy"]+" Script attitude: old note"
        self.assertEqual(old,self.choose(a,self.base,self.tones))
        self.assertEqual(old,self.choose(dict(a,version=2),self.base,self.tones,lambda s: s==old))
        self.assertIn("Voice identity lock:",self.choose(dict(a,version=2),self.base,self.tones))

    def test_longform_unchanged(self):
        a = dict(slug="long", format="longform", voice_style="historic style")
        self.assertEqual("historic style",self.choose(a,self.base,self.tones))
