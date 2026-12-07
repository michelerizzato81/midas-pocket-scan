#!/usr/bin/env python3
"""Actual APK smoke test on a fresh isolated Android emulator.
QR camera input is a generated synthetic image, not a physical camera test.
Wallet connection/signature is disabled in this APK and is not claimed tested.
"""
import json, pathlib, re, subprocess, time, xml.etree.ElementTree as ET
from datetime import datetime, timezone

PKG = "it.midas.pocketscan"
APK = "qa-input/Pocket-Scan-staging.apk"
OUT = pathlib.Path("qa-evidence")
OUT.mkdir(exist_ok=True)
QR = "11111111111111111111111111111112"
MANUAL = "11111111111111111111111111111111"
RESULTS = []

def adb(*args, binary=False, timeout=35):
    cmd = ["adb", *args]
    p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"adb {args[0]} failed: {p.stderr.decode(errors='replace')[-300:]}")
    return p.stdout if binary else p.stdout.decode(errors="replace").strip()

def sh(*args, timeout=35):
    return adb("shell", *args, timeout=timeout)

def tree():
    last = None
    for _ in range(3):
        try:
            sh("uiautomator", "dump", "/sdcard/midas-qa.xml", timeout=20)
            raw = adb("exec-out", "cat", "/sdcard/midas-qa.xml", binary=True)
            return list(ET.fromstring(raw).iter("node"))
        except (RuntimeError, ET.ParseError, subprocess.TimeoutExpired) as e:
            last = e
            time.sleep(.5)
    raise RuntimeError(f"UI tree unavailable: {type(last).__name__}")

def visible(node):
    p = list(map(int,re.findall(r"\d+", node.attrib.get("bounds",""))))
    if len(p)!=4 or p[2]<=p[0] or p[3]<=p[1]:
        return None
    if p[0]>=WIDTH or p[1]>=HEIGHT or p[2]<=0 or p[3]<=0:
        return None
    return (max(0,p[0]),max(0,p[1]),min(WIDTH-1,p[2]),min(HEIGHT-1,p[3]))

def find(text, exact=False):
    for n in tree():
        values = [n.attrib.get(k,"") for k in ("text","content-desc")]
        if visible(n) and any((v==text if exact else text in v) for v in values):
            return n
    return None

def wait(text, seconds=25, exact=False):
    deadline = time.monotonic()+seconds
    while time.monotonic()<deadline:
        n=find(text,exact)
        if n is not None:return n
        time.sleep(.5)
    raise AssertionError(f"Expected visible UI text not found: {text}")

def tap_node(n):
    x1,y1,x2,y2 = visible(n)
    sh("input","tap",str((x1+x2)//2),str((y1+y2)//2))
    time.sleep(.5)

def scroll(down=True):
    a,b = (int(HEIGHT*.80),int(HEIGHT*.27)) if down else (int(HEIGHT*.29),int(HEIGHT*.82))
    sh("input","swipe",str(WIDTH//2),str(a),str(WIDTH//2),str(b),"420")
    time.sleep(.45)

def seek(text, exact=False, pages=8, down=True):
    for i in range(pages+1):
        n=find(text,exact)
        if n is not None:return n
        if i<pages:scroll(down)
    raise AssertionError(f"UI text not found after scrolling: {text}")

def capture(name):
    (OUT/(name+".png")).write_bytes(adb("exec-out","screencap","-p",binary=True))
    try:
        sh("uiautomator","dump","/sdcard/midas-qa.xml",timeout=20)
        (OUT/(name+".xml")).write_bytes(adb("exec-out","cat","/sdcard/midas-qa.xml",binary=True))
    except Exception:
        pass

def launch(clear=False):
    sh("am","force-stop",PKG)
    if clear:
        assert "Success" in sh("pm","clear",PKG)
    result=sh("am","start","-W","-n",ACTIVITY,timeout=45)
    if "Error" in result or "Exception" in result:
        raise RuntimeError("Activity launch failed")
    wait("Inspect before you act.",45)

def input_text(s):
    n=seek("Public Solana address",True)
    # A TextInput can share its label with the card heading. Select the editable node.
    edits=[n for n in tree() if n.attrib.get("class")=="android.widget.EditText" and visible(n)]
    if not edits:raise AssertionError("Editable address field absent")
    tap_node(edits[0])
    sh("input","text",s)
    time.sleep(.5)
    # Back dismisses the software keyboard; verify the app remains in the foreground.
    ime=sh("dumpsys","input_method")
    if "mInputShown=true" in ime or "isInputViewShown=true" in ime:
        sh("input","keyevent","4")
    tap_node(seek("Validate format",True))
    time.sleep(.5)

def record(name, fn):
    try:
        fn()
        capture(name)
        RESULTS.append({"check":name,"status":"PASS"})
        print("PASS",name,flush=True)
    except Exception as e:
        RESULTS.append({"check":name,"status":"FAIL","detail":str(e)[:350]})
        print("FAIL",name,str(e),flush=True)
        try:capture(name+"-failed")
        except Exception:pass

def launch_test():
    launch(clear=True)
    seek("Offline demonstration")
    assert find("Wallet runtime validation pending.") is None

def invalid_address():
    launch(clear=True)
    input_text("INVALID0")
    seek("Invalid public address format.")

def valid_address():
    launch(clear=True)
    input_text(MANUAL)
    seek("Valid address format. Live mint and market checks are disabled")

def camera_permission_denied():
    launch(clear=True)
    tap_node(seek("Scan public-address QR",True))
    tap_node(wait("Don't allow",20,True))
    seek("Camera permission denied.")

def qr_scan():
    launch(clear=True)
    # Grant on the emulator only, then exercise the actual camera/ML barcode path.
    sh("pm","grant",PKG,"android.permission.CAMERA")
    tap_node(seek("Scan public-address QR",True))
    wait("Valid address format. Live mint and market checks are disabled",45)
    nodes=tree()
    assert any(n.attrib.get("class")=="android.widget.EditText" and n.attrib.get("text")==QR for n in nodes), "Scanner did not populate exact synthetic QR payload"
    assert not any(n.attrib.get("text")=="Close camera" for n in nodes), "Scanner did not close after reading"

def demo_case(label, expected, extra=None):
    launch(clear=True)
    tap_node(seek(label,True))
    seek("SYNTHETIC EVIDENCE")
    seek(expected)
    if extra:seek(extra)

def disabled_wallet():
    launch(clear=True)
    tap_node(seek("Mobile Wallet Adapter — test staging",True))
    wait("Connection test staging")
    wait("Wallet runtime validation pending.")
    assert find("Connect test wallet (devnet)",True) is None

def summary():
    d={"source_apk_sha256":"d0dc00f5624e361af84e749af8e07ea075e6f8e346542d953a590c1839df9f74",
       "checked_utc":datetime.now(timezone.utc).isoformat(),
       "environment":"Disposable Android emulator; synthetic QR camera image; app network disabled",
       "checks":RESULTS,
       "wallet_connect_sign_verified":False,"physical_camera_verified":False,
       "live_coingecko_verified":False,"live_solana_verified":False}
    (OUT/"ANDROID_RUNTIME_TEST_SUMMARY.json").write_text(json.dumps(d,indent=2)+"\n")

try:
    devices=adb("devices").splitlines()[1:]
    active=[l.split()[0] for l in devices if l.endswith("\tdevice")]
    assert len(active)==1 and active[0].startswith("emulator-"), "Require exactly one disposable emulator"
    sh("input","keyevent","82")
    sh("wm","size","1080x2340")
    sh("wm","density","420")
    WIDTH,HEIGHT=1080,2340
    sh("cmd","connectivity","airplane-mode","enable")
    sh("svc","wifi","disable")
    sh("svc","data","disable")
    assert sh("settings","get","global","airplane_mode_on")=="1"
    adb("logcat","-c")
    install=adb("install",APK,timeout=120)
    assert "Success" in install, install
    RESULTS.append({"check":"install_signed_apk","status":"PASS"})
    (OUT/"android-version.txt").write_text(sh("getprop","ro.build.version.release")+"\nAPI "+sh("getprop","ro.build.version.sdk")+"\n")
    ACTIVITY=sh("cmd","package","resolve-activity","--brief","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER",PKG).splitlines()[-1].strip()
    assert ACTIVITY.startswith(PKG+"/"), ACTIVITY
    record("launch",launch_test)
    record("invalid_address",invalid_address)
    record("valid_address",valid_address)
    record("camera_permission_denied",camera_permission_denied)
    record("synthetic_qr_camera_decode",qr_scan)
    for name,label,expected,extra in [
        ("authorities","Authorities present","Mint authority: present","Freeze authority: present"),
        ("revoked","Authorities revoked","Mint authority: revoked","Freeze authority: revoked"),
        ("stale","Stale quote","Price EUR: unavailable","Quote status: stale."),
        ("missing","Missing quote","Price EUR: unavailable","Quote status: missing."),
        ("unsupported","Unsupported program","Account: unsupported program","Quote status: not_applicable.")
    ]:
        record("demo_"+name,lambda label=label,expected=expected,extra=extra:demo_case(label,expected,extra))
    record("wallet_disabled_boundary",disabled_wallet)
except Exception as e:
    RESULTS.append({"check":"environment_or_install","status":"FAIL","detail":str(e)[:350]})
    print("FAIL",str(e),flush=True)
finally:
    try:(OUT/"crash-log.txt").write_text(adb("logcat","-d","-b","crash"))
    except Exception:pass
    summary()
if not RESULTS or any(r["status"]!="PASS" for r in RESULTS):
    raise SystemExit(1)
