# MIDAS Pocket Scan — verified review prerelease

A native Android Solana public-mint evidence inspector built from the official Solana Mobile Expo wallet template during the Long Tail hackathon. Scan a bare public-address QR or enter an address, validate its format, then explicitly request token evidence. No trade or financial recommendation. Never enter private keys or seed phrases.

## Status and verified evidence

The earlier V8.1 laboratory APK passed virtual-camera QR decoding, official Fake Wallet connection, independent verification of a fixed 64-byte Ed25519 message signature, and public Solana RPC / CoinGecko price retrieval on Android 15. See evidence/ANDROID_V81_RUNTIME.json. The distinct review candidate in this branch replaces the fixed public diagnostic with an address-selected local backend. Its backend passed 12 offline tests and one actual authenticated CoinGecko/Solana HTTP loopback inspection on 7 December 2026 (evidence/AUTHORIZED_HTTP_TEST.json). The app-side contract/transport suite passed 42 local tests with injected replies. The exact device-compatible review APK has now passed the isolated Android 15 end-to-end regression. See the dated evidence below.

## Setup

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

Independent project started 6 December 2026. AI-assisted implementation. Not submitted yet. The review APK and authenticated backend-connected emulator runtime passed. Public video-platform publication and submission remain outstanding. No claim of prize eligibility or acceptance. The old laboratory runtime evidence is not evidence for the changed APK.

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

The updated 67-second 1920 × 1080 demonstration was produced from actual test screenshots and aggregate runtime facts, not a continuous screen recording. All 1,608 frames decoded. The Fake Wallet identity warning is explicitly disclosed. [Video validation](evidence/DEVICE_REVIEW_VIDEO_VALIDATION.json). [Download the verified 67-second MP4](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/device-review-2026-12-07/MIDAS_Pocket_Scan_Verified_Review.mp4) from the same public review prerelease. The contest's separate X/YouTube/Loom video link is still pending. No claim of submission or prize eligibility.


## Independent public download verification

The complete signed APK (163675121 bytes) and MP4 (4684941 bytes) were downloaded from the public GitHub release without authentication and matched the original tested file hashes. See [APK download report](evidence/DEVICE_PUBLIC_RELEASE_RECHECK.json) and [video download report](evidence/DEVICE_PUBLIC_VIDEO_RECHECK.json).
