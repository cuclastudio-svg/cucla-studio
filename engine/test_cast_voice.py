import io, json, struct, tempfile, unittest, wave
from pathlib import Path
from engine import cast_voice as C
from engine.voice_store import Store


def wav(p):
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setparams((1, 2, 24000, 0, "NONE", "")); w.writeframes(struct.pack("<h", 900) * 24000); w.close(); return b.getvalue()


class T(unittest.TestCase):
    def setUp(s):
        s.d = tempfile.TemporaryDirectory(); s.now = 1_800_000_000.0; s.calls = 0; s.store = Store(s.d.name, clock=lambda: s.now)

    def tearDown(s):
        s.d.cleanup()

    def send(s, p):
        s.calls += 1; return wav(p)

    def wait(s, t):
        s.now += t

    def test_one_call_per_character(s):
        from longform.film import read, voice_lines
        lines = voice_lines(read(C.ROOT / "series/tan_so_47/phim/T01.txt"))
        s.assertEqual(set(lines), {"dan", "cucla", "tin", "lam", "dau", "nhip", "mam", "vien"})          # Bíp không thu giọng
        for who, q in lines.items():
            C.acquire(s.store, who, q, s.send, s.wait)
        s.assertEqual(s.calls, 8); C.acquire(s.store, "tin", lines["tin"], s.send, s.wait); s.assertEqual(s.calls, 8)
        t = [r["at"] for r in s.store.rows() if r["event"] == "requests"]; s.assertTrue(all(b - a >= 60 for a, b in zip(t, t[3:])))
        for i in range(C.RPD - 8):
            C.acquire(s.store, "tin", [f"Câu {i}"], s.send, s.wait)
        with s.assertRaises(RuntimeError):
            C.acquire(s.store, "tin", ["Quá hạn"], s.send, s.wait)

    def test_retry_only_when_overloaded(s):
        class Busy(Exception):
            code = 503

        def busy(p):
            s.calls += 1; raise Busy()
        for _ in range(4):
            with s.assertRaises(RuntimeError):
                C.acquire(s.store, "tin", ["Thử lại"], busy, s.wait)
        s.assertEqual(s.calls, 3)


if __name__ == "__main__":
    unittest.main()
