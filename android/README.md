# K-DOS for Android

**Status: native Android port in development. The first debug APK has been built and passed CI validation; no APK or AAB is published yet.**

This Android implementation is a separate native port. It does not convert the iOS IPA and does not reuse the iOS Xcode project.

## Technical base

The iOS application is based on DOSPad, which is an iOS port of DOSBox 0.74-3 using SDL 1.2. That source tree is not an Android application.

For Android, the selected technical base is [WhereQ-DOSBox](https://github.com/whereq/whereq-dosbox), pinned to commit `6fdbaed93339b783c6cc491c4b8bbd00c70a22e8` (version 1.0.0.28). It provides:

- DOSBox r4305, imported from Em-DOSBox.
- SDL 2.32.10, built for Android and linked into the native emulator library.
- An Android application layer using SDLActivity, Kotlin and AndroidX.
- NDK/CMake builds for `arm64-v8a`, `armeabi-v7a` and `x86_64`.
- A touch keyboard that sends DOS keyboard events through SDL.
- A reproducible Gradle APK build.

This is a different DOSBox revision and Android rendering/input backend from the iOS app. The emulator configuration and K-DOS interface will be adapted to match the K-DOS experience, but game compatibility and performance must be tested on real Android hardware.

The upstream project is distributed under GPL-2.0. Its DOSBox and SDL2 notices and source headers must be retained in any derivative distribution. See [UPSTREAM-NOTICES.md](UPSTREAM-NOTICES.md).

## K-DOS Android identity

| Setting | Value |
| --- | --- |
| App label | `K-DOS` |
| Android application ID | `com.kyde88.kdos` |
| Minimum Android API | 23 (initial engineering target) |
| Target / compile API | 37 (initial build baseline) |
| Android NDK | 30.0.16248370 |
| SDL | 2.32.10 |
| DOSBox base | r4305 / Em-DOSBox |
| Default DOS behavior | Mount the app's private files directory as `C:\\` and open the DOS prompt |
| Default CPU setting | `cycles=max`, to match the current iOS K-DOS configuration; device thermals and performance must be tested |

The target API will be rechecked immediately before any Google Play submission. Google Play requires new apps and updates submitted from 31 August 2026 to target Android 16 / API 36 or later; API 37 exceeds that minimum.

## Build the Android prototype

The first automated build pipeline is now in the repository:

- Build script: `android/build-android.sh`
- Android CI: `.github/workflows/kdos-android-build.yml`
- K-DOS source overlay: `branding/k-dos/android/apply-kdos-android.py`
- Original icon generator: `branding/k-dos/android/make-kdos-icons.py`
- DOS configuration: `android/config/dosbox.conf`

### GitHub Actions

1. Open the **Actions** tab.
2. Select **K-DOS Android Build (debug, no public artifact by default)**.
3. Choose **Run workflow**.
4. Leave `upload_debug_apk` disabled for a build-only validation, or enable it only when you explicitly want a temporary debug APK artifact.

The first successful CI build compiled the debug APK for all three ABIs, checked 16 KB ELF page alignment, passed the JVM unit tests, verified the Android application ID and app label, and validated the DOS configuration. The APK was not uploaded: artifact upload is disabled by default. When explicitly enabled, it uploads a debug-only APK with one-day retention; because this repository is public, treat that artifact as publicly accessible.

### Local Linux / WSL build

Requirements: Git, Python 3 + Pillow, JDK 21, Android SDK, NDK 30.0.16248370, CMake 3.31.6 and NASM.

Set `ANDROID_SDK_ROOT` to the SDK directory, then run:

```bash
python3 -m pip install Pillow
bash ./android/build-android.sh
```

The script downloads the pinned upstream commit, resets the working tree to that exact revision, applies the K-DOS branding, builds SDL2 and DOSBox for the three ABIs, and produces:

```text
build/android/kdos-debug.apk
```

This is a debug APK for installation and testing, not a Play Store release. A separate signed release build and an AAB pipeline will be added only after the prototype passes physical-device tests. Never commit a signing keystore or its passwords.

## Planned milestones

1. **Native prototype:** build and install a debug APK with the K-DOS application ID, label and icon; boot to a clean `C:\\>` prompt.
2. **CRT interface:** add the K-DOS monitor frame and screen aperture to the Android rendering layout. The current first pass applies the palette to the Android controls and launcher; the full CRT presentation is still to be completed.
3. **Device validation:** test portrait and landscape layouts, touch-to-mouse, keyboard, sound, storage import/export, CPU load and heat on a physical Android phone.
4. **Release packaging:** produce a signed APK for direct testing and an Android App Bundle (AAB) for Google Play. Signing keys remain private and are never committed.

## Build and distribution policy

- No DOS games, Windows files, MS-DOS system files or copyrighted game content are included.
- User-supplied DOS files stay in the app's private storage unless the user exports them.
- No signing keystore, passwords or Play Console credentials belong in this repository.
- Debug APKs are for testing. Google Play distribution will use a properly signed AAB and a completed Play policy review.
- The existing iOS workflow remains separate and unchanged.

## Current limitation

The first Android debug APK has been built and all automated CI checks have passed, but it has not yet been installed and tested on a physical device. The full K-DOS CRT monitor presentation, final touch/keyboard adjustments and real-device validation are still required before considering the Android version complete.
