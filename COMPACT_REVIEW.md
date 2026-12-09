# Pocket Scan 0.1.3 — compact development candidate

**Source-only staging candidate, 9 December 2026. Not an installable release.** The current contest/reviewer APK remains the unchanged 0.1.2 prerelease, signed with the dedicated review certificate and documented at https://github.com/michelerizzato81/midas-pocket-scan/releases/tag/identity-review-2026-12-09 . All recorded Android, identity and wallet evidence in the inherited repository refers to 0.1.2 or earlier, not to this branch.

## Packaging

The read-only ABI inventory of the exact 163,780,304-byte 0.1.2 APK (SHA-256 9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260) is in COMPACT_BASELINE_AUDIT.json. Native libraries for arm64-v8a occupy 40,129,456 compressed bytes; the other three ABIs occupy 111,595,076 bytes. Keeping ARM64 while retaining the other original ZIP bytes and overhead gives an estimate of 52,185,228 bytes (about 68.1% lower). A fresh build's actual size can differ.

In a **fresh isolated build environment** with the correct Android compile SDK, NDK, JDK 17, Node 24 and Python 3.10+ already installed, run:

```sh
bash reviewer/build_compact_staging.sh
```

This invokes the pinned dependency install, model and backend tests, typecheck, Expo prebuild and Gradle :app:assembleRelease with -PreactNativeArchitectures=arm64-v8a. It checks the resulting ZIP has only ARM64 native libraries and verifies the staging signature. It refuses to use the dedicated release-review signer. This script has been syntax checked; its complete native build path was not executed in this session. No workflow or production deployment changed.

The ARM64 candidate is intended for compatible ARM64 devices/emulators only. The universal 0.1.2 APK remains available for compatibility. Do not remove libraries from an already signed APK and claim it retains its signature. An eventual review release needs an independently rebuilt, signed artifact and a separate isolated runtime test including QR, App Links, official Fake Wallet identity, fixed nonfinancial signature, and separate authorized backend inspection. Never ignore identity warnings.

## Native interaction changes

- Accept bare public addresses and exact HTTPS Solscan token or Solana Explorer address links from paste or QR. Parse locally, never navigate or resolve a redirect. Reject payment intents, query parameters, fragments, encoded or misleading hosts, and malformed addresses. Lower-level parser and request scope remain unchanged. Extracted address format is not proof of a mint or ownership.
- Explicit eight-address session shortlist; bounded, deduplicated and clearable. No automatic market request, no persistence, no sync.
- Native Android Share action for the explicitly selected public address and an Explorer reference, no market quote, wallet key or signature payload.
- Invalid input/QR clears the selected address rather than retaining a prior selection. No additional backend access, no new Android permission, no wallet-route change.

## Test status

Mac mini: 89/89 Node model/contract tests (78 preexisting + 11 new), four ABI inventory tests; the version-specific identity test was updated from 0.1.2/2 to 0.1.3/3 only. EFESTO: unchanged pinned backend passed 12/12 tests under Python 3.13. The wallet source, public identity certificate statement, backend, package lock and loopback network security plugin are byte-identical to the pinned 0.1.2 source. The Mac mini's existing Android lab has emulator/runtime tools but no compile platforms, NDK or CMake. A bounded npm dependency installation attempt did not complete, so full TypeScript typecheck, native build, Android runtime tests, new certificate validation and actual size are **not verified**.

No new APK, release, wallet operation, financial API call or Superteam update. Do not present this development source as a tested native binary.

## Existing CI compatibility

The branch-specific Expo plugin writes exactly one reactNativeArchitectures=arm64-v8a property during prebuild; the existing Android workflow can be manually dispatched on this development branch. The workflow retains its historical 0.1.2 name and artifact filename. Identify the staging artifact by the exact 0.1.3 branch and commit, not by the filename. Three additional offline tests verify the configuration and the pure property transformation; native prebuild, typecheck and runtime remain pending until CI and independent device tests complete.
