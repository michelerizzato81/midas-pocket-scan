# Isolated Android public diagnostic candidate — transport correction

The camera-and-wallet lab commit a58e9a746abb68ff74aaf9a89fc97f0bc7b78bc0 passed a combined virtual-camera QR and disposable Fake Wallet Ed25519 test (13 checks). The V8 branch adds an opt-in fixed public USDC diagnostic. The follow-up correction accepts only the canonical trailing slash spelling of the fixed Solana RPC origin; other paths and origins and reported redirects are still rejected.

36 gateway and transport unit tests passed locally. A separate Node.js host test of the corrected transport returned HTTP 200 from both public providers, validated the mint account at finalized slot 478617717, and accepted a fresh quote. See LAB_PUBLIC_TRANSPORT_HOST_TEST.json for aggregate evidence.

This is not Android runtime evidence of the corrected APK. CI, signed APK verification, and the complete Android regression remain to be verified. No credentials or real-wallet activity; no scanned or connected account address is transmitted. Public provider access is not authenticated Analyst access. Physical camera checks remain pending. Do not merge into main, release, or submit the contest entry on the strength of these tests alone.
