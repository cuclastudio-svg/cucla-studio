import tempfile
import unittest
from pathlib import Path
from .master import PART, archive, recover, upload, load, save


class Storage:
    def __init__(self):
        self.files = {}
        self.stop = True

    def put(self, name, data):
        if self.stop and self.files:
            raise TimeoutError
        assert name not in self.files
        self.files[name] = data
        return name

    def get(self, name, size):
        return self.files[name]


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.src, self.idx, self.dst = (root / n for n in ("a.mp4","index.json","b.mp4"))
        self.src.write_bytes(b"x"*PART + b"end")
        self.r = Storage()
        with self.assertRaises(TimeoutError):
            upload(self.src, self.idx, self.r)
        self.assertEqual(len(load(self.idx)["ids"]), 1)
        self.r.stop = False

    def test_resume_then_recover_from_telegram_index(self):
        archive(self.src, self.idx, self.dst, self.r)
        self.assertEqual(len(self.r.files), 3)
        self.dst.unlink()
        self.idx.write_bytes(self.r.files[load(self.idx)["receipt"]])
        recover(self.idx, self.dst, self.r)
        self.assertEqual(self.src.read_bytes(), self.dst.read_bytes())

    def test_changed_source(self):
        self.src.write_bytes(b"other")
        with self.assertRaises(ValueError):
            upload(self.src, self.idx, self.r)
        self.assertEqual(len(self.r.files), 1)

    def test_corruption(self):
        upload(self.src, self.idx, self.r)
        self.r.files[load(self.idx)["ids"][1]] = b"bad"
        with self.assertRaises(ValueError):
            recover(self.idx, self.dst, self.r)
        self.assertFalse(self.dst.exists())
        self.assertFalse(self.dst.with_suffix(".mp4.partial").exists())

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            recover(self.idx, self.dst, self.r)

    def test_existing_destination(self):
        self.dst.write_bytes(b"keep")
        upload(self.src, self.idx, self.r)
        with self.assertRaises(ValueError):
            recover(self.idx, self.dst, self.r)
        self.assertEqual(self.dst.read_bytes(), b"keep")
