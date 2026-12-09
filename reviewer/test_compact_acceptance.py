"""Offline negative controls for the compiled resource acceptance gate."""
import unittest
from copy import deepcopy
import json
from pathlib import Path
import compact_acceptance as a

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.base=json.loads(Path(__file__).resolve().parent.joinpath("COMPACT_ACCEPTANCE_013.json").read_text())["baseline"]
        self.manifest="A: android:networkSecurityConfig(0x01010527)=@0x7f130005"
        self.res='        resource 0x7f130005 '+a.PACKAGE+':xml/midas_network_security: t=0x03 d=0x00000123 (s=0x0008 r=0x00)\n          (string8) "res/b9.xml"'
        self.xml="\n".join(self.base["network_security_policy"]["policy_lines"])
    def policy(self,manifest=None,res=None,xml=None):
        return a.network_policy(self.manifest if manifest is None else manifest,self.res if res is None else res,
            lambda _:self.xml if xml is None else xml)
    def test_baseline_policy(self):
        self.assertEqual(self.policy(),self.base["network_security_policy"])
    def test_resource_rename_and_id_change(self):
        m=self.manifest.replace("7f130005","7f13000a")
        r=self.res.replace("7f130005","7f13000a").replace("res/b9.xml","res/other.xml")
        self.assertEqual(self.policy(m,r)["policy_sha256"],self.policy()["policy_sha256"])
    def test_wrong_reference(self):
        with self.assertRaises(ValueError):self.policy(manifest=self.manifest.replace("7f130005","7f13000a"))
    def test_ambiguous_reference(self):
        with self.assertRaises(ValueError):self.policy(manifest=self.manifest+"\n"+self.manifest)
    def test_insecure_base(self):
        with self.assertRaises(ValueError):self.policy(xml=self.xml.replace("cleartextTrafficPermitted=(type 0x12)0x0","cleartextTrafficPermitted=(type 0x12)0xffffffff",1))
    def test_wrong_domain(self):
        with self.assertRaises(ValueError):self.policy(xml=self.xml.replace("127.0.0.1","example.com"))
    def test_subdomain_expansion(self):
        with self.assertRaises(ValueError):self.policy(xml=self.xml.replace("includeSubdomains=(type 0x12)0x0","includeSubdomains=(type 0x12)0xffffffff"))
    def test_extra_domain(self):
        with self.assertRaises(ValueError):self.policy(xml=self.xml+'\n    E: domain\n      C: "example.com"')
    def test_path_escape(self):
        with self.assertRaises(ValueError):self.policy(res=self.res.replace("res/b9.xml","res/../b9.xml"))
    def test_missing_resource(self):
        with self.assertRaises(ValueError):self.policy(res="")
    def test_baseline_not_candidate(self):
        checks=a.assess(self.base,self.base)
        for k in ("version_013","arm64_only","smaller_than_universal","not_dedicated_review_signer"):
            self.assertFalse(checks[k])
    def test_permission_change_rejected(self):
        c=deepcopy(self.base);c["permissions"].append("name='android.permission.RECORD_AUDIO'")
        self.assertFalse(a.assess(self.base,c)["permissions_unchanged"])
if __name__=="__main__":unittest.main()
