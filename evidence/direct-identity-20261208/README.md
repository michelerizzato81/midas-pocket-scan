# MIDAS Pocket Scan 0.1.2 — supplemental verified review

The separate signed 0.1.2 candidate fixes the laboratory app's public identity association without modifying the official wallet. The original submitted APK and its identity-warning disclosure remain unchanged at the [original release](https://github.com/michelerizzato81/midas-pocket-scan/releases/tag/device-review-2026-12-07).

## Direct wallet verification — 8 December 2026

A recorded isolated Android 15 emulator test completed **21/21 checks**: three direct HTTPS retrievals of the matching Digital Asset Links statement, native Android App Links verified, successful native identity verification in the official unmodified Fake Wallet, one disposable Devnet connection and one fixed nonfinancial message whose 64-byte Ed25519 signature was independently verified. No proxy or tunnel, transaction, real wallet, or market API was used in that session. See [the aggregate direct runtime report](DIRECT_MESSAGE_REVIEW_20261208.json).

A separate earlier test of the same exact APK completed authenticated public-mint inspection using the operator-controlled backend. See [integrated wallet/backend evidence](../original-dal-verifier-20261208/INTEGRATED_REVIEW.md). The [76-second supplemental evidence montage](../original-dal-verifier-20261208/demo/README.md) depicts that earlier session, not a continuous recording of the later direct test. Earlier camera/QR evidence is from a separately identified session. Physical Seeker and real-wallet validation are not claimed.

## Exact artifact and provenance

- Package: `it.midas.pocketscan.identityreview`, version 0.1.2, version code 2.
- Signed APK SHA-256: `9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260`.
- Certificate SHA-256: `0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb`.
- CI application source: [a0f6a2d](https://github.com/michelerizzato81/midas-pocket-scan/tree/a0f6a2d9b046c32de2037951755fbdf14efdb560).
- [Successful CI run](https://github.com/michelerizzato81/midas-pocket-scan/actions/runs/47919977009).
- [CI artifact and signed APK payload comparison](APK_PROVENANCE_20261209.json): locally retained CI archive matches GitHub's published artifact digest. All 1,376 decompressed non-signature APK entries match the signed review APK. This is not a fresh reproducible build.
- The public identity document is [here](https://square-dawn-518c.rzzmhl1.workers.dev/.well-known/assetlinks.json).

## Review

Use an isolated Android 15 emulator with the official disposable Fake Wallet in Devnet. Never use a real wallet, seed phrase or payment. Verify the APK with Android SDK `apksigner verify --print-certs` and compare the SHA-256 checksum. Launch the app, connect only the test wallet and verify the identity prompt before approving the fixed nonfinancial test message. The separate optional live inspection uses an independently authorized key in the documented loopback backend; no key is embedded in the application and no public data proxy is supplied. No real device, production-readiness or prize claim.

This document was prepared on 9 December from existing recorded tests and new integrity checks; no new wallet operation was performed.
