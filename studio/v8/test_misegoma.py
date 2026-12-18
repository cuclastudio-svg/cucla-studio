import unittest
import misegoma as M


def ep(build=(2.0, 1.5), climax=4.0, words=8, fmt="short", reason="big_reveal", n=1):
    beats = [dict(beat_id="b0", seconds=3, spoken="mở đầu")]
    for k in range(n):
        beats += [dict(beat_id=f"x{k}a", seconds=build[0], panel="build", spoken="a"),
                  dict(beat_id=f"x{k}b", seconds=build[1], panel="build", spoken="b"),
                  dict(beat_id=f"x{k}c", seconds=climax, panel="misegoma", chapter=k, spoken=" ".join(["chữ"] * words),
                       misegoma=dict(reason=reason, build_1="cận mắt", build_2="lao tới", climax="toàn cảnh",
                                     focus="điểm va chạm", emotion="choáng", why_big="phát hiện lớn"))]
        beats += [dict(beat_id=f"pad{k}{i}", seconds=8, spoken="nối") for i in range(9)]
    return dict(format=fmt, beats=beats)


class MiseGoma(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(M.validate(ep()), ["x0c"])

    def test_none_is_fine(self):
        self.assertEqual(M.validate(dict(beats=[dict(seconds=3)])), [])

    def test_holds(self):
        for bad in (ep(build=(3.0, 2.0)), ep(build=(1.5, 2.2)), ep(climax=2.5), ep(words=15),
                    ep(reason="explain"), ep(n=2)):
            with self.assertRaises(ValueError):
                M.validate(bad)

    def test_longform_one_per_chapter(self):
        self.assertEqual(len(M.validate(ep(fmt="longform", n=2))), 2)


if __name__ == "__main__":
    unittest.main()
