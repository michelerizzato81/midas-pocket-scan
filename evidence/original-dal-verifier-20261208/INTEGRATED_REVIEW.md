# Integrated Pocket Scan review — 8 December 2026

**Result: PASS for verified native wallet connection, fixed-message Ed25519 signature, and public backend inspection on the supplemental 0.1.2 APK.**

Android 15 Google Play emulator; exact experimental APK SHA-256 `9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260`; pinned official Fake Wallet. The successful session ran from 13:51:32 to 13:57:53 UTC.

| Check | Observed result |
|---|---|
| Official wallet native identity | Verification successful; expected name, HTTPS URI, Devnet chain and installed UID |
| Native caller log | app_scoped_success |
| Connection | One verified disposable test account connected |
| Fixed-message signature | Exactly one approved nonfinancial message; independent Ed25519 check true, 64-byte signature |
| Public inspection | One canonical USDC mint; finalized slot 479016932; available fresh EUR quote at 13:57:22 UTC |
| Authenticated backend | One request and one upstream ledger row in the test window; listener stopped |
| Cleanup | Wallet/app state cleared; guest offline; temporary proxy, reverse mappings and private relay removed; emulator stopped |

The successful report contains 29 named checks. The laboratory first established native identity through the fixed-host ADB Reverse TLS tunnel documented in ADB_REVERSE_REVIEW.md. Before inspecting the public mint, it removed the identity tunnel and cleared the disposable wallet and application state. The API phase used a separate one-shot private backend relay and the guest remained offline. No real wallet, funds or financial transaction was used.

## Reproducible evidence

- [Runtime report](VERIFIED_WALLET_AND_PUBLIC_BACKEND.json)
- [Public disposable signature](PUBLIC_TEST_SIGNATURE.json)
- [Independent verifier](../../diagnostics/original-dal-verifier/verify-message.mjs)
- [Backend confirmation](INTEGRATED_BACKEND_CONFIRMATION.json)

From the repository root, run:

```sh
node diagnostics/original-dal-verifier/verify-message.mjs --self-test
node diagnostics/original-dal-verifier/verify-message.mjs evidence/original-dal-verifier-20261208/PUBLIC_TEST_SIGNATURE.json
```

The public record contains only the disposable public address, fixed nonfinancial message and signed payload. It contains no private key.

## Scope and limitations

A first attempt to combine the virtual camera and wallet in the same Play Store session stopped before any wallet authorization because the expected application home UI did not appear. It reproduced three successful original verifier checks through the laboratory tunnel and cleaned up safely. The successful retry launched the app offline before setting up the identity transport and disabled the virtual camera. The earlier exact-APK QR camera evidence from the separate Google APIs emulator session was hash-checked and referenced, not repeated or misrepresented as simultaneous. Android system App Links remained unverified (state 1024). This is an isolated emulator result, not a physical Seeker test or evidence of normal unassisted mobile networking. CoinGecko provider access is authenticated; the commercial Analyst tier remains independently unverified.

The supplemental 0.1.2 APK is not the originally submitted APK. The submitted main branch and Superteam submission are unchanged. No claim is made that the supplemental build is a production release.
