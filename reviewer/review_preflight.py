#!/usr/bin/env python3
"""Reviewer preflight for the exact submitted Pocket Scan APK. No keys required.

The optional backend health check is loopback-only and does not request market
data or touch a wallet. Installation and ADB device selection remain explicit.
"""
import argparse, hashlib, json, pathlib, sys, urllib.request, urllib.error

EXPECTED_APK_SHA256="bb3ca63d208936e966058c0114fb379a6d0f46faa0fe57ea861a82334b648276"
EXPECTED_APK_BYTES=163675121
BACKEND_HEALTH="http://127.0.0.1:8769/health"
MAX_HEALTH_BYTES=4096

def hash_file(path,*,max_bytes=200_000_000):
    h=hashlib.sha256();size=0
    with pathlib.Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):
            size+=len(b)
            if size>max_bytes:raise ValueError("File exceeds size budget")
            h.update(b)
    return size,h.hexdigest()

def apk_check(path,expected_hash=EXPECTED_APK_SHA256,expected_size=EXPECTED_APK_BYTES):
    size,digest=hash_file(path)
    return {"bytes":size,"sha256":digest,"matches_reviewed_apk":size==expected_size and digest==expected_hash}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):raise ValueError("Redirect rejected")

def validate_health(raw):
    if not isinstance(raw,bytes) or not 1<=len(raw)<=MAX_HEALTH_BYTES:raise ValueError("Invalid health response size")
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError("Duplicate response key")
            d[k]=v
        return d
    r=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(r,dict) or set(r)!={"ok","version","service"} or r["ok"] is not True or type(r["version"]) is not int or r["version"]!=1 or r["service"]!="pocket-scan":
        raise ValueError("Unexpected local backend health response")
    return {"backend_health_verified":True,"version":1,"market_requests":0}

def backend_health():
    req=urllib.request.Request(BACKEND_HEALTH,headers={"Accept":"application/json","User-Agent":"MIDAS-Pocket-Review/1"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=4) as res:
        if res.status!=200 or res.geturl()!=BACKEND_HEALTH:raise ValueError("Local backend unavailable")
        return validate_health(res.read(MAX_HEALTH_BYTES+1))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apk",required=True,type=pathlib.Path)
    p.add_argument("--backend-health",action="store_true",help="Optionally check the operator's loopback backend; no provider call")
    a=p.parse_args()
    result=apk_check(a.apk)
    if not result["matches_reviewed_apk"]:
        print(json.dumps(result,indent=2));return 2
    if a.backend_health:
        try:result.update(backend_health())
        except Exception as e:result.update(backend_health_verified=False,error_type=type(e).__name__)
    print(json.dumps(result,indent=2))
    return 0 if result["matches_reviewed_apk"] and (not a.backend_health or result["backend_health_verified"]) else 2
if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception as e:raise SystemExit("Stopped safely ("+type(e).__name__+")")
