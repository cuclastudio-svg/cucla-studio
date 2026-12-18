import tempfile, unittest, wave
from pathlib import Path
from engine import cast_voice as C, voice_handoff as H


def wav(path, sec, rate=24000):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "")); w.writeframes(b"\x84\x03" * int(sec * rate))


class T(unittest.TestCase):
    def test_round_trip(s):
        q = dict(vien=["Nhìn thử không?", "Tối nào trời quang, anh cũng lên đồi ngắm sao."], lam=["Chào em, chị là Lam."])
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); bank, box = t / "bank", t / "box"; box.mkdir(); bank.mkdir()
            s.assertEqual(len(H.out(q, bank, t / "kit", "Thử T99")), 2); doc = (t / "kit/BAN_GIAO.md").read_text(encoding="utf-8")
            s.assertNotIn("{", doc.replace("{who}", "")); s.assertIn("film=T99", doc); s.assertEqual((t / "kit/loi_doc/vien.txt").read_text(encoding="utf-8").splitlines(), q["vien"])
            wav(box / "vien.wav", 5); wav(box / "lam.wav", 60); wav(box / "ai.wav", 5)
            ok, bad = H.take_in(q, bank, box); s.assertEqual(ok, ["vien"]); s.assertEqual(len(bad), 2)          # lam quá dài, ai không có trong tập
            p = C.profile("vien", q["vien"]); s.assertTrue(C.valid(C.take(bank, "vien", p), p)); s.assertEqual(H.take_in(q, bank, box)[0], [])
            wav(box / "vien.wav", 6); s.assertEqual(H.take_in(q, bank, box)[0], ["vien"]); s.assertEqual(len(H.out(q, bank, t / "kit2", "Thử T99")), 1)


if __name__ == "__main__":
    unittest.main()
