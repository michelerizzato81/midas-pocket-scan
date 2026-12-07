# Verified device-compatible review APK — 7 December 2026

Exact APK from build 47867905740, source commit ec9091c8e605080bf535b5fb0ffbb5f0b3c0da44.

The emulator regression completed on Android 15: virtual QR decode, official Fake Wallet Devnet connection and one fixed nonfinancial Ed25519 message verified independently, followed by one authenticated backend inspection of canonical USDC. Finalized Solana slot 478667113, fresh quote validated. The guest remained offline via ADB reverse. The relay, emulator and bounded backend were stopped. No real funds, payments or transaction submission.

SHA-256: `bb3ca63d208936e966058c0114fb379a6d0f46faa0fe57ea861a82334b648276`.

The source adds explicit test-wallet opt-in for other Android models. Physical-device operation and that manual branch have not been independently runtime-tested. Fake Wallet reported "Verification failed" for dapp identity in the offline test; displayed identity fields were checked separately, and the message signature was verified. Do not ignore warnings on a real wallet. Use only a disposable Devnet test wallet. Use your own authorized CoinGecko key on the server.

This is a review prerelease, not a production or physical Seeker validation claim. No contest submission or award is claimed.
