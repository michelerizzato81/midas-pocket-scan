# Pocket Scan 0.1.3 — interactive staging review (partial)

9 December 2026. APK SHA-256 `3efc558568dc759cbf70bf5de4e145c622ef4254041f3f7ee6f6c5d431e58e4a`. CI staging signer only.

The initialized dedicated Android 15 ARM64 AVD was resumed with four virtual cores, unchanged display geometry, and the same isolated ADB/emulator profile. Seven distinct checks passed, including the exact installed APK hash read inside the guest, no active default network, native activity launch, accessibility-tree home assertion, selection of the canonical USDC example and adding that address to the session shortlist. Two independent starts reached the usable native home. Screenshots are retained in the lab and hashed in [the machine-readable report](reviewer/COMPACT_RUNTIME_INTERACTIVE_013.json).

The first run timed out during the test driver's 44-key deletion sequence. A second run started with an empty input, but the selected address did not match after attempting to validate a Solscan link. The exact text before validation was not captured; the cause remains unresolved. Separate local Node checks of the canonical USDC Solscan and Solana Explorer URLs and rejection of the corresponding payment URI passed. These source-level results do not replace the missing native checks.

Android share chooser, URL normalization, QR camera, clearing the shortlist and offline demo regression remain unverified in this runtime. No wallet, provider requests, real device or review-signed APK tested. Both emulator runs ended; the standard empty ADB server was restored after the second run. Keep the 0.1.2 review-signed release and contest links unchanged.
