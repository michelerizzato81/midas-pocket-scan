# Pocket Scan 0.1.3 — partial Android staging runtime evidence

9 December 2026. This is **not a passed native runtime gate**. The unchanged CI staging APK is identified by SHA-256 `3efc558568dc759cbf70bf5de4e145c622ef4254041f3f7ee6f6c5d431e58e4a`.

A fresh, dedicated Android 15 ARM64 AVD initially displayed an ADB authorization dialog. The displayed host public-key fingerprint matched the host public key. Starting the ADB server and emulator with the same isolated lab profile resolved the connection problem. The original 0.1.2 AVD and its app data were not reused or modified. No private key was copied.

The subsequent test confirmed Android 15/ARM64, airplane mode with Wi-Fi off and no active default network before installation, and successful installation of the exact host-hash-checked staging APK. A screenshot from the isolated guest shows the 0.1.3 native home screen with an Android **System UI isn't responding** dialog in front of it. The app process was running. The automated home-screen assertion timed out, so the interactive URL, shortlist, share-sheet and QR checks were not completed. This is visual rendering evidence, not proof of a fully functional UI. No wallet, provider requests, transaction or release-signing operation was performed.

[Partial machine-readable report](reviewer/COMPACT_RUNTIME_PARTIAL_013.json). The screenshot is retained in the private lab; its digest is in the report. The temporary emulator was stopped and the original standard empty ADB server configuration restored.

The measured 51,259,401-byte package and 11/11 static acceptance gates remain documented in [COMPACT_BUILD_013.md](COMPACT_BUILD_013.md). The 0.1.2 review-signed APK and contest links remain unchanged. Do not present this staging APK as a new verified review release.
