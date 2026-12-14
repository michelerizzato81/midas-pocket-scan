# Pocket Scan 0.1.2 — current contest reviewer quick start

**Use the 0.1.2 review APK linked in the updated submission.** The 7 December APK, video and REVIEW_GUIDE.md describe the original build and are retained as historical evidence. They are not the installation instructions for 0.1.2.

**Market data credit:** [Data provided by CoinGecko](https://www.coingecko.com/en/api). The pinned 0.1.2 APK displays a textual CoinGecko credit alongside the indicative quote. This linked credit is provided here for reviewer convenience; the APK and its recorded runtime evidence are unchanged.

- [Download current APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/identity-review-2026-12-09/Pocket-Scan-identity-review-012.apk) · [release and checksum](https://github.com/michelerizzato81/midas-pocket-scan/releases/tag/identity-review-2026-12-09)
- [93-second demonstration](https://x.com/michelerizzato_/status/2130574843397497311)
- [Exact review source tag](https://github.com/michelerizzato81/midas-pocket-scan/tree/identity-review-2026-12-09) · [direct runtime report](https://github.com/michelerizzato81/midas-pocket-scan/blob/72241630f2e8e6081e158ba8efdf5c9e60c00c5e/evidence/direct-identity-20261208/DIRECT_MESSAGE_REVIEW_20261208.json)

## 1. Verify and install

**[Browser APK integrity check — no Python installation required](https://michelerizzato81.github.io/midas-reviewer/pocket-apk-preflight.html).** Download the pinned file and select it locally; size and SHA-256 are checked in the browser, without upload or network access. The exact APK, wrong-size and equal-size wrong-hash files passed their expected browser outcomes at desktop and mobile-emulated widths. The explicit clear-selection control also passed. See [APK_BROWSER_AUDIT.json](APK_BROWSER_AUDIT.json). On memory-constrained devices, use the Python helper below. This check does not replace Android signer, identity or runtime verification.


Use a fresh isolated Android 15 (API 35) emulator, preferably a Google Play image as in the direct wallet test. No personal accounts, wallets or funds. Install the official disposable Fake Wallet from the [upstream Mobile Wallet Adapter releases](https://github.com/solana-mobile/mobile-wallet-adapter/releases) using its documented procedure. The reviewed lab used a pinned upstream Fake Wallet; the exact previously recorded asset is fakewallet-v1-release.apk (SHA-256 550055426683c88aac246bef442bc8a37fe4986dca0b1ef475337dd7be6746e9). A different version or physical device is not covered by the recorded runtime evidence.

From a terminal, clone the main documentation repository:

```sh
git clone https://github.com/michelerizzato81/midas-pocket-scan.git
cd midas-pocket-scan
python3 reviewer/review_012_preflight.py --apk /path/to/Pocket-Scan-identity-review-012.apk
apksigner verify --print-certs /path/to/Pocket-Scan-identity-review-012.apk
```

The Python helper checks the exact 163,780,304-byte APK and SHA-256. Expected digest:

`9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260`

Expected signer SHA-256 (case and colons may differ):

`0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb`

Android package: it.midas.pocketscan.identityreview; version 0.1.2, version code 2. Use Android SDK build-tools for apksigner. Do not proceed if file or signer checks fail.

Select only the isolated test device from adb devices. Substitute its serial for TEST_SERIAL and the actual paths:

```sh
adb devices
adb -s TEST_SERIAL install /path/to/Pocket-Scan-identity-review-012.apk
adb -s TEST_SERIAL shell pm get-app-links it.midas.pocketscan.identityreview
```

With a working direct network, Android should verify the declared domain. The public [Digital Asset Links document](https://square-dawn-518c.rzzmhl1.workers.dev/.well-known/assetlinks.json) contains the matching package, signer and relation. If verification is pending, allow the normal Android verification process; do not override app-link state or ignore wallet identity warnings. The observed domain state was verified in the 8 December direct test, not guaranteed on every new device.

## 2. Wallet review — no API key or backend required

Keep normal HTTPS connectivity enabled. No identity tunnel, proxy or ADB reverse is required for the direct wallet test. Open the app and choose **Mobile Wallet Adapter — test staging**. On a device model that requires manual opt-in, acknowledge the isolated test-wallet condition only if true; this branch is not runtime-validated on a physical device.

1. Choose **Connect Fake Wallet** and select only the official disposable Fake Wallet in Devnet. Check the expected application name, identity URI and successful identity verification. Stop if the identity prompt fails or the wallet is not the expected test wallet.
2. Check the returned disposable public test address and the fixed message: MIDAS Pocket Scan laboratory test only. No transaction, payment, account login or authorization.
3. Choose **Sign fixed test message** and approve only that one nonfinancial message in the test wallet.
4. Copy the returned disposable public signature record to a local JSON file if you want to verify it. Use the existing independent helper:

```sh
node reviewer/verify-review-signature.mjs --self-test
node reviewer/verify-review-signature.mjs /path/to/private-test-evidence.json
```

Expected booleans: fixed_nonfinancial_message true, signature_valid true, signature_bytes 64. The app itself reports returned evidence pending independent verification. Disconnect after the test. The app cannot guarantee which wallet the OS chooser opens; never select a real wallet or enter a seed phrase.

Recorded direct result: 21/21 checks, including three direct HTTPS reads, Android App Links verified, native wallet identity success and the independently verified fixed signature. No new runtime or wallet test is performed by this guide.

## 3. Optional live public-mint inspection

This is a **separate** read-only path. It requires your own independently authorized CoinGecko key and the private bounded backend from the exact source tag, not the participant's key. If you have no authorized key, use the app's offline scenarios and the public evidence instead.

In a separate checkout and terminal:

```sh
git clone --depth 1 --branch identity-review-2026-12-09 https://github.com/michelerizzato81/midas-pocket-scan.git pocket-scan-012-source
cd pocket-scan-012-source/backend
python3 -m unittest -v test_pocket_backend.py
python3 pocket_backend.py --authorized-key-file /path/to/private-key --state-dir /path/to/private-state --confirm-authorized
```

Use a mode-0600 private key file outside the repository. Do not expose credentials or the backend to the Internet. Retain the approved gateway/ledger limits and cutoff; do not create parallel ledgers to evade them. From another terminal, with the same isolated emulator selected:

```sh
adb -s TEST_SERIAL reverse tcp:8769 tcp:8769
```

In the app, choose **Use canonical USDC example**, then **Inspect selected public mint**. The app can show a finalized Solana slot, classic SPL mint and freeze authority information, and a timestamped exact-mint EUR quote. Missing or stale information remains unavailable. CoinGecko data is indicative, not a safety guarantee or an executable price. The earlier authenticated backend test used the identical 0.1.2 APK in a separate session.

After testing, remove only the mapping created for this review:

```sh
adb -s TEST_SERIAL reverse --remove tcp:8769
```

Stop the private backend and dispose of the isolated emulator/test state. No purchase, transfer or real-wallet test is needed.

## 4. What the evidence establishes

The public release file was downloaded and matched its hash and the retained CI payload. The direct wallet test and the earlier backend and QR tests are separate, recorded sessions. The updated video is an edited montage with a labeled report-based summary, not a continuous screen recording. Physical Seeker compatibility and real-wallet use remain untested. This guide is not a production or eligibility claim.
