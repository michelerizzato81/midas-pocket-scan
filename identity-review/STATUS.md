# Identity review — separate candidate

The submitted APK, submitted contest form, and main branch are unchanged. The new package `it.midas.pocketscan.identityreview` is separate and retains the disposable Devnet Fake Wallet fixed-message flow. A dedicated RSA-3072 signing certificate was generated on the participant's private computer; its private key is not in this repository or CI.

The intended domain is `michelerizzato81.github.io`, with identity URI `https://michelerizzato81.github.io/pocket-scan-review/`. The assetlinks statement here is staged only: it is not evidence that the file is deployed at the domain root. The CI APK is debug-signed staging output and must NOT be distributed as the identity-verified candidate. The final candidate requires local signing with the dedicated certificate, exact fingerprint verification, successful public HTTPS Digital Asset Links preflight, and native isolated Fake Wallet runtime confirmation. The previous warning must not be bypassed.

No physical device or new identity verification is claimed. No user funds, transactions or arbitrary signing. No contest submission changes.
