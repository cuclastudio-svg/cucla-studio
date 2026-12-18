import unittest
from unittest.mock import patch
import numpy as np
import reveal47

class RevealTest(unittest.TestCase):
    def beat(self):
        return dict(beat_id="b12", spoken="Và đây là Arthropleura.", protected_reveal="Arthropleura.", reveal_phrase="Arthropleura.", copy=["VÀ ĐÂY","LÀ..."], reveal_copy=["ARTHROPLEURA","XUẤT HIỆN"], start_frame=0,end_exclusive=38)
    def test_short_reveal_keeps_both_caption_windows(self):
        b=self.beat()
        with patch.object(reveal47.autoalign,"_read",return_value=(np.zeros(10),24000)), patch.object(reveal47.autoalign,"syllables",return_value=np.array([.12,.34,.55,.76,.96])):
            r=reveal47.apply({"beats":[b]},"cached.wav")
        self.assertEqual(r[0]["phrase"],"Arthropleura.")
        self.assertTrue(15<=b["reveal_frame"]<=23)
        self.assertEqual(" ".join(q[2] for q in b["subtitles"]),b["spoken"])
        self.assertTrue(all(z-a>=15 for a,z,_ in b["subtitles"]))
    def test_rejects_boolean_missing_copy_and_suffix(self):
        for changes in (dict(protected_reveal=True),dict(reveal_copy=None),dict(protected_reveal="Arthropleura")):
            b=dict(self.beat(),**changes)
            with self.assertRaisesRegex(ValueError,"HOLD reveal metadata"):
                reveal47.validate({"beats":[b]})
