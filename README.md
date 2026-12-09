# MIDAS Pocket Scan — verified review prerelease

A native Android Solana public-mint evidence inspector built from the official Solana Mobile Expo wallet template during the Long Tail hackathon. Scan a bare public-address QR or enter an address, validate its format, then explicitly request token evidence. No trade or financial recommendation. Never enter private keys or seed phrases.

## 0.1.2 — supplemental direct identity review (9 December 2026)

**[Verify the pinned APK in your browser](https://michelerizzato81.github.io/midas-reviewer/pocket-apk-preflight.html)** — local size/SHA-256 check; no file upload, backend or wallet. Desktop and mobile-emulated browser audit: [report](APK_BROWSER_AUDIT.json). Android signature and runtime checks remain separate.

**[Start here: current 0.1.2 reviewer quick start](REVIEW_012.md).** Use this guide for the updated contest APK. It separates the direct wallet test (no CoinGecko key or backend required) from the optional authorized mint-inspection path. The earlier REVIEW_GUIDE.md and 7 December APK are historical evidence.

**New separate review APK:** [download the 0.1.2 prerelease](https://github.com/michelerizzato81/midas-pocket-scan/releases/tag/identity-review-2026-12-09) · [APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/identity-review-2026-12-09/Pocket-Scan-identity-review-012.apk) · [SHA-256 manifest](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/identity-review-2026-12-09/SHA256SUMS.txt).

The exact signed 0.1.2 candidate passed 21/21 recorded checks on 8 December in an isolated Android 15 emulator: direct HTTPS 3/3, native Android App Links, successful native identity verification in the official unmodified Fake Wallet, one disposable Devnet connection and one fixed nonfinancial Ed25519 message (64 bytes, independently verified). No proxy/tunnel, real wallet, transaction or market API was used in that session. An earlier separate session of the same APK tested authenticated backend public-mint inspection.

- [Direct runtime evidence and reviewer instructions](https://github.com/michelerizzato81/midas-pocket-scan/blob/72241630f2e8e6081e158ba8efdf5c9e60c00c5e/evidence/direct-identity-20261208/README.md)
- [CI artifact provenance](https://github.com/michelerizzato81/midas-pocket-scan/blob/72241630f2e8e6081e158ba8efdf5c9e60c00c5e/evidence/direct-identity-20261208/APK_PROVENANCE_20261209.json)
- **[Updated 93-second 0.1.2 demonstration on X](https://x.com/michelerizzato_/status/2130574843397497311)**. Actual earlier emulator captures of the exact 0.1.2 APK, with a separately labeled report-based summary of the later direct 21/21 retest. Edited montage, not continuous screen recording. Historical quote and disposable signature payload redacted. Local video decoded all 2,232 frames at 1920 × 1080; duration 93 s.
- [76-second supplemental evidence montage and its scope](https://github.com/michelerizzato81/midas-pocket-scan/tree/72241630f2e8e6081e158ba8efdf5c9e60c00c5e/evidence/original-dal-verifier-20261208/demo). It depicts the earlier identified wallet/backend session, not a continuous recording of the later direct test.

On 9 December the public APK and checksum were downloaded without authentication; all 163,780,304 bytes matched SHA-256 `9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260`. The retained CI artifact matches GitHub's published digest; all 1,376 decompressed non-signature payload entries match the signed review APK. This is not a fresh reproducible build.

The 0.1.2 prerelease is **distinct from the originally submitted APK** and uses a separate package and signer. The original build, demo, source and limitations remain available below. No physical Seeker, real-wallet or production-readiness claim.

## Original submitted build — review in one place

- [Installable APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/Pocket-Scan-device-review.apk) and [release SHA-256 manifest](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/SHA256SUMS.txt).
- [67-second public wallet-flow demonstration](https://x.com/michelerizzato_/status/2130000445972095382).
- [Exact tested source revision](https://github.com/michelerizzato81/midas-pocket-scan/tree/device-review-2026-12-07) and [runtime evidence](evidence/ANDROID_DEVICE_REVIEW_RUNTIME.json).

Reviewers can use their own authorized CoinGecko key and the supplied loopback backend via ADB reverse. The key stays server-side. The wallet flow is a separate, fixed-message Devnet Fake Wallet review flow. The signed APK passed Android 15 emulator tests, not a physical Seeker test. The offline wallet identity warning and limitations are documented below. Do not ignore identity warnings on real wallets.

## Status and verified evidence

The earlier V8.1 laboratory APK passed virtual-camera QR decoding, official Fake Wallet connection, independent verification of a fixed 64-byte Ed25519 message signature, and public Solana RPC / CoinGecko price retrieval on Android 15. See evidence/ANDROID_V81_RUNTIME.json. The distinct review candidate in this branch replaces the fixed public diagnostic with an address-selected local backend. Its backend passed 12 offline tests and one actual authenticated CoinGecko/Solana HTTP loopback inspection on 7 December 2026 (evidence/AUTHORIZED_HTTP_TEST.json). The app-side contract/transport suite passed 42 local tests with injected replies. The exact device-compatible review APK has now passed the isolated Android 15 end-to-end regression. See the dated evidence below.

## Original build setup (historical; see REVIEW_012.md for 0.1.2)

Node 24, JDK 17, Android SDK, Python 3.10+, official Fake Wallet in an isolated Android 15 emulator. The sdk_gphone64_arm64 laboratory emulator remains supported. On other Android devices, use an isolated test profile with the official Fake Wallet and explicitly enable the Devnet review controls. The app cannot independently verify which wallet the system chooser selects; never select a wallet holding real funds. Physical-device compatibility has not yet been runtime-tested. Run npm ci, npm test and npm run typecheck; build with the repository's Android workflow. The device-compatible APK has passed the emulator regression; physical-device verification remains outstanding.

Use your own separately authorized CoinGecko key stored in a mode-0600 file owned by you. No key belongs in the Android app, repo, screenshot or video. Do not copy the participant's key.

From the repository, start the bounded local backend:
```sh
cd backend
python3 -m unittest -v test_pocket_backend.py
python3 pocket_backend.py --authorized-key-file /path/to/your/private-key-file --state-dir /path/to/private-state --confirm-authorized
```
From a separate terminal, connect only your isolated test emulator or USB-connected test device:
```sh
adb devices
adb -s YOUR_TEST_EMULATOR reverse tcp:8769 tcp:8769
```
Install the signed review APK on that test device and choose the canonical USDC example or scan a public mint QR. Press Inspect selected public mint. The app contacts only its loopback backend. The backend retrieves finalized Solana account data and an exact-mint EUR quote. A missing/stale quote remains unavailable. Clear the emulator's test state and remove adb reverse after testing.

For the wallet flow, use the separate Mobile Wallet Adapter test staging route with the official Fake Wallet on Devnet, and sign only the fixed nonfinancial message. The previous lab APK was independently verified against its connected public test address. No real wallet, payment, arbitrary signing or funds are required. No physical-camera or Seeker-device validation is claimed. The backend is loopback-only by default and is not a public data resale service. Do not expose it directly to the Internet.

## How CoinGecko API is used

The server-side gateway uses authenticated /simple/token_price/solana and validates quote timestamp and mint. The client never receives the key. Data by CoinGecko API. The application labels received evidence imported_unverified, because request correlation is not independent proof of provider provenance. Current indicative EUR values are not historical or executable prices. The separate gateway supports additional bounded market contracts; the Android view presently displays mint and quote evidence, not pool liquidity or holders.

## How Solana Mobile is used

Native Expo camera scanning, finalized read-only getAccountInfo, classic SPL mint validation and separate Mobile Wallet Adapter fixed-message test. Token-2022, complex extensions, investment recommendations and transactions are outside scope. The model validates supply, decimals and descriptive mint/freeze authorities; absence of an authority is not a token-safety guarantee.

## Build window and submission

Independent project started 6 December 2026. AI-assisted implementation. Submitted to the Long Tail Seeker Mobile Apps track on 7 December 2026; the Superteam Earn portal confirmed receipt. The exact device-review APK and authenticated backend-connected emulator runtime passed. Receipt is not a determination of eligibility, selection or prize award. The earlier laboratory results remain distinct from the tested device-review APK.

References: https://docs.solanamobile.com/ ; https://docs.coingecko.com/reference/simple-token-price ; https://solana.com/docs/rpc/http/getaccountinfo

## Additional review-device gate

The separate review-device candidate adds manual opt-in on Android models other than the previously tested emulator. Six offline gate tests passed. The Mobile Wallet Adapter connect/sign implementation and exact nonfinancial test message are unchanged. The signed APK and complete isolated-emulator regression have passed. No physical-device test or execution of the non-emulator opt-in branch is claimed.


## Verified downloadable review build — 7 December 2026

[Download the signed APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/Pocket-Scan-device-review.apk) · [SHA256SUMS](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/SHA256SUMS.txt) · [Exact tested source](https://github.com/michelerizzato81/midas-pocket-scan/tree/device-review-2026-12-07).

The application source on main is now the device-compatible tested revision ec9091c8e605080bf535b5fb0ffbb5f0b3c0da44, with documentation and evidence added. The exact signed APK passed the complete Android 15 emulator regression: synthetic QR decoding, official Devnet Fake Wallet connection, one fixed nonfinancial Ed25519 message independently verified, and one authenticated backend inspection of canonical USDC. Finalized Solana slot 478667113. The guest remained isolated; ADB reverse, relay, emulator and bounded backend were stopped. No real funds, payments or transaction submission.

APK SHA-256: `bb3ca63d208936e966058c0114fb379a6d0f46faa0fe57ea861a82334b648276`. [CI build](https://github.com/michelerizzato81/midas-pocket-scan/actions/runs/47867905740) · [Runtime evidence](evidence/ANDROID_DEVICE_REVIEW_RUNTIME.json).

**Wallet identity limitation:** the official disposable Fake Wallet reported "Verification failed" for dapp identity in the offline test. The expected visible name, URI and Devnet cluster were checked separately; the returned signature was verified cryptographically. Do not ignore warnings on real wallets. The application adds explicit test-wallet opt-in on other Android models, but the manual non-emulator branch and physical devices were not runtime-tested.

## Actual emulator screenshots

The images are from the exact tested device-review APK. No private credentials, raw signature payloads or live price values are redistributed.

![Public-address inspector](screenshots/01-public-address.png)
![Decoded synthetic QR](screenshots/02-decoded-qr.png)
![Single fixed-message request](screenshots/03-fixed-message.png)
![Explicit backend inspection](screenshots/04-backend-inspection.png)

## Demonstration evidence

The updated 67-second 1920 × 1080 demonstration was produced from actual test screenshots and aggregate runtime facts, not a continuous screen recording. All 1,608 frames decoded. The Fake Wallet identity warning is explicitly disclosed. [Video validation](evidence/DEVICE_REVIEW_VIDEO_VALIDATION.json). [Download the verified 67-second MP4](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/MIDAS_Pocket_Scan_Verified_Review.mp4) from the same public review prerelease. [Public 67-second demo on X](https://x.com/michelerizzato_/status/2130000445972095382) — publication and playback verified on 7 December 2026; the public embed returned HTTP 200. This was the video linked in the original submitted entry; the updated entry links to the 93-second 0.1.2 demonstration. No claim of prize eligibility.


## Independent public download verification

The complete signed APK (163675121 bytes) and MP4 (4684941 bytes) were downloaded from the public GitHub release without authentication and matched the original tested file hashes. See [APK download report](evidence/DEVICE_PUBLIC_RELEASE_RECHECK.json) and [video download report](evidence/DEVICE_PUBLIC_VIDEO_RECHECK.json).


## Original reviewer quick start (historical)

See [REVIEW_GUIDE.md](REVIEW_GUIDE.md) for the exact submitted APK, independent signature verifier, local backend health check, installation and review instructions. Nine preflight tests and four cryptographic helper tests passed, including a recheck of the exact prior disposable signature and APK checksum. The public identity preflight documents the missing domain/package/signer association and debug signing certificate. This is an additive reviewer aid: the submitted APK and recorded wallet identity limitation remain unchanged.
