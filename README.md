# K-DOS

**A retro-styled DOS environment for iPhone, inspired by beige PCs of the 1990s.**

K-DOS is a customized iOS build configuration based on [DOSPad](https://github.com/litchie/dospad), which ports [DOSBox](https://www.dosbox.com/) to iOS using SDL. This repository contains the K-DOS branding, keyboard layouts, emulator configuration, theme scenes, artwork generator, source-patching script and build workflow.

> **Project status:** source and build instructions only. The iOS workflow builds and validates the app bundle on GitHub Actions, then discards the runner output. A separate native Android port is now in development; no APK or AAB is published yet.

## What K-DOS includes

- Beige CRT-inspired interface for portrait and landscape use.
- Custom DOS keyboard layouts, including a dedicated Caps Lock key.
- Touch-oriented controls and landscape gamepad overlays from the DOSPad base.
- DOSBox configuration with `cycles=max`.
- K-DOS artwork, theme and credits.
- A repeatable iOS build workflow.

K-DOS is a general-purpose DOS environment. It does not include DOS games, operating-system files or other copyrighted game content.

## Repository contents

| Path | Purpose |
| --- | --- |
| `.github/workflows/kdos-ios-build.yml` | macOS/Xcode build and validation workflow; no binary upload |
| `branding/k-dos/overrides/Resources/` | K-DOS settings, theme scenes, colors and keyboard layouts |
| `branding/k-dos/generate-kdos-artwork.swift` | Generates the original K-DOS icon and CRT/CD-ROM artwork |
| `branding/k-dos/apply-source-patches.py` | Applies K-DOS source changes to a DOSPad checkout |
| `branding/k-dos/theme-palette.json` | K-DOS color palette |
| `branding/k-dos/README.md` | Additional implementation and asset notes |
| `android/` | Android port architecture, pinned DOSBox/SDL2 base and upstream license notes (in development) |

The DOSPad source tree is fetched from the upstream repository at build time; it is not vendored in this repository.

## Build K-DOS for iOS

### Requirements

- A Mac running a compatible version of macOS.
- Xcode and the iOS SDK.
- Git, Swift and Python 3.

### Option 1: GitHub Actions

1. Open the **Actions** tab.
2. Select **K-DOS iOS Build (no IPA release)**.
3. Choose **Run workflow**.

The workflow checks out the K-DOS customization, downloads DOSPad, applies the K-DOS resources and source patches, and compiles the iOS app bundle with Xcode. It validates the app name, bundle identifier, artwork, keyboard resources and credits. It does **not** package or upload an IPA.

To run the workflow yourself, fork this repository. GitHub only lets users with write access run workflows in the original repository; a fork gives you a repository where you have that access.

### Option 2: Prepare the source locally

Clone this repository and the upstream DOSPad project:

```bash
git clone https://github.com/kyde88/K-DOS.git
cd K-DOS

git clone --depth 1 https://github.com/litchie/dospad.git dospad-source

# Overlay K-DOS settings, themes, scenes and keyboard layouts.
cp -R branding/k-dos/overrides/Resources/. dospad-source/Resources/

# Generate K-DOS artwork and apply the source customizations.
swift branding/k-dos/generate-kdos-artwork.swift dospad-source
python3 branding/k-dos/apply-source-patches.py dospad-source

# Set the app display name.
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName K-DOS" dospad-source/Resources/iDOS-Info.plist
/usr/libexec/PlistBuddy -c "Set :CFBundleName K-DOS" dospad-source/Resources/iDOS-Info.plist

# Give K-DOS its own app and thumbnail extension identifiers.
python3 - <<'PY'
from pathlib import Path

project = Path("dospad-source/dospad.xcodeproj/project.pbxproj")
data = project.read_text()
data = data.replace("com.litchie.idos3.thumbnail", "com.kyde88.kdos.thumbnail")
data = data.replace("com.litchie.idos3", "com.kyde88.kdos")
project.write_text(data)
PY

# Compile an unsigned iOS app bundle.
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

The build output is an **unsigned `.app` bundle**, not an installable IPA. Installing on a physical iPhone requires signing with a certificate and provisioning profile valid for that device. This repository intentionally does not distribute signing credentials or a prebuilt IPA.

**Android status:** an Android-native port is being developed separately from the iOS Xcode project. Its selected DOSBox/SDL2 base, Android build targets and upstream licensing notes are documented in [`android/README.md`](android/README.md). No Android APK or AAB is available yet.

## Licensing and third-party components

K-DOS is built on the upstream DOSPad/DOSBox project. The [DOSPad README](https://github.com/litchie/dospad#license) states that its source code is released under GPLv2 and that its bundled images, audio and other assets are copyrighted for personal use and must not be redistributed without written permission.

- The DOSPad/DOSBox-derived source and K-DOS source modifications are subject to GPLv2; the license text is included in [`COPYING`](COPYING).
- Preserve upstream copyright and license notices when using or modifying the upstream source.
- Review the upstream and component licenses before redistributing a modified build.
- Do not redistribute DOSPad assets unless you have permission from their rights holders.
- The Android port uses a separate GPL-2.0 Android DOSBox/SDL2 base. See [`android/UPSTREAM-NOTICES.md`](android/UPSTREAM-NOTICES.md) and retain all notices and corresponding source when distributing Android binaries. SDL2 retains its own zlib license.
- The K-DOS artwork generator creates original K-DOS-themed artwork; the K-DOS wordmark is not the Microsoft MS-DOS logo.
- This project is not affiliated with or endorsed by Microsoft, the DOSBox Team or the DOSPad author.

## Privacy

The current policy is available at [`docs/PRIVACY.md`](docs/PRIVACY.md).

## Contributing and support

Bug reports, corrections and suggestions are welcome through [GitHub Issues](https://github.com/kyde88/K-DOS/issues).

For contact, write to **davidegabri@gmail.com**.

---

**Source repository:** [https://github.com/kyde88/K-DOS](https://github.com/kyde88/K-DOS)
