#!/usr/bin/env python3
"""Offline file-integrity check for the exact Pocket Scan 0.1.2 reviewer APK.

No network, installation, wallet operation or provider request. Hash equality
does not replace Android APK signature or Digital Asset Links verification.
"""
import argparse
import hashlib
import json
from pathlib import Path

APK_BYTES=163780304
APK_SHA256="9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260"

def check_apk(path):
    path=Path(path)
    if not path.is_file():
        raise ValueError("APK file unavailable")
    n=0
    digest=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            n+=len(chunk)
            if n>APK_BYTES:
                return {"size_match":False,"sha256_match":False,"pass":False}
            digest.update(chunk)
    good=n==APK_BYTES and digest.hexdigest()==APK_SHA256
    return {"size_match":n==APK_BYTES,"sha256_match":digest.hexdigest()==APK_SHA256,
            "pass":good}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk",required=True,type=Path)
    args=parser.parse_args()
    try:
        result=check_apk(args.apk)
    except (OSError,ValueError):
        result={"size_match":False,"sha256_match":False,"pass":False}
    result.update(package="it.midas.pocketscan.identityreview",version="0.1.2",
                  scope="File identity only; no Android runtime or wallet verification")
    print(json.dumps(result,indent=2))
    return 0 if result["pass"] else 2
if __name__=="__main__":raise SystemExit(main())
