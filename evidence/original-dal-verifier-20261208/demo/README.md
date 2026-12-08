# Supplemental demonstration video — Pocket Scan 0.1.2

The 76-second English-language evidence montage uses six authentic Android screenshots and two editorial title cards. It is not a continuous screen recording. The native wallet connection, fixed-message Ed25519 verification and public USDC backend inspection passed in one isolated Android 15 Play Store session; the QR capture comes from a separate Google APIs emulator session of the identical APK.

[View or download the demonstration MP4](MIDAS_Pocket_Scan_012_Review.mp4)

The MP4 is 1920 × 1080 at 24 fps. Its 1,824 video frames were all decoded successfully using AVFoundation. See VIDEO_AUDIT.json for its exact digest. The captures and Swift renderer are retained for reproducibility.

The APK tested had SHA-256 `9652e3f8f525394208b52ba1ca7e84ba9eb8a30726b73706e3338a66ee3b2260` and signing certificate SHA-256 `0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb`. Its signed binary is retained in the local reviewer kit; it is **not included in this Git commit**. The previously submitted APK remains available at its original release link and is a distinct binary.

See [the integrated report](../INTEGRATED_REVIEW.md) and [the transport comparison](../ADB_REVERSE_REVIEW.md). No real wallet, payment, financial transaction, or private signing key was used. The recorded quote is historical and indicative. System App Links were not verified in the integrated session; normal mobile networking and a physical Seeker remain untested. The commercial Analyst tier has not been independently established.

To render the montage on macOS, use `xcrun swift make_review_video.swift "$PWD"` in this directory with the original capture files; the output path must not already exist. The encoded bytes may differ across encoder versions.
