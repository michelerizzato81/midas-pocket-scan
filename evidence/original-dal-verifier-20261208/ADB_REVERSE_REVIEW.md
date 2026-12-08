# Official Fake Wallet identity verification — 8 December 2026

The supplemental 0.1.2 Android identity-review APK (SHA-256 `9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260`) was tested with the pinned, unmodified Solana Fake Wallet on a disposable Android 15 Google Play emulator.

## Controlled comparison

| Check | Direct guest network | ADB Reverse laboratory transport |
|---|---|---|
| Original DAL v1.0.4 verifier | 0/3; UnknownHostException | 3/3 positive |
| Different package | Inconclusive due to DNS | Correctly rejected |
| Insecure HTTP identity URI | Rejected | Rejected |
| Official wallet native identity | Not attempted | Verification successful; expected native UID |

The laboratory TCP CONNECT relay bound only to host loopback and forwarded encrypted traffic exclusively to the reviewed public identity hostname on port 443. ADB Reverse mapped the exact dedicated guest loopback port to that relay. HTTPS TLS verification, certificate fingerprints, MIME validation and the original wallet verifier were unchanged. The wallet log contained `app_scoped_success`, and the displayed name, normalized identity URI, Devnet chain and native UID matched expectations. One wallet tunnel connection was observed. No arbitrary destination was accepted.

The original verifier's successful requests took 664, 64 and 237 ms. The host preflight returned HTTP 200 and the exact public statement SHA-256. The initial reverse-mapping inspection had rejected trailing empty output lines; the corrected parser retained the exact single mapping requirement and passed six positive/negative fixture checks.

The full successful report is [ADB_REVERSE_WALLET_IDENTITY_SUCCESS.json](ADB_REVERSE_WALLET_IDENTITY_SUCCESS.json). It records the actual observed outcomes and cleanup, including restoration of guest proxy settings, removal of the ADB reverse mapping and diagnostic package, clearing of disposable state, network shutdown and emulator termination.

## Limits

This is real native identity verification in an isolated emulator, with a temporary laboratory transport. It is not a physical Seeker test or proof of normal unassisted mobile network reliability. Android system App Links remained unverified (state 1024); they are distinct from the native wallet verification reported here. No authorization was approved, no signature was requested in this run and no transaction or real wallet was used. The existing submitted release and main branch remain unchanged. The supplemental APK is not a replacement for the submitted APK.
