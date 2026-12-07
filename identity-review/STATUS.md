# Identity review 0.1.2 — separate laboratory candidate

The submitted APK, submitted contest form, main branch and 0.1.1 review branch remain unchanged. The package `it.midas.pocketscan.identityreview` and dedicated RSA-3072 signing certificate are retained. The private key remains on the participant's private computer and is not uploaded to CI.

The HTTPS identity URI is `https://square-dawn-518c.rzzmhl1.workers.dev/pocket-scan-review/`. A live public preflight verified the root Digital Asset Links statement, exact `application/json` Content-Type, no redirect, matching certificate and positive Google DAL result. See `WORKERS_PUBLIC_PREFLIGHT.json`. This addresses the document-loading incompatibility discussed in https://github.com/solana-mobile/digital-asset-links-android/issues/247 without modifying the official wallet.

The new CI output is debug-signed staging only. It must not be presented as an identity-verified candidate. Local dedicated signing, APK fingerprint and version verification, native Android App Links and positive Fake Wallet identity verification with matching native UID are still required. Use only a disposable Devnet wallet and the fixed nonfinancial test message; never bypass a warning or authorize a real transaction.

No physical-device, wallet-runtime or upstream merge claim is made. Historical evidence files refer to their earlier candidates, not 0.1.2.
