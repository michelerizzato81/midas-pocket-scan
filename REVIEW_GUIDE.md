# Pocket Scan — reviewer guide

**Submitted review build, 7 December 2026.** This guide concerns the exact APK already linked in the contest entry; it does not replace that APK or claim a new native test.

- [Download tested Android APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/Pocket-Scan-device-review.apk).
- [67-second demonstration on X](https://x.com/michelerizzato_/status/2130000445972095382).
- [Exact tested source](https://github.com/michelerizzato81/midas-pocket-scan/tree/device-review-2026-12-07).
- [Android runtime report](evidence/ANDROID_DEVICE_REVIEW_RUNTIME.json).

## 1. Check the download

Clone this repository. Python 3.10+ and Node 24 are sufficient for the reviewer helpers; compiling the APK again is not necessary.

```sh
python3 reviewer/review_preflight.py --apk /path/to/Pocket-Scan-device-review.apk
python3 -m unittest discover -s reviewer -v
node reviewer/verify-review-signature.mjs --self-test
```

The preflight checks the exact 163,675,121-byte reviewed APK and its SHA-256. It does not replace Android's normal APK signature verification. With Android SDK build-tools available, additionally run apksigner verify --print-certs on the APK.

## 2. Use an isolated Android test environment

Install the official Solana Mobile Fake Wallet from the [upstream releases](https://github.com/solana-mobile/mobile-wallet-adapter/releases) or follow [Solana Mobile documentation](https://docs.solanamobile.com/). The laboratory used fakewallet-v1-release.apk (SHA-256 550055426683c88aac246bef442bc8a37fe4986dca0b1ef475337dd7be6746e9). Exact upstream asset availability should be checked independently; a different version is not covered by the recorded runtime evidence.

Only use a disposable emulator or isolated test profile with no real wallet or funds. Use Android Studio or ADB to select the intended test device. Replace YOUR_TEST_DEVICE with its actual serial; do not run the installation on a personal device inadvertently.

```sh
adb devices
adb -s YOUR_TEST_DEVICE install /path/to/Pocket-Scan-device-review.apk
```

The exact submitted APK passed Android 15 emulator testing. Physical Seeker and non-emulator opt-in were not tested.

## 3. Test the separate wallet flow

In Pocket Scan open **Mobile Wallet Adapter — test staging**. On non-emulator Android models, the controls require explicit isolated-test-wallet acknowledgement. Choose only the official disposable Fake Wallet in Devnet. Select Connect Fake Wallet and then Sign fixed test message, only after reviewing the fixed message. Do not select real wallets or authorize payments. The application cannot independently guarantee which wallet the chooser launches.

The fixed message is:

> MIDAS Pocket Scan laboratory test only. No transaction, payment, account login or authorization.

The returned test record contains a public address, fixed message, and signature payload. If desired, copy that disposable test JSON into a private local file and verify independently:

```sh
node reviewer/verify-review-signature.mjs /path/to/private-test-evidence.json
```

The helper checks the exact message and independently verifies Ed25519 against the returned public key. It prints only verification booleans and signature length. Never paste seed phrases or private keys. Do not treat successful message verification as app identity verification. Disconnect after the test.

**Important:** the offline Fake Wallet run displayed Verification failed for app identity. This is disclosed in the demo and evidence. The expected visible identity fields were checked separately, and the fixed message signature was independently verified. Do not disregard identity warnings with real wallets.

## 4. Test live market evidence

In a terminal on the review computer, start the private bounded backend using your independently authorized key. Keep the key in an operator-owned file with mode 0600 outside this repository; do not place a key in the APK or shell command line.

```sh
cd backend
python3 -m unittest -v test_pocket_backend.py
python3 pocket_backend.py --authorized-key-file /path/to/private-key --state-dir /path/to/private-state --confirm-authorized
```

In a separate terminal, from the repository root:

```sh
python3 reviewer/review_preflight.py --apk /path/to/Pocket-Scan-device-review.apk --backend-health
adb -s YOUR_TEST_DEVICE reverse tcp:8769 tcp:8769
```

The optional health probe is loopback-only and consumes no CoinGecko call. It checks service readiness, not market availability. Choose Use canonical USDC example, then Inspect selected public mint. The reviewed flow displays validated finalized slot, mint authority fields and fresh exact-mint EUR evidence if available. If the provider is unavailable, no quote is fabricated. Data by CoinGecko API.

After testing:

```sh
adb -s YOUR_TEST_DEVICE reverse --remove tcp:8769
```

Stop the bounded backend and clear the disposable test environment. Do not expose the backend directly to the Internet. This is a local review procedure, not a publicly hosted market-data proxy.

## 5. Verified results and remaining identity work

Nine reviewer preflight tests and four independent signature self-tests passed. The previously captured disposable signature of the exact submitted APK was reverified (64 bytes, valid), and the APK checksum was rechecked. Only aggregate verification results are published.

The identity preflight separately checked the actual signer of the submitted APK and its declared identity URI. Its certificate is an Android Debug certificate. The public github.com Digital Asset Links endpoint did not contain a matching package/certificate statement; the account's GitHub Pages root assetlinks endpoint returned 404. See [identity preflight](evidence/POCKET_IDENTITY_PREFLIGHT_20261207.json).

Under the [official MWA specification](https://github.com/solana-mobile/mobile-wallet-adapter/blob/main/spec/spec.md#dapp-identity-verification), a native application identity needs a matching package and signing certificate statement hosted on a domain controlled by the developer. The offline lab also had network disabled. The preflight does not isolate a single cause of the native wallet warning.

A proper identity upgrade requires a stable, private release signing key, a controlled HTTPS identity domain, correct Digital Asset Links and an isolated fresh wallet runtime test with the verification outcome recorded. Do not associate a debug signer, bypass wallet warnings, or claim that identity verification passed. No signing key, domain configuration, submitted APK or contest entry was changed by this reviewer kit.
