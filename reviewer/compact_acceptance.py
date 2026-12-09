#!/usr/bin/env python3
"""Read-only acceptance audit for the Pocket Scan 0.1.3 staging artifact.

Does not install, modify, sign, publish, access a wallet, or request market data.
Run with the verified 0.1.2 review APK as the baseline. This is a package-level
gate only; even a passing staging APK is NOT verified for native wallet identity.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile

ROOT=Path(__file__).resolve().parent
def tools_dir():
    override=os.environ.get("MIDAS_ANDROID_BUILD_TOOLS")
    if override:return Path(override)
    sdk=os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk:raise ValueError("Set ANDROID_HOME or MIDAS_ANDROID_BUILD_TOOLS")
    folders=[p for p in (Path(sdk)/"build-tools").iterdir()
             if p.is_dir() and re.fullmatch(r"[0-9]+(?:\.[0-9]+)*",p.name)
             and (p/"aapt").is_file() and (p/"apksigner").is_file()]
    if not folders:raise ValueError("Installed Android build-tools required")
    return max(folders,key=lambda p:tuple(map(int,p.name.split("."))))
BASE_HASH="9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260"
REVIEW_CERT="0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb"
PACKAGE="it.midas.pocketscan.identityreview"
HOST="square-dawn-518c.rzzmhl1.workers.dev"
MAX_BYTES=512*1024*1024

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def run(tool,*args):
    env=os.environ.copy()
    return subprocess.check_output([str(tools_dir()/tool),*map(str,args)],env=env,text=True,timeout=60,stderr=subprocess.STDOUT)

def network_policy(manifest,resources,xml_reader):
    # Resolve the resource actually referenced by the application manifest.
    # AAPT may shorten ZIP paths, so the logical resource name is not a path.
    refs=re.findall(r"android:networkSecurityConfig\([^)]*\)=@0x([a-fA-F0-9]+)",manifest)
    if len(refs)!=1:raise ValueError("Exactly one network-security resource expected")
    ref=refs[0].lower()
    matches=re.findall(r'^\s*resource 0x'+re.escape(ref)+r' '+re.escape(PACKAGE)+r':xml/midas_network_security: t=0x03[^\n]*\n\s*\(string(?:8|16)\) "([^"]+)"$',resources,re.M|re.I)
    if len(matches)!=1 or not re.fullmatch(r"res/[A-Za-z0-9_./-]+\.xml",matches[0]) or ".." in matches[0].split("/"):
        raise ValueError("Unresolved or ambiguous compiled network-security resource")
    path=matches[0]
    xml=xml_reader(path)
    normalized=[re.sub(r" \(line=\d+\)$","",x.rstrip()) for x in xml.splitlines() if x.strip()]
    expected=[
      'E: network-security-config',
      '  E: base-config',
      '    A: cleartextTrafficPermitted=(type 0x12)0x0',
      '  E: domain-config',
      '    A: cleartextTrafficPermitted=(type 0x12)0xffffffff',
      '    E: domain',
      '      A: includeSubdomains=(type 0x12)0x0',
      '      C: "127.0.0.1"'
    ]
    if normalized!=expected:raise ValueError("Compiled network-security policy differs from exact loopback-only baseline")
    return {"resource_path":path,"policy_lines":normalized,
            "policy_sha256":hashlib.sha256("\n".join(normalized).encode()).hexdigest()}

def inspect(apk):
    p=Path(apk)
    size=p.stat().st_size
    if not 0<size<=MAX_BYTES:raise ValueError("APK size outside review bound")
    groups=collections.Counter()
    seen=set()
    with zipfile.ZipFile(p) as z:
        if len(z.infolist())>20000:raise ValueError("Too many archive entries")
        for entry in z.infolist():
            if entry.filename in seen:raise ValueError("Duplicate APK entry")
            seen.add(entry.filename)
            bits=entry.filename.split("/")
            if not entry.is_dir() and bits[0]=="lib":
                if len(bits)<3:raise ValueError("Invalid native library path")
                groups[bits[1]]+=entry.compress_size
        if not {"AndroidManifest.xml","classes.dex","assets/index.android.bundle"}<=seen:
            raise ValueError("Missing APK structure or bundled JS")
    signer=run("apksigner","verify","--verbose","--print-certs",p)
    certs=re.findall(r"^Signer #[0-9]+ certificate SHA-256 digest: ([0-9a-f]{64})$",signer,re.M)
    if len(certs)!=1:raise ValueError("Exactly one verified signer required")
    badging=run("aapt","dump","badging",p)
    manifest=run("aapt","dump","xmltree",p,"AndroidManifest.xml")
    pkg=re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'",badging,re.M)
    if not pkg:raise ValueError("Cannot parse package metadata")
    perms=sorted(re.findall(r"^uses-permission: (.*)$",badging,re.M))
    native=re.search(r"^native-code: (.*)$",badging,re.M)
    abis=sorted(re.findall(r"'([^']+)'",native.group(1))) if native else []
    if abis!=sorted(groups):raise ValueError("APK ABI inventory differs from manifest tool")
    fields={}
    for k in ("sdkVersion","targetSdkVersion"):
        match=re.search("^"+k+r":'([0-9]+)'$",badging,re.M)
        if not match:raise ValueError("Missing SDK version")
        fields[k]=int(match.group(1))
    # Compare relevant manifest markers, not numeric resource IDs.
    security={
      "cleartext_disabled":bool(re.search(r"android:usesCleartextTraffic\([^)]*\)=\(type 0x12\)0x0",manifest)),
      "network_security_config_present":"android:networkSecurityConfig(" in manifest,
      "autoverify_present":bool(re.search(r"android:autoVerify\([^)]*\)=\(type 0x12\)0xffffffff",manifest)),
      "identity_host_present":'="'+HOST+'"' in manifest,
      "both_identity_paths_present":all('="'+x+'"' in manifest for x in ("/pocket-scan-review/","/pocket-scan-review"))
    }
    policy=network_policy(manifest,run("aapt","dump","--values","resources",p),
                          lambda resource:run("aapt","dump","xmltree",p,resource))
    if policy["resource_path"] not in seen:raise ValueError("Compiled resource missing from APK")
    return {"size_bytes":size,"sha256":sha(p),"package":pkg.group(1),
            "version_code":pkg.group(2),"version_name":pkg.group(3),
            "signer_sha256":certs[0],"verified_signature":True,
            "abis":abis,"compressed_native_bytes":dict(sorted(groups.items())),
            "permissions":perms,"security_markers":security,
            "network_security_policy":policy,**fields}

def baseline(path):
    a=inspect(path)
    if a["sha256"]!=BASE_HASH or a["signer_sha256"]!=REVIEW_CERT or a["package"]!=PACKAGE or a["version_code"]!="2" or a["version_name"]!="0.1.2":
        raise ValueError("Original verified baseline identity mismatch")
    if not all(a["security_markers"].values()):raise ValueError("Baseline manifest markers missing")
    return a

def assess(a,b):
    return {
      "baseline_exact":True,
      "package_unchanged":b["package"]==PACKAGE,
      "version_013":b["version_code"]=="3" and b["version_name"]=="0.1.3",
      "arm64_only":b["abis"]==["arm64-v8a"],
      "smaller_than_universal":b["size_bytes"]<a["size_bytes"],
      "permissions_unchanged":a["permissions"]==b["permissions"],
      "sdk_versions_unchanged":all(a[k]==b[k] for k in ("sdkVersion","targetSdkVersion")),
      "identity_security_markers_retained":all(b["security_markers"].values()) and a["security_markers"]==b["security_markers"],
      "network_security_policy_unchanged":a["network_security_policy"]["policy_sha256"]==b["network_security_policy"]["policy_sha256"],
      "staging_signature_verified":b["verified_signature"] is True,
      "not_dedicated_review_signer":b["signer_sha256"]!=REVIEW_CERT
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--candidate",type=Path)
    args=parser.parse_args()
    a=baseline(args.baseline)
    result={"scope":"Package-level audit only; no native runtime, wallet identity or payment claims.",
            "baseline":a}
    if args.candidate:
        b=inspect(args.candidate);checks=assess(a,b)
        result.update(candidate=b,checks=checks,package_gate_passed=all(checks.values()),
                      reduction_percent=round(100*(1-b["size_bytes"]/a["size_bytes"]),3))
    else:result["baseline_only"]=True
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0 if not args.candidate or result["package_gate_passed"] else 2
if __name__=="__main__":raise SystemExit(main())
