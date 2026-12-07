# Isolated Android public diagnostic candidate

Based on the camera-and-wallet lab commit a58e9a746abb68ff74aaf9a89fc97f0bc7b78bc0. On 7 December 2026 that APK passed a combined virtual-camera QR and disposable Fake Wallet Ed25519 test (13 checks). This branch adds a separate, opt-in, fixed public canonical USDC diagnostic; it must not be used as evidence that the new APK or its live in-app network path has already been tested.

Only the dedicated emulator model is enabled. No credentials, real-wallet operations, arbitrary signing, payment, custody, trades, or shared gateway. No scanned or connected account address is transmitted. The data are labeled imported_unverified. Public provider access is not authenticated Analyst access. The 31 new source tests use injected responses. Camera and wallet regression, CI type check, APK build, Android API transport runtime and physical device checks remain pending.

Do not merge into main, publish a release or submit the contest entry on the strength of these tests alone.
