from pathlib import Path
import tempfile
import unittest
import zipfile
import apk_abi_audit as audit
class Tests(unittest.TestCase):
    def make(self,entries):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        p=Path(d.name)/"test.apk"
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_STORED) as z:
            for n,b in entries:z.writestr(n,b)
        return p
    def test_inventory(self):
        p=self.make([("AndroidManifest.xml",b"fixture"),("classes.dex",b"fixture"),("lib/arm64-v8a/libtest.so",b"1234"),("lib/x86_64/libtest.so",b"1234567")])
        r=audit.inspect(p)
        self.assertEqual(r["abi_count"],2);self.assertFalse(r["arm64_only"])
        self.assertEqual(r["abi_library_compressed_bytes"],{"arm64-v8a":4,"x86_64":7})
        self.assertEqual(r["arm64_payload_size_estimate_bytes"],p.stat().st_size-7)
    def test_arm_only(self):
        p=self.make([("AndroidManifest.xml",b"fixture"),("classes.dex",b"fixture"),("lib/arm64-v8a/libtest.so",b"test")])
        self.assertTrue(audit.inspect(p)["arm64_only"])
    def test_unknown_abi(self):
        p=self.make([("AndroidManifest.xml",b"fixture"),("classes.dex",b"fixture"),("lib/unknown/libtest.so",b"test")])
        with self.assertRaises(ValueError):audit.inspect(p)
    def test_missing_structure(self):
        p=self.make([("lib/arm64-v8a/libtest.so",b"test")])
        with self.assertRaises(ValueError):audit.inspect(p)
if __name__=="__main__":unittest.main()
