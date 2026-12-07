# MIDAS Pocket Scan

Native Android public-token evidence inspector for Solana, built for the Long Tail / Seeker Mobile Apps track from the official Solana Mobile Expo template. AI-assisted implementation; original licence retained. No trading, financial transactions or investment recommendations.

## Verified emulator review release — 7 December 2026

**Download:** [Pocket Scan review APK](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/review-2026-12-07/Pocket-Scan-review.apk) · [SHA256SUMS](https://github.com/michelerizzato81/midas-pocket-scan/releases/download/review-2026-12-07/SHA256SUMS.txt)

The exact signed review APK completed the isolated Android 15 emulator test: camera QR decoding, official Devnet Fake Wallet connection, one fixed nonfinancial Ed25519 message independently verified, and live token evidence from the authenticated private backend. The test received a valid exact-mint quote and finalized Solana slot 478658244. No real wallet, funds or transaction. The test state and ADB reverse mapping were cleared, and the emulator and temporary backend were stopped.

The public release asset was downloaded independently without authentication and matched the exact tested APK: 163674161 bytes, SHA-256 `5be79616d80bdc2e0d049562a94235e91dca014c74c290a09b6063b8fd24ed62`.

## Source and reproducibility

The main branch retains the original source candidate. **For the actual tested application, backend, and reproduction instructions use the pinned release source:** [review-2026-12-07](https://github.com/michelerizzato81/midas-pocket-scan/tree/review-2026-12-07). The [verified publication evidence](https://github.com/michelerizzato81/midas-pocket-scan/tree/publish/verified-review-20261207/evidence) records the Android and video checks.

- [Successful review CI run](https://github.com/michelerizzato81/midas-pocket-scan/actions/runs/47859925758).
- [Additional device-compatible source candidate](https://github.com/michelerizzato81/midas-pocket-scan/tree/review/device-compatible-20261207), with explicit isolated Devnet test-wallet opt-in for other Android models. Its separate build and runtime regression are not yet verified.

Do not mistake the original main-branch application code for the tested release source. Use the pinned release README to run the bounded local backend with your own independently authorized CoinGecko key and connect the isolated Android emulator through ADB reverse. The provider key stays on the server and is not included in the APK. The application sends a selected public mint only when the user explicitly requests inspection.

## Scope and limitations

Native camera QR scanning, bare public address validation, classic SPL mint evidence, finalized read-only getAccountInfo, exact-mint EUR quotes with freshness validation, and separate fixed-message Mobile Wallet Adapter test. Authority status is descriptive evidence, not a token-safety guarantee. The backend is private and loopback-only by default; do not expose it directly to the Internet. Imported data are not independently authenticated by the client. Data by CoinGecko API.

The released APK's wallet path is restricted to the tested laboratory emulator model. The device-compatible variant remains separate. No physical-camera or physical Seeker validation is claimed. No real wallet use, arbitrary signing, transfers or payments are required. No subscription-tier or contest-eligibility claim.

## Evidence and demonstration

- [Public release retrieval report](evidence/PUBLIC_RELEASE_RECHECK.json).
- [Verified Android runtime report](evidence/ANDROID_REVIEW_V91_RUNTIME.json).
- [67-second demonstration render validation](evidence/REVIEW_V91_VIDEO_VALIDATION.json): 1,608 decoded frames, 1920 × 1080; actual review screenshots and aggregate runtime facts, not continuous screen recording. The revised local render explicitly discloses the Fake Wallet identity verification warning. Public video-platform publication is pending.

References: [Solana Mobile](https://docs.solanamobile.com/) · [CoinGecko API](https://docs.coingecko.com/reference/simple-token-price) · [Solana RPC](https://solana.com/docs/rpc/http/getaccountinfo).

Not submitted yet. This is a verified emulator-review prerelease, not a claim that the separate device-compatible build or all contest requirements have been completed.


## Screenshots — exact verified emulator review build

These four images were captured during the actual V9.1 Android runtime test, not generated mock-ups. The QR fixture is synthetic; the selected USDC mint is public. No raw signature record, API key, personal wallet address or live market price is included.

![Public-address inspector](screenshots/01-public-address.png)
![Decoded synthetic QR](screenshots/02-decoded-qr.png)
![Single fixed-message request in official Fake Wallet](screenshots/03-fixed-message.png)
![Explicit selected-mint backend inspection](screenshots/04-backend-inspection.png)

**Wallet identity limitation:** the disposable Fake Wallet authorization screen reported "Verification failed" in this offline emulator test. The test harness checked the displayed expected app name, URI and Devnet cluster before consenting, and independently verified the returned 64-byte Ed25519 signature. That establishes the laboratory connect/sign path, not independently verified dapp identity, a trusted production wallet, or a physical Seeker test. Do not ignore verification warnings on a real wallet.
