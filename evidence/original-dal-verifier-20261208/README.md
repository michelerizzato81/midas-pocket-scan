# Independent original DAL verifier — 8 December 2026

This supplemental diagnostic branch is based on the separate Pocket Scan identity-review 0.1.2 candidate at commit `a0f6a2d9b046c32de2037951755fbdf14efdb560`. It does not replace the submitted release or its public APK.

## Observed result

On a disposable Android 15 Google Play emulator, the installed target APK hash and signing certificate matched the pinned 0.1.2 candidate. The diagnostic APK ran the original, unmodified five Java classes of Solana Digital Asset Links v1.0.4 against the actual Android PackageManager and the public HTTPS identity endpoint.

- Three independent direct verification calls returned true (1149, 39, 43 ms).
- A different installed package was rejected.
- An insecure HTTP identity URI was rejected.
- The diagnostic process reported DIRECT networking. A separate experimental fixed-domain TLS tunnel preflight received HTTP 403 before guest proxy verification; no positive proxy result is claimed.
- The diagnostic APK was removed, guest network disabled, disposable test state cleared, and emulator stopped.

This is evidence of the original library validating the exact installed package, certificate and live HTTPS statement, not an official Fake Wallet authorization result. The diagnostic APK explicitly declares package visibility for the target; the wallet's caller context is different. No real wallet, approval, signature request or transaction was used. No physical Seeker test or Android system App Links success is claimed.

## Reproduction outline

1. Check out the upstream repository at [v1.0.4 commit 0b72f0a48798a464c331208eefea471141ed3214](https://github.com/solana-mobile/digital-asset-links-android/tree/0b72f0a48798a464c331208eefea471141ed3214). Use the five unmodified Java source files listed with SHA-256 digests in BUILD_REPORT.json. The tested upstream main Git objects had identical bytes.
2. Build the diagnostic source and manifest in `diagnostics/original-dal-verifier/`, using JDK 17, Android SDK platform 36, Build Tools 35.0.0, and AndroidX annotation-jvm 1.11.0. The local build compiled Java 8 bytecode with javac against android.jar and the annotation jar, converted classes with d8 (--min-api 28), packaged the manifest with aapt, inserted classes.dex, aligned with zipalign, and signed with a disposable diagnostic key. Verify the resulting APK with apksigner. The published build digest identifies the tested binary, not a promise of bit-for-bit reproducible signing.
3. Use a disposable Android 15 emulator with no personal accounts. Verify the exact experimental Pocket Scan APK hash and certificate against this branch's prior build evidence. Install it and the diagnostic APK, using standard ADB authentication. Do not install either in a real wallet environment.
4. With normal network access and no proxy, run `adb -s <dedicated-emulator-serial> shell am instrument -w -r it.midas.daldiagnostic/.Probe`. Inspect the MIDAS_DAL_REPORT line, including all positive trials and both negative controls.
5. Uninstall only the diagnostic app and clear the disposable laboratory state.

The official verifier's TLS, MIME, timeout, statement and signature checks are unchanged. No fake positive result or trust-state override is implemented.
