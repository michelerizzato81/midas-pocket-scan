# Pocket Scan 0.1.3 — measured compact staging build

**Staging package; do not install as an identity-verified release.** The current reviewed APK remains 0.1.2. The 0.1.3 source revision built in CI is `d57cbc42027016a9f2e58f6948714ef2be304e32` on `review/compact-013-20261209`.

- [Successful GitHub Actions run 48309102895](https://github.com/michelerizzato81/midas-pocket-scan/actions/runs/48309102895), completed 9 December 2026 at 13:23:18 UTC.
- Artifact 16289051456, historical CI label `pocket-scan-identity-012-ci-apk`. ZIP: 21,495,989 bytes, SHA-256 `defdf6ff29f9a98828e09ddfdfa53f8a89b9bd282df9b9b04fcbf3bea86c7c5f`.
- Extracted APK: **51,259,401 bytes**, SHA-256 `3efc558568dc759cbf70bf5de4e145c622ef4254041f3f7ee6f6c5d431e58e4a`. The extracted file matches the checksum supplied in the exact CI archive. Despite its legacy filename, Android manifest inspection confirms versionName 0.1.3 and versionCode 3.

## Measured result

| Item | 0.1.2 universal | 0.1.3 staging |
|---|---:|---:|
| APK bytes | 163,780,304 | 51,259,401 |
| Native ABIs | 4 | 1 (arm64-v8a) |
| ARM64 library compressed bytes | 40,129,456 | 40,129,456 |

Reduction: 68.702%. All 32 ARM64 library payloads have identical SHA-256 hashes to their counterparts in the reviewed universal APK; no ARM64 library was added or removed. The bundled JavaScript differs because the app has new UI functionality. This does not claim whole-APK reproducibility or runtime equivalence.

## Acceptance

CI completed all stages, including 92 Node model/contract tests, 12 backend tests, full TypeScript typecheck, Expo prebuild, Gradle and v2 signature verification. The independent Mac mini package audit passed 11/11 gates, including the exact baseline hash, package/version, only ARM64, size, unchanged permissions and SDK levels, retained App Links markers, and identical decoded loopback-only network-security policy. The latter resolves the actual compiled Android resource instead of assuming its original path. Twelve negative/control tests passed for the local audit. Reports:

- [Package acceptance](reviewer/COMPACT_ACCEPTANCE_013.json)
- [ARM64 payload comparison](reviewer/ARM64_PAYLOAD_COMPARISON.json)
- [Acceptance script](reviewer/compact_acceptance.py) and [tests](reviewer/test_compact_acceptance.py)

The candidate is signed by the CI staging certificate (SHA-256 `fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c`), not the dedicated review certificate published in Digital Asset Links. **Do not treat its signature as native identity verification or bypass identity checks.** No new review-signed APK, wallet test, financial API access, release or contest submission update. The runtime gate is separate from this static package acceptance.

To reproduce locally with Android build-tools (including aapt and apksigner), Python 3.9+ and Java configured:

```sh
python3 reviewer/compact_acceptance.py --baseline /path/to/verified-012.apk --candidate /path/to/013-staging.apk
python3 -m unittest discover -s reviewer -p test_compact_acceptance.py
```

Set `MIDAS_ANDROID_BUILD_TOOLS` to an installed build-tools directory if the required tools are not in the latest numerical version under ANDROID_HOME/ANDROID_SDK_ROOT. The report's decoded XML resource path may change across builds; the policy check compares normalized decoded content.
