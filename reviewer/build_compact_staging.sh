#!/usr/bin/env bash
# Explicit isolated staging build; no access to the release-review signer.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -d android ]]; then
  echo 'Use a fresh checkout with no generated android/ directory.' >&2; exit 2
fi
: "${ANDROID_HOME:?Use an installed Android compile SDK in an isolated build environment}"
test -d "$ANDROID_HOME/platforms"
test -d "$ANDROID_HOME/ndk"
test -d "$ANDROID_HOME/build-tools"
export CI=true EXPO_NO_TELEMETRY=1
npm ci --no-audit --no-fund
npm test
npm run typecheck
python3 -m unittest discover -s backend -p test_pocket_backend.py
npx --no-install expo prebuild --platform android --no-install
(
 cd android
 ./gradlew --no-daemon --max-workers=2 -PreactNativeArchitectures=arm64-v8a :app:assembleRelease
)
APK=android/app/build/outputs/apk/release/app-release.apk
test -s "$APK"
mkdir -p build-artifacts
# CI/development signer only; the result is not the verified review release.
cp "$APK" build-artifacts/Pocket-Scan-013-arm64-STAGING.apk
python3 reviewer/apk_abi_audit.py --apk build-artifacts/Pocket-Scan-013-arm64-STAGING.apk --require-arm64-only > build-artifacts/ABI_AUDIT.json
APKSIGNER=$(python3 -c 'import os,pathlib; p=pathlib.Path(os.environ["ANDROID_HOME"])/"build-tools"; print(sorted(p.glob("*/apksigner"),key=lambda x:tuple(int(y) for y in x.parent.name.split(".") if y.isdigit()))[-1])')
"$APKSIGNER" verify --verbose --print-certs build-artifacts/Pocket-Scan-013-arm64-STAGING.apk > build-artifacts/STAGING_SIGNATURE.txt
if grep -qi '0db79f41466677902b5f366f18721d6e9729dc62b4be96ff3f6108a337b8accb' build-artifacts/STAGING_SIGNATURE.txt; then
  echo 'Dedicated review signer must not be used by staging build.' >&2; exit 2
fi
echo 'Staging build only. Independently verify manifest, signer, Android identity and runtime before distribution.'
