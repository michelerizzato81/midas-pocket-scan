#!/usr/bin/env python3
"""Read-only APK payload inventory. Never writes, strips, or signs an APK."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile

ABIS={"arm64-v8a","armeabi-v7a","x86","x86_64"}
MAX_APK=512*1024*1024
def inspect(path):
    path=Path(path)
    size=path.stat().st_size
    if not 0<size<=MAX_APK:raise ValueError("Unexpected APK size")
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    groups=Counter();seen=set()
    with zipfile.ZipFile(path) as z:
        files=z.infolist()
        if len(files)>20000:raise ValueError("Unexpected ZIP entry count")
        for entry in files:
            if entry.filename in seen:raise ValueError("Duplicate APK entry")
            seen.add(entry.filename)
            if entry.is_dir():continue
            bits=entry.filename.split("/")
            if bits[0]=="lib":
                if len(bits)<3 or bits[1] not in ABIS:
                    raise ValueError("Unexpected native library path")
                groups[bits[1]]+=entry.compress_size
        if not {"AndroidManifest.xml","classes.dex"}<=seen or not groups:
            raise ValueError("Missing APK structure")
    return {"size_bytes":size,"sha256":h.hexdigest(),
            "abi_library_compressed_bytes":dict(sorted(groups.items())),
            "abi_count":len(groups),
            "arm64_only":set(groups)=={"arm64-v8a"},
            "arm64_payload_size_estimate_bytes":size-sum(groups.values())+groups["arm64-v8a"] if "arm64-v8a" in groups else None,
            "scope":"ZIP compressed-byte inventory only; estimate retains original ZIP overhead. Not a new build, signature verification or runtime result."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk",required=True,type=Path)
    parser.add_argument("--require-arm64-only",action="store_true")
    a=parser.parse_args()
    result=inspect(a.apk)
    print(json.dumps(result,indent=2,sort_keys=True))
    return 2 if a.require_arm64_only and not result["arm64_only"] else 0
if __name__=="__main__":raise SystemExit(main())
