import json,copy,tempfile,unittest
from pathlib import Path
from longform.archive import PART,split,restore,upload_ranges
class ArchiveTest(unittest.TestCase):
    def test_exact_roundtrip_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);master=root/"master.mp4"
            block=bytes(range(256))*4096
            with master.open("wb") as f:
                for i in range(39):f.write(block)
                f.write(b"tail")
            m=split(master,root/"parts")
            self.assertEqual(len(m["parts"]),3)
            self.assertTrue(all(p["size"]<20_000_000 for p in m["parts"]))
            result=restore(m,lambda p:(root/"parts"/p["name"]).read_bytes(),root/"restored.mp4")
            self.assertEqual(master.read_bytes(),result.read_bytes())
            r=list(upload_ranges(m,PART+256*1024))
            self.assertEqual(r[0][1],256*1024)
            self.assertEqual(r[-1][-1],m["size"]-1)
            with self.assertRaises(ValueError):restore(m,lambda p:b"bad",root/"bad.mp4")
            self.assertFalse((root/"bad.mp4").exists())
            self.assertFalse((root/"bad.mp4.partial").exists())
            damaged=copy.deepcopy(m);damaged["parts"][1]["offset"]+=1
            with self.assertRaises(ValueError):list(upload_ranges(damaged))
