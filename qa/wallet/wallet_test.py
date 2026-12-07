#!/usr/bin/env python3
"""Exercise only the official Fake Wallet and verify an exact nonfinancial signature.
No transaction instructions, imported seed, actual wallet or live data calls."""
import base64, json, os, pathlib, re, subprocess, time, xml.etree.ElementTree as ET
from datetime import datetime, timezone

PKG="it.midas.pocketscan.qa"
FAKE="com.solana.mobilewalletadapter.fakewallet"
APK="android/app/build/outputs/apk/release/app-release.apk"
OUT=pathlib.Path("wallet-evidence")
OUT.mkdir(exist_ok=True)
RESULTS=[]
MSG=("MIDAS Pocket Scan QA run "+os.environ["GITHUB_RUN_ID"]+": offline test only. No transaction or authorization.").encode()

def cmd(*args,timeout=40,binary=False):
 p=subprocess.run(args,capture_output=True,timeout=timeout)
 if p.returncode:
  raise RuntimeError(f"{args[0]} failed: {p.stderr.decode(errors='replace')[-300:]}")
 return p.stdout if binary else p.stdout.decode(errors="replace").strip()

def adb(*args,**kw):return cmd("adb",*args,**kw)
def sh(*args,**kw):return adb("shell",*args,**kw)
def nodes():
 last=None
 for _ in range(3):
  try:
   sh("uiautomator","dump","/sdcard/pocket-wallet-qa.xml",timeout=22)
   return list(ET.fromstring(adb("exec-out","cat","/sdcard/pocket-wallet-qa.xml",binary=True)).iter("node"))
  except Exception as e:last=e;time.sleep(.4)
 raise RuntimeError(f"UI dump unavailable: {type(last).__name__}")
def val(n):return n.attrib.get("text","") or n.attrib.get("content-desc","")
def rect(n):
 a=list(map(int,re.findall(r"\d+",n.attrib.get("bounds",""))))
 if len(a)!=4 or a[2]<=a[0] or a[3]<=a[1] or a[0]>=1080 or a[1]>=2340:return None
 return a
def match(ns,txt,pkg=None,exact=True):
 return next((n for n in ns if rect(n) and (pkg is None or n.attrib.get("package")==pkg) and (val(n).casefold()==txt.casefold() if exact else txt.casefold() in val(n).casefold())),None)
def tap(n):
 x1,y1,x2,y2=rect(n)
 sh("input","tap",str((x1+min(x2,1079))//2),str((y1+min(y2,2339))//2))
 time.sleep(.6)
def swipe(down=True):
 sh("input","swipe","540","1872" if down else "600","540","620" if down else "1872","400")
 time.sleep(.5)
def wait(txt,pkg=PKG,exact=True,seconds=50):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  n=match(nodes(),txt,pkg,exact)
  if n is not None:return n
  time.sleep(.4)
 raise AssertionError(f"Missing UI: {txt}")
def seek(txt,exact=True):
 for i in range(10):
  n=match(nodes(),txt,PKG,exact)
  if n is not None:return n
  if i<9:swipe()
 raise AssertionError("Missing scrolled UI: "+txt)
def capture(name):
 (OUT/(name+".png")).write_bytes(adb("exec-out","screencap","-p",binary=True))
def passed(name):
 RESULTS.append({"check":name,"status":"PASS"})
 print("PASS",name,flush=True)
def fake_approve(stage):
 # Permit precisely the reviewed Fake Wallet buttons; never approve a transaction.
 deadline=time.monotonic()+100
 while time.monotonic()<deadline:
  ns=nodes()
  if any(match(ns,t,FAKE) is not None for t in ("Sign transaction(s)","Sending transaction(s)","Send transaction to cluster")):
   raise AssertionError("Transaction prompt forbidden")
  if stage=="connect" and match(ns,"Authorize dapp",FAKE) is not None:
   if not match(ns,"MIDAS Pocket Scan QA",FAKE,False) or not any("devnet" in val(n).casefold() for n in ns if n.attrib.get("package")==FAKE):
    raise AssertionError("Unexpected dapp identity or cluster")
   btn=next((n for n in ns if n.attrib.get("package")==FAKE and n.attrib.get("resource-id","").endswith(":id/btn_authorize") and val(n).casefold()=="authorize" and rect(n)),None)
   if btn is not None:
    capture("fake-wallet-authorize");tap(btn);return
  if stage=="sign" and match(ns,"Sign message(s)",FAKE) is not None:
   btn=next((n for n in ns if n.attrib.get("package")==FAKE and n.attrib.get("resource-id","").endswith(":id/btn_authorize") and val(n).casefold()=="authorize" and rect(n)),None)
   if btn is not None:
    capture("fake-wallet-sign-message");tap(btn);return
  time.sleep(.5)
 raise AssertionError("Expected Fake Wallet "+stage+" prompt not observed")
def decode58(s):
 a="123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
 n=0
 for c in s:n=n*58+a.index(c)
 b=b"\0"*(len(s)-len(s.lstrip("1")))+n.to_bytes((n.bit_length()+7)//8,"big")
 if len(b)!=32:raise ValueError("Invalid public key")
 return b

try:
 active=[l.split()[0] for l in adb("devices").splitlines()[1:] if l.endswith("\tdevice")]
 assert len(active)==1 and active[0].startswith("emulator-"),"Require a disposable emulator only"
 serial=active[0]
 assert "Success" in adb("install",APK,timeout=120)
 # Official CLI catalog package, pinned to the previously reviewed CLI release.
 cmd("npm","exec","--yes","--package=solana-mobile@0.6.0","--","solana-mobile","device","install","fakewallet","--device",serial,timeout=240)
 assert ("package:"+FAKE) in sh("pm","list","packages",FAKE).splitlines()
 assert "Success" in sh("pm","clear",FAKE)
 # Never proceed if a second wallet handler is installed.
 handlers=sh("cmd","package","query-activities","--brief","-a","android.intent.action.VIEW","-d","solana-wallet://v1/associate/local")
 components=[l.strip() for l in handlers.splitlines() if "/" in l and l.strip().startswith("com.")]
 assert components and all(l.split("/")[0]==FAKE for l in components), "Unexpected wallet handler set"
 sh("cmd","connectivity","airplane-mode","enable")
 sh("svc","wifi","disable")
 sh("svc","data","disable")
 assert sh("settings","get","global","airplane_mode_on")=="1"
 sh("input","keyevent","82")
 sh("wm","size","1080x2340");sh("wm","density","420")
 sh("am","start","-W","-a","android.intent.action.VIEW","-d","midas-pocket-scan-qa://wallet-test",PKG,timeout=40)
 wait("Wallet QA — emulator only")
 passed("install_qa_build_and_fake_wallet")
 tap(wait("Connect Fake Wallet"))
 fake_approve("connect")
 wait("Connected test wallet")
 addr=val(seek("Connected address: ",False)).split("Connected address: ",1)[1]
 public=decode58(addr)
 capture("connected-test-wallet")
 passed("fake_wallet_connect")
 tap(seek("Sign fixed QA message"))
 fake_approve("sign")
 wait("Signed test payload returned")
 addr2=val(seek("Signed address: ",False)).split("Signed address: ",1)[1]
 assert addr2==addr,"Signing address differs"
 raw=base64.b64decode(val(seek("Signed payload: ",False)).split("Signed payload: ",1)[1],validate=True)
 assert len(raw)==len(MSG)+64 and raw[:-64]==MSG,"Signed message differs from fixed QA challenge"
 (OUT/"public-key.der").write_bytes(bytes.fromhex("302a300506032b6570032100")+public)
 (OUT/"message.bin").write_bytes(MSG)
 (OUT/"signature.bin").write_bytes(raw[-64:])
 cmd("openssl","pkeyutl","-verify","-pubin","-keyform","DER","-inkey",str(OUT/"public-key.der"),"-rawin","-in",str(OUT/"message.bin"),"-sigfile",str(OUT/"signature.bin"))
 capture("signed-message-returned")
 passed("independent_ed25519_verification")
 tap(seek("Disconnect test wallet"))
 wait("Disconnected test wallet")
 assert match(nodes(),"Connect Fake Wallet",PKG) is not None
 capture("disconnected")
 passed("fake_wallet_disconnect")
except Exception as e:
 RESULTS.append({"check":"wallet_runtime","status":"FAIL","detail":str(e)[:350]})
 print("FAIL",str(e),flush=True)
 # No screenshot of wallet seed/import screens. Capture errors only in our own app.
 try:
  if any(n.attrib.get("package")==PKG for n in nodes()):capture("qa-app-error")
 except Exception:pass
finally:
 summary={"checked_utc":datetime.now(timezone.utc).isoformat(),"mode":"isolated emulator and official Fake Wallet, fixed offline message","checks":RESULTS,
  "wallet_connect_verified":any(r["check"]=="fake_wallet_connect" and r["status"]=="PASS" for r in RESULTS),
  "wallet_signature_verified":any(r["check"]=="independent_ed25519_verification" and r["status"]=="PASS" for r in RESULTS),
  "real_wallet_used":False,"financial_transactions":0,"live_provider_calls":False,"production_apk_changed":False}
 (OUT/"WALLET_RUNTIME_TEST_SUMMARY.json").write_text(json.dumps(summary,indent=2)+"\n")
if len(RESULTS)!=4 or any(r["status"]!="PASS" for r in RESULTS):raise SystemExit(1)
