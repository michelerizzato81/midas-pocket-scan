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

class LaunchBlocked(RuntimeError):
    """The UI is blocked; dependent feature checks must not be reported as failures."""

class EnvironmentBlocked(RuntimeError):
    """The operating system did not reach a usable state."""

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
            sh("rm", "-f", "/sdcard/midas-qa.xml")
            sh("uiautomator", "dump", "/sdcard/midas-qa.xml", timeout=20)
            raw = adb("exec-out", "cat", "/sdcard/midas-qa.xml", binary=True)
            result=list(ET.fromstring(raw).iter("node"))
            if not result:raise RuntimeError("Empty UI tree")
            return result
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
    # The edge-to-edge app hierarchy can include regions underneath system bars.
    # Reject clipped nodes instead of tapping Home or the system navigation bar.
    top=int(HEIGHT*.045); bottom=int(HEIGHT*.90)
    bounds=(max(0,p[0]),max(top,p[1]),min(WIDTH-1,p[2]),min(bottom,p[3]))
    if bounds[2]-bounds[0]<16 or bounds[3]-bounds[1]<40:
        return None
    if node.attrib.get("clickable")=="true" and bounds[3]-bounds[1]<.65*(p[3]-p[1]):
        return None
    return bounds

def assert_no_anr(nodes):
    for n in nodes:
        title=n.attrib.get("text","")
        if n.attrib.get("package")=="android" and (
            n.attrib.get("resource-id")=="android:id/alertTitle"
            and ("isn't responding" in title.casefold() or "keeps stopping" in title.casefold())
        ):
            raise EnvironmentBlocked("Android system dialog: "+title)

def find(text, exact=False):
    nodes=tree()
    assert_no_anr(nodes)
    for n in nodes:
        values = [n.attrib.get(k,"") for k in ("text","content-desc")]
        if n.attrib.get("package")==PKG and visible(n) and any((v==text if exact else text in v) for v in values):
            return n
    return None

def wait_permission_denial():
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        ns=tree()
        assert_no_anr(ns)
        controllers={"com.android.permissioncontroller","com.google.android.permissioncontroller","android"}
        for n in ns:
            if n.attrib.get("package") in controllers and n.attrib.get("resource-id","").endswith(":id/permission_deny_button") and visible(n):
                return n
        time.sleep(.5)
    raise AssertionError("Expected Android camera permission dialog did not appear")

def environment_ready():
    deadline=time.monotonic()+120
    last="boot incomplete"
    while time.monotonic()<deadline:
        try:
            if sh("getprop","sys.boot_completed")!="1":
                time.sleep(2);continue
            sh("pm","path","android")
            assert_no_anr(tree())
            return
        except EnvironmentBlocked:
            raise
        except Exception as e:
            last=str(e)[:250]
            time.sleep(2)
    raise EnvironmentBlocked("Android readiness failed: "+last)

def diagnostics():
    # Keep only evidence from the disposable emulator; no app or provider credentials.
    for name,args in [
        ("window-focus.txt",("shell","dumpsys","window","windows")),
        ("activity-state.txt",("shell","dumpsys","activity","activities")),
        ("startup-logcat.txt",("logcat","-d","-t","3000")),
        ("crash-log.txt",("logcat","-d","-b","crash"))]:
        try:
            result=adb(*args,timeout=30)
            if name=="startup-logcat.txt":
                result="\n".join(l for l in result.splitlines() if any(t in l.lower() for t in ("pocketscan","reactnative","expo","androidruntime","anr","launcher","fatal exception")))
            (OUT/name).write_text(result[-120000:]+"\n")
        except Exception:pass

def wait(text, seconds=25, exact=False):
    deadline = time.monotonic()+seconds
    while time.monotonic()<deadline:
        n=find(text,exact)
        if n is not None:return n
        time.sleep(.5)
    raise AssertionError(f"Expected visible UI text not found: {text}")

def tap_node(n):
    bounds=visible(n)
    if not bounds:raise AssertionError("Target clipped by system navigation region")
    x1,y1,x2,y2 = bounds
    sh("input","tap",str((x1+x2)//2),str((y1+y2)//2))
    time.sleep(.7)

def assert_app_foreground():
    ns=tree()
    assert_no_anr(ns)
    if not any(n.attrib.get("package")==PKG for n in ns):
        raise AssertionError("Application lost foreground during UI automation")

def scroll(down=True):
    assert_app_foreground()
    a,b = (int(HEIGHT*.75),int(HEIGHT*.30)) if down else (int(HEIGHT*.30),int(HEIGHT*.75))
    # Keep the gesture inside the scrollable app, outside the camera surface
    # and away from the top/bottom Android system gesture regions.
    x=int(WIDTH*.045)
    sh("input","swipe",str(x),str(a),str(x),str(b),"500")
    time.sleep(.6)
    assert_app_foreground()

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
    (OUT/"last-launch.txt").write_text(result+"\n")
    if "Error" in result or "Exception" in result or "Status: ok" not in result:
        diagnostics()
        raise LaunchBlocked("Activity launch failed: "+result[:250])
    try:
        wait("Inspect before you act.",70)
    except Exception as e:
        diagnostics()
        raise LaunchBlocked("Application home not reached: "+str(e)[:250]) from e

def input_text(s):
    n=seek("Public Solana address",True)
    # A TextInput can share its label with the card heading. Select the editable node.
    edits=[n for n in tree() if n.attrib.get("package")==PKG and n.attrib.get("class")=="android.widget.EditText" and visible(n)]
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
        return True
    except Exception as e:
        RESULTS.append({"check":name,"status":"BLOCKED" if isinstance(e,(LaunchBlocked,EnvironmentBlocked)) else "FAIL","detail":str(e)[:350]})
        print(RESULTS[-1]["status"],name,str(e),flush=True)
        try:capture(name+"-failed")
        except Exception:pass
        diagnostics()
        if isinstance(e,(LaunchBlocked,EnvironmentBlocked)):raise
        return False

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
    tap_node(wait_permission_denial())
    seek("Camera permission denied.")

def qr_scan():
    launch(clear=True)
    # Grant on the emulator only, then exercise the actual camera/ML barcode path.
    sh("pm","grant",PKG,"android.permission.CAMERA")
    tap_node(seek("Scan public-address QR",True))
    # Look for the actual decoded payload, not a status label that might
    # initially be offscreen below the expanded camera preview.
    deadline=time.monotonic()+70
    while time.monotonic()<deadline:
        ns=tree()
        assert_no_anr(ns)
        if any(n.attrib.get("package")==PKG and n.attrib.get("class")=="android.widget.EditText" and n.attrib.get("text")==QR for n in ns):
            break
        # The input may be offscreen after scrolling down to the preview.
        if any(n.attrib.get("package")==PKG and "Valid address format. Live mint and market checks are disabled" in n.attrib.get("text","") for n in ns):
            break
        # Bring the full preview into view once; don't continuously move it.
        if not getattr(qr_scan,"preview_revealed",False):
            capture("qr-preview-initial")
            scroll(True)
            qr_scan.preview_revealed=True
            capture("qr-preview-revealed")
        time.sleep(1)
    else:
        raise AssertionError("Camera did not report the expected synthetic QR within 70 seconds")
    seek("Valid address format. Live mint and market checks are disabled",down=False)
    seek("Public Solana address",True,down=False)
    nodes=tree()
    assert any(n.attrib.get("package")==PKG and n.attrib.get("class")=="android.widget.EditText" and n.attrib.get("text")==QR for n in nodes), "Scanner did not populate exact synthetic QR payload"
    assert not any(n.attrib.get("text")=="Close camera" for n in nodes), "Scanner did not close after reading"

def demo_case(label, expected, extra=None):
    launch(clear=True)
    tap_node(seek(label,True))
    assert_app_foreground()
    seek("SYNTHETIC EVIDENCE")
    seek(expected)
    if extra:seek(extra)

def disabled_wallet():
    launch(clear=True)
    tap_node(seek("Mobile Wallet Adapter — test staging",True))
    assert_app_foreground()
    wait("Connection test staging")
    wait("Wallet runtime validation pending.")
    assert find("Connect test wallet (devnet)",True) is None

def summary():
    d={"source_apk_sha256":"d0dc00f5624e361af84e749af8e07ea075e6f8e346542d953a590c1839df9f74",
       "checked_utc":datetime.now(timezone.utc).isoformat(),
       "environment":"Disposable Android 14 AOSP emulator; synthetic QR camera image; app network disabled",
       "checks":RESULTS,
       "wallet_connect_sign_verified":False,"physical_camera_verified":False,
       "live_coingecko_verified":False,"live_solana_verified":False}
    (OUT/"ANDROID_RUNTIME_TEST_SUMMARY.json").write_text(json.dumps(d,indent=2)+"\n")

try:
    devices=adb("devices").splitlines()[1:]
    active=[l.split()[0] for l in devices if l.endswith("\tdevice")]
    assert len(active)==1 and active[0].startswith("emulator-"), "Require exactly one disposable emulator"
    sh("input","keyevent","82")
    # Retain the AVD's native display configuration. Avoid restarting the launcher.
    sizes=re.findall(r"(\d+)x(\d+)",sh("wm","size"))
    if not sizes:raise EnvironmentBlocked("Display dimensions unavailable")
    WIDTH,HEIGHT=map(int,sizes[-1])
    environment_ready()
    RESULTS.append({"check":"environment_ready","status":"PASS"})
    sh("cmd","connectivity","airplane-mode","enable")
    sh("svc","wifi","disable")
    sh("svc","data","disable")
    assert sh("settings","get","global","airplane_mode_on")=="1"
    environment_ready()
    adb("logcat","-c")
    install=adb("install",APK,timeout=120)
    assert "Success" in install, install
    RESULTS.append({"check":"install_signed_apk","status":"PASS"})
    (OUT/"android-version.txt").write_text(sh("getprop","ro.build.version.release")+"\nAPI "+sh("getprop","ro.build.version.sdk")+"\n")
    ACTIVITY=sh("cmd","package","resolve-activity","--brief","-a","android.intent.action.MAIN","-c","android.intent.category.LAUNCHER",PKG).splitlines()[-1].strip()
    assert ACTIVITY.startswith(PKG+"/"), ACTIVITY
    if not record("launch",launch_test):
        raise LaunchBlocked("Initial launch check failed")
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
    blocked=isinstance(e,(LaunchBlocked,EnvironmentBlocked))
    RESULTS.append({"check":"environment_or_prerequisite","status":"BLOCKED" if blocked else "FAIL","detail":str(e)[:350]})
    print(RESULTS[-1]["status"],str(e),flush=True)
    try:capture("prerequisite-blocked")
    except Exception:pass
finally:
    all_checks=["environment_ready","install_signed_apk","launch","invalid_address","valid_address","camera_permission_denied","synthetic_qr_camera_decode","demo_authorities","demo_revoked","demo_stale","demo_missing","demo_unsupported","wallet_disabled_boundary"]
    tested={r["check"] for r in RESULTS}
    for name in all_checks:
        if name not in tested:RESULTS.append({"check":name,"status":"NOT_RUN","detail":"Prerequisite not met"})
    diagnostics()
    summary()
if not RESULTS or any(r["status"]!="PASS" for r in RESULTS):
    raise SystemExit(1)
