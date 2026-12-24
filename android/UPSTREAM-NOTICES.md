# Android upstream notices

K-DOS Android is planned as a derivative Android port using the following open-source components. Their required copyright notices and license texts must accompany any distributed source or binary.

## WhereQ-DOSBox

- Project: https://github.com/whereq/whereq-dosbox
- Pinned source commit: `6fdbaed93339b783c6cc491c4b8bbd00c70a22e8`
- Copyright notice in upstream `NOTICE`: Copyright (C) 2026 The WhereQ authors.
- License: GNU General Public License version 2 (GPL-2.0).

The upstream project contains Android application code, native Android integration, DOSBox porting work and build scripts. Any code reused or modified from it must retain its original notices and be distributed in compliance with GPL-2.0.

## DOSBox and Em-DOSBox

The upstream project imports DOSBox r4305 from Em-DOSBox. Its `AUTHORS`, `COPYING`, `ChangeLog`, source-file headers and other upstream notices must be retained.

- DOSBox: https://www.dosbox.com/
- Em-DOSBox: https://github.com/dreamlayers/em-dosbox
- License: GNU General Public License version 2.

## SDL

The upstream project fetches SDL 2.32.10 and links it statically into the Android native library. Retain the SDL license and copyright notice supplied with the exact SDL source distribution.

- SDL: https://www.libsdl.org/
- SDL source: https://github.com/libsdl-org/SDL
- License: zlib license.

## K-DOS original material

The K-DOS name, color palette and CRT artwork are maintained separately in this repository. Do not copy WhereQ logos, screenshots, example game bundles or other unrelated branding into K-DOS.

No DOS game, commercial game, MS-DOS system file or Microsoft logo is included or authorized by these notes.

## Important

This document records the selected engineering base. Before distributing an APK or AAB, verify that the exact source commit used by the build, all notices, all license files and all modifications are included in the corresponding public source offer.
