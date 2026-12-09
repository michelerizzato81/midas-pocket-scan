import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import review_012_preflight as r

class Tests(unittest.TestCase):
    def test_exact(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.apk";p.write_bytes(b"synthetic test")
            with patch.object(r,"APK_BYTES",p.stat().st_size),patch.object(r,"APK_SHA256",hashlib.sha256(p.read_bytes()).hexdigest()):
                self.assertTrue(r.check_apk(p)["pass"])
    def test_wrong_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.apk";p.write_bytes(b"bad")
            with patch.object(r,"APK_BYTES",3):
                self.assertFalse(r.check_apk(p)["pass"])
                self.assertTrue(r.check_apk(p)["size_match"])
    def test_wrong_size(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.apk";p.write_bytes(b"bad")
            with patch.object(r,"APK_BYTES",2):
                self.assertFalse(r.check_apk(p)["pass"])
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):r.check_apk(Path(d)/"absent.apk")
if __name__=="__main__":unittest.main()
