# K-DOS — DOS emulator for iOS and Android

**A retro DOS environment for iPhone, iPad and Android, inspired by the beige PCs of the 1990s.**

K-DOS brings a classic DOS prompt, phosphor-green text, a custom touch keyboard and a warm beige CRT-inspired interface to mobile devices. The repository contains **two native platform builds** with separate emulator integrations and independent build workflows.

[![iOS build](https://github.com/kyde88/K-DOS/actions/workflows/kdos-ios-build.yml/badge.svg?branch=main)](https://github.com/kyde88/K-DOS/actions/workflows/kdos-ios-build.yml)
[![Android build](https://github.com/kyde88/K-DOS/actions/workflows/kdos-android-build.yml/badge.svg?branch=main)](https://github.com/kyde88/K-DOS/actions/workflows/kdos-android-build.yml)

## Platform status

| Platform | Implementation | Current status | Package |
| --- | --- | --- | --- |
| **iOS** | DOSPad / DOSBox 0.74-3 / SDL 1.2 | Build and validation workflow available | Unsigned `.app`; no IPA published |
| **Android** | DOSBox r4305 / SDL 2.32.10 / Android NDK | Debug APK built and all CI checks passed; physical-device testing remains | Debug APK built by CI; no APK or AAB published |

The iOS and Android implementations are **separate native builds**, not conversions of one another. Each platform has its own emulator integration, toolchain and GitHub Actions workflow.

- [iOS build workflow](.github/workflows/kdos-ios-build.yml)
- [Android build workflow](.github/workflows/kdos-android-build.yml)
- [Android implementation and build guide](android/README.md)

## What K-DOS is

- A general-purpose DOS environment for mobile devices.
- A 1990s beige CRT-inspired visual identity with a black terminal and green DOS prompt.
- Custom touch controls and keyboard layouts.
- DOSBox configuration tuned for the current K-DOS builds, including `cycles=max`.
- A platform-specific build process for iOS and Android.

K-DOS does **not** include commercial DOS games, MS-DOS system files, Windows files or other copyrighted game content. Users provide their own legally obtained software and data files.

## iOS version

The iOS implementation is based on [DOSPad](https://github.com/litchie/dospad), an iOS port of [DOSBox](https://www.dosbox.com/) using SDL 1.2.

The iOS workflow runs on macOS/Xcode, applies the K-DOS resources and source patches, builds the app bundle and validates the app name, bundle identifier, artwork, keyboard resources and credits.

- App identifier: `com.kyde88.kdos`
- Build workflow: [K-DOS iOS Build (no IPA release)](.github/workflows/kdos-ios-build.yml)
- Output: unsigned iOS `.app` bundle.
- The workflow does not package or upload an IPA. Installing on a physical iPhone requires signing with an appropriate Apple certificate and provisioning profile.

### Build iOS with GitHub Actions

1. Open the **Actions** tab.
2. Select **K-DOS iOS Build (no IPA release)**.
3. Choose **Run workflow**.

To run the workflow in your own fork, fork this repository first. GitHub only lets users with write access run workflows in the original repository.

### Local iOS build

Requirements: a compatible Mac, Xcode, the iOS SDK, Git, Swift and Python 3.

Clone K-DOS and DOSPad:

```bash
git clone https://github.com/kyde88/K-DOS.git
cd K-DOS
git clone --depth 1 https://github.com/litchie/dospad.git dospad-source

cp -R branding/k-dos/overrides/Resources/. dospad-source/Resources/
swift branding/k-dos/generate-kdos-artwork.swift dospad-source
python3 branding/k-dos/apply-source-patches.py dospad-source

/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName K-DOS" dospad-source/Resources/iDOS-Info.plist
/usr/libexec/PlistBuddy -c "Set :CFBundleName K-DOS" dospad-source/Resources/iDOS-Info.plist

python3 - <<'PY'
from pathlib import Path

project = Path("dospad-source/dospad.xcodeproj/project.pbxproj")
data = project.read_text()
data = data.replace("com.litchie.idos3.thumbnail", "com.kyde88.kdos.thumbnail")
data = data.replace("com.litchie.idos3", "com.kyde88.kdos")
project.write_text(data)
PY

cd dospad-source
xcodebuild \
  -project dospad.xcodeproj \
  -scheme iDOS \
  -configuration Release \
  -sdk iphoneos \
  -destination 'generic/platform=iOS' \
  -derivedDataPath build \
  CODE_SIGNING_ALLOWED=NO \
  build
```

## Android version

The Android implementation is a **native Android port**. It does not convert the iOS IPA and does not use the iOS Xcode project.

Its pinned technical base is [WhereQ-DOSBox](https://github.com/whereq/whereq-dosbox), using DOSBox r4305 from Em-DOSBox, SDL 2.32.10, Kotlin/AndroidX, Gradle, CMake and the Android NDK.

- App identifier: `com.kyde88.kdos`
- Build workflow: [K-DOS Android Build (debug)](.github/workflows/kdos-android-build.yml)
- Android guide: [android/README.md](android/README.md)
- DOSBox configuration: [android/config/dosbox.conf](android/config/dosbox.conf)

The first K-DOS Android debug APK has been built successfully by GitHub Actions. The CI run also passed the 16 KB native-library alignment checks, Android unit tests and package/ABI verification. The APK was **not uploaded**: artifact upload is disabled by default. Physical-device testing and further CRT-interface refinement are still required.

### Build Android with GitHub Actions

1. Open the **Actions** tab.
2. Select **K-DOS Android Build (debug, no public artifact by default)**.
3. Choose **Run workflow**.
4. Keep `upload_debug_apk` disabled for a build-only validation. Enable it only when you intentionally want a temporary debug APK artifact.

This repository is public. Any artifact uploaded by GitHub Actions may be accessible to repository visitors, so do not enable the upload option for private or release builds.

### Local Android build

Requirements: Linux or WSL, Git, Python 3 with Pillow, JDK 21, Android SDK, Android NDK 30.0.16248370, CMake 3.31.6 and NASM.

Set `ANDROID_SDK_ROOT` to the Android SDK directory, then run:

```bash
python3 -m pip install Pillow
bash ./android/build-android.sh
```

The debug APK is written to:

```text
build/android/kdos-debug.apk
```

This is a test build, not a Google Play release. A signed APK for direct testing and an Android App Bundle (AAB) for Google Play will be prepared after physical-device validation. Signing keys and passwords must remain private and must never be committed.

## Repository layout

| Path | Purpose |
| --- | --- |
| `.github/workflows/kdos-ios-build.yml` | iOS/macOS build and validation |
| `.github/workflows/kdos-android-build.yml` | Android/NDK build, unit tests and package checks |
| `branding/k-dos/overrides/Resources/` | iOS settings, themes, scenes and keyboard layouts |
| `branding/k-dos/generate-kdos-artwork.swift` | Original K-DOS artwork generator for iOS |
| `branding/k-dos/apply-source-patches.py` | iOS source customizations for DOSPad |
| `branding/k-dos/android/` | Android branding, icon generation and source patching |
| `branding/k-dos/theme-palette.json` | Shared K-DOS visual palette |
| `android/` | Android build scripts, DOSBox configuration and platform documentation |
| `docs/PRIVACY.md` | Privacy policy |

The upstream emulator source is fetched at build time from pinned or explicitly selected upstream repositories; it is not vendored in full in this repository.

## Licensing and third-party components

K-DOS is based on GPL-licensed emulator components. Preserve all original copyright and license notices and comply with the applicable source-distribution obligations when redistributing modified binaries.

- iOS: [DOSPad](https://github.com/litchie/dospad) and DOSBox. The DOSPad README states that its source is GPLv2 and that its bundled images, audio and other assets are copyrighted for personal use; do not redistribute those assets without written permission.
- Android: [WhereQ-DOSBox](https://github.com/whereq/whereq-dosbox), DOSBox/Em-DOSBox and SDL2. See [android/UPSTREAM-NOTICES.md](android/UPSTREAM-NOTICES.md). Retain all notices and provide the complete corresponding source as required by the applicable licenses.
- GPLv2 license text: [COPYING](COPYING).
- K-DOS artwork uses an original K-DOS wordmark and does not reproduce the Microsoft MS-DOS logo.

This project is not affiliated with or endorsed by Microsoft, the DOSBox Team, the DOSPad author or the WhereQ-DOSBox authors.

## Privacy and support

Read the [K-DOS Privacy Policy](docs/PRIVACY.md).

Bug reports, corrections and suggestions are welcome through [GitHub Issues](https://github.com/kyde88/K-DOS/issues).

Contact: **davidegabri@gmail.com**

---

**Repository:** https://github.com/kyde88/K-DOS
