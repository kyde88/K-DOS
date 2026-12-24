# K-DOS implementation notes

This directory contains the K-DOS customization layer for the upstream DOSPad iOS project.

## Product configuration
- App display name: `K-DOS`
- App bundle identifier: `com.kyde88.kdos`
- Visual style: beige 1990s CRT, phosphor-green DOS terminal and warm ivory keyboard.
- Portrait and landscape scenes use K-DOS-specific CRT backgrounds and layouts.
- The on-screen keyboard has a dedicated Caps Lock key immediately before A.
- The DOSBox configuration requests `cycles=max`.
- The original DOSPad emulator pipeline is retained, with a small patch for the K-DOS display zoom and keyboard behavior.

## Build files
- `generate-kdos-artwork.swift` creates the original K-DOS icon, CRT frames and CD-ROM artwork.
- `apply-source-patches.py` applies K-DOS changes to a DOSPad source checkout.
- `overrides/Resources/` contains the K-DOS settings, colors, keyboard layouts and theme scenes.
- The canonical public build workflow is `.github/workflows/kdos-ios-build.yml`.

The public workflow compiles and validates an unsigned iOS app bundle on GitHub Actions. It does not create, package, upload or publish an IPA or app archive. For a personal device installation, configure code signing and provisioning with your own Apple developer credentials.

## Upstream and licensing notes
- K-DOS is based on [DOSPad](https://github.com/litchie/dospad) and DOSBox.
- DOSPad's upstream README states that its source code is released under GPLv2. Preserve upstream license and copyright notices and comply with the applicable license when distributing source or modified binaries.
- DOSPad's upstream README also states that its bundled images, audio and other assets are copyrighted for personal use and require written permission for redistribution. Do not redistribute those assets without permission.
- K-DOS-generated artwork uses an original K-DOS wordmark and does not reproduce the Microsoft MS-DOS logo.
- K-DOS is not affiliated with or endorsed by Microsoft, the DOSBox Team or the DOSPad author.

## Public project
- Repository: https://github.com/kyde88/K-DOS
- Credits/support contact: davidegabri@gmail.com
- No IPA, APK, game content or signing credentials are published by this repository.
