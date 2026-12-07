import hashlib, json, pathlib, tempfile, unittest
import review_preflight as r
class Tests(unittest.TestCase):
 def test_exact_hash_and_size(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'fixture.apk';p.write_bytes(b'example')
   self.assertTrue(r.apk_check(p,hashlib.sha256(b'example').hexdigest(),7)['matches_reviewed_apk'])
 def test_hash_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'fixture.apk';p.write_bytes(b'example')
   self.assertFalse(r.apk_check(p,'0'*64,7)['matches_reviewed_apk'])
 def test_size_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'fixture.apk';p.write_bytes(b'example')
   self.assertFalse(r.apk_check(p,hashlib.sha256(b'example').hexdigest(),8)['matches_reviewed_apk'])
 def test_file_budget(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'fixture.apk';p.write_bytes(b'example')
   with self.assertRaises(ValueError):r.hash_file(p,max_bytes=6)
 def test_expected_health(self):
  self.assertTrue(r.validate_health(b'{"ok":true,"version":1,"service":"pocket-scan"}')['backend_health_verified'])
 def test_wrong_service(self):
  with self.assertRaises(ValueError):r.validate_health(b'{"ok":true,"version":1,"service":"other"}')
 def test_duplicate_keys(self):
  with self.assertRaises(ValueError):r.validate_health(b'{"ok":true,"ok":true,"version":1,"service":"pocket-scan"}')
 def test_boolean_version(self):
  with self.assertRaises(ValueError):r.validate_health(b'{"ok":true,"version":true,"service":"pocket-scan"}')
 def test_response_limit(self):
  with self.assertRaises(ValueError):r.validate_health(b'x'*4097)
