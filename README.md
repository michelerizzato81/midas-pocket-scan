# MIDAS Pocket Scan v0.1 — source candidate
Long Tail / Seeker Mobile Apps — independent project developed from the official Solana Mobile Expo wallet template. Original LICENSE retained; original template directory preserved.

## Status
Source-only Android candidate. The Expo SDK 58 React Native screens and camera-scanner configuration are implemented in source, not compiled or verified on a device. No APK, no live API requests, no wallet connection or transaction/signing functionality is enabled in the candidate.

## Implemented
- Native camera QR scanner configuration for a bare Base58 32-byte Solana address. Camera permission is requested on user action; no image capture, microphone use or QR URL navigation is implemented.
- Manual address format validation. A valid format does not establish a mint, ownership or key type. Never scan or enter a private key or seed phrase.
- Pure evidence model: checks a classic SPL Token Program initialized mint, raw u64 supply, decimal count, explicit mint and freeze authority status, slot and exact-mint EUR quote. Missing or unsupported evidence is not treated as revoked authority; stale, future or invalid quotes are not shown as valid.
- Five synthetic examples, clearly separated from the entered address. Imported response objects are unverified: the RPC result does not itself echo or prove the requested address. There is no live mode.
- Fixed read-only request specifications for Solana finalized getAccountInfo and CoinGecko token price. Execution disabled; no credentials in app. Pool and liquidity evidence is not yet implemented.
- Devnet-only Mobile Wallet Adapter connect test source, disabled by default and restricted to a separately enabled debug emulator build with a known test wallet. No real wallet operation, signing or transfers. Runtime validation pending.

Authority status is descriptive evidence, not a safety guarantee or investment recommendation. Token-2022 extensions, liquidity, ownership distribution and historical prices are outside the current model.

## Reproduce the logic tests
On Node 24, from this directory: npm test.
No dependency installation or network request is required for these model tests. MODEL_TEST_RESULTS.txt records 25 passed tests. They do not establish native build, type-checking, camera operation or wallet adapter behavior.

## Native build prerequisites
Use a dedicated build host, with JDK, Android SDK, platform tools and an emulator configured according to the Expo and Solana Mobile documentation. Install the project dependencies and type-check the source before building. Run camera permission/scan tests and an isolated fake-wallet devnet connection test before preparing an APK. Do not enable live CoinGecko retrieval until organizer scope confirmation and appropriate gateway configuration. Do not submit a source-only prototype as a verified Android app.

References:
- https://docs.expo.dev/versions/v58.0.0/sdk/camera/
- https://docs.solanamobile.com/
- https://solana.com/docs/rpc/http/getaccountinfo
- https://docs.coingecko.com/reference/simple-token-price

No new paid services, API keys or financial transactions.

## Staging CI build

The repository candidate includes a resolved npm lockfile and a manual GitHub Actions workflow for a bundled, signature-checked Android staging APK. The workflow is not yet published or run. It does not activate the test wallet or live APIs and does not qualify as a contest-ready build. Native type checking, build, installation, camera and wallet connect/sign testing still need evidence.

## Isolated wallet laboratory branch

Not a contest release. Separate Android package it.midas.pocketscan.lab. Only the dedicated emulator model can open the laboratory connection route. Use official Fake Wallet only. The route requests only the fixed nonfinancial message after a deliberate button press, and exposes the public signed payload for independent Ed25519 verification. No wallet runtime success or live API success is claimed. The original main branch remains unchanged.
