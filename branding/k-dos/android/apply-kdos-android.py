#!/usr/bin/env python3
"""Apply K-DOS branding/configuration to the pinned WhereQ-DOSBox Android source."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPLACEMENTS = {
    "VirtualKeyboardView.kt": {
        "0xD0202024": "0xD0B8B4AA",
        "0xC0202024": "0xC0C8B99B",
        "0xFF3C4043": "0xFFC8B99B",
        "0xFF2A2D30": "0xFFD2C6AA",
        "0xFF5F6368": "0xFF8D8069",
        "0xFF1A73E8": "0xFFD6A64B",
        "0xFF8A6D00": "0xFF695E4D",
        "0xFFE8EAED": "0xFF222222",
        "0xFFFFF3D6": "0xFFEADDBD",
    },
    "GameLauncherView.kt": {
        "0xFF10202E": "0xFFC8B99B",
        "0xFF2E3542": "0xFF8D8069",
        "0xF0111319": "0xF0C8B99B",
        "0xFF1B1F27": "0xFFD2C6AA",
        "0xFF232833": "0xFFB8B4AA",
        "0xFFE8EAED": "0xFF222222",
        "0xFF9AA0AA": "0xFF514A3D",
        "0xFFF5A623": "0xFFD6A64B",
        "0xFF4CAF50": "0xFF39B94A",
    },
    "GameModeView.kt": {
        "0xD0202024": "0xD0B8B4AA",
        "0xC0202024": "0xC0C8B99B",
        "0xFF3C4043": "0xFFC8B99B",
        "0xFF2A2D30": "0xFFD2C6AA",
        "0xFF303338": "0xFFB8B4AA",
        "0xFF5F6368": "0xFF8D8069",
        "0xFF1A73E8": "0xFFD6A64B",
        "0xFFE0A81E": "0xFFD6A64B",
        "0xFF4CAF50": "0xFF39B94A",
        "0xFF0C2410": "0xFF222222",
        "0xCC0C2410": "0xCC222222",
        "0x66E0A81E": "0x66D6A64B",
        "0xFFE8EAED": "0xFF222222",
        "0xFF9AA0A6": "0xFF514A3D",
        "0xFF241700": "0xFF222222",
        "0xCC241700": "0xCC222222",
    },
    "LicensesActivity.kt": {
        "0xFF111319": "0xFFB8B4AA",
        "0xFFE8EAED": "0xFF222222",
        "0xFF9AA0AA": "0xFF514A3D",
        "0xFFF5A623": "0xFFD6A64B",
    },
}

def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected one occurrence of {old!r}, found {count}")
    path.write_text(text.replace(old, new), encoding="utf-8")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream_dir", type=Path)
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[3])
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    upstream = args.upstream_dir.resolve()
    if not (upstream / ".git").exists():
        raise SystemExit(f"Not a Git checkout: {upstream}")

    metadata = json.loads((repo_root / "android" / "upstream.json").read_text(encoding="utf-8"))
    expected_commit = metadata["upstream_commit"]
    actual_commit = subprocess.check_output(
        ["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual_commit != expected_commit:
        raise SystemExit(
            "Unexpected Android upstream revision: "
            f"{actual_commit} (expected {expected_commit})"
        )

    gradle = upstream / "android" / "app" / "build.gradle"
    replace_once(gradle, "applicationId = 'com.whereq.dosbox'",
                 "applicationId = 'com.kyde88.kdos'")

    settings = upstream / "android" / "settings.gradle"
    replace_once(settings, "rootProject.name = 'whereq-dosbox'",
                 "rootProject.name = 'k-dos-android'")

    strings = upstream / "android" / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    replace_once(strings, "<string name=\"app_name\">WhereQ-DOSBox</string>",
                 "<string name=\"app_name\">K-DOS</string>")
    replace_once(strings,
                 "https://github.com/whereq/whereq-dosbox/blob/main/docs/PRIVACY.md",
                 "https://github.com/kyde88/K-DOS/blob/main/docs/PRIVACY.md")
    replace_once(strings, "https://github.com/whereq/whereq-dosbox",
                 "https://github.com/kyde88/K-DOS")

    # The upstream JVM test checks the policy file, app ID and in-app link
    # against each other. Carry the canonical K-DOS policy into that checkout.
    privacy_source = repo_root / "docs" / "PRIVACY.md"
    privacy_target = upstream / "docs" / "PRIVACY.md"
    if not privacy_source.is_file():
        raise SystemExit(f"Missing K-DOS privacy policy: {privacy_source}")
    privacy_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(privacy_source, privacy_target)

    privacy_test = upstream / "android" / "app" / "src" / "test" / "java" / "com" / "whereq" / "dosbox" / "PrivacyPolicyTest.kt"
    if not privacy_test.is_file():
        raise SystemExit(f"Missing upstream privacy test: {privacy_test}")
    privacy_test_text = privacy_test.read_text(encoding="utf-8")
    privacy_test_text = privacy_test_text.replace("com.whereq.dosbox", "com.kyde88.kdos")
    privacy_test_text = privacy_test_text.replace(
        "https://github.com/whereq/whereq-dosbox",
        "https://github.com/kyde88/K-DOS",
    )
    privacy_test.write_text(privacy_test_text, encoding="utf-8")

    version_file = upstream / "VERSION"
    version_file.write_text("0.1.0.0\n", encoding="utf-8")

    dosbox_config = repo_root / "android" / "config" / "dosbox.conf"
    target_config = upstream / "android" / "app" / "src" / "main" / "assets" / "dosbox.conf"
    shutil.copy2(dosbox_config, target_config)

    java_root = upstream / "android" / "app" / "src" / "main" / "java" / "com" / "whereq" / "dosbox"
    for filename, replacements in REPLACEMENTS.items():
        path = java_root / filename
        if not path.is_file():
            raise SystemExit(f"Missing expected UI source file: {path}")
        text = path.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")

    # The upstream contrast tests describe the original dark charcoal keys.
    # K-DOS deliberately uses light beige and amber key fills, so assert the
    # same accessibility invariant against the new palette.
    remap_test = upstream / "android" / "app" / "src" / "test" / "java" / "com" / "whereq" / "dosbox" / "RemapOutlineTest.kt"
    if not remap_test.is_file():
        raise SystemExit(f"Missing upstream remap outline test: {remap_test}")
    remap_test.write_text("package com.whereq.dosbox\n\nimport com.whereq.dosbox.GameModeView.Companion.COLOR_GOLD\nimport com.whereq.dosbox.GameModeView.Companion.COLOR_KEY\nimport com.whereq.dosbox.GameModeView.Companion.COLOR_KEY_ARMED\nimport com.whereq.dosbox.GameModeView.Companion.COLOR_KEY_DARK\nimport com.whereq.dosbox.GameModeView.Companion.COLOR_TEXT_ON_GOLD\nimport org.junit.Assert.assertEquals\nimport org.junit.Assert.assertNotEquals\nimport org.junit.Assert.assertTrue\nimport org.junit.Test\n\n/**\n * The outline that marks a button as remappable.\n *\n * The remap mode outlines the buttons that can be remapped, so the outline\n * has to be visible on the chip it marks. The FIRE chip is filled with the\n * gold, and a gold outline on a gold chip is invisible - the button looks\n * like any other one, and the user does not know it can be remapped.\n *\n * The rule is therefore: the outline contrasts with the fill, and it is\n * chosen by the luminance of the fill.\n *\n * This is a JVM test on purpose: the rule is arithmetic, and arithmetic does\n * not need a device.\n */\nclass RemapOutlineTest {\n\n    @Test\n    fun theGoldChipGetsADarkOutline() {\n        // The bug this rule exists for: gold on gold is invisible.\n        assertEquals(\n            \"the gold FIRE chip should get a dark outline\",\n            COLOR_TEXT_ON_GOLD,\n            GameModeView.outlineFor(COLOR_GOLD)\n        )\n    }\n\n    @Test\n    fun theBeigeKeysGetTheDarkOutline() {\n        assertEquals(\n            \"the beige key should get a dark outline\",\n            COLOR_TEXT_ON_GOLD,\n            GameModeView.outlineFor(COLOR_KEY)\n        )\n        assertEquals(\n            \"the darker beige key should get a dark outline\",\n            COLOR_TEXT_ON_GOLD,\n            GameModeView.outlineFor(COLOR_KEY_DARK)\n        )\n        assertEquals(\n            \"the amber armed key should get a dark outline\",\n            COLOR_TEXT_ON_GOLD,\n            GameModeView.outlineFor(COLOR_KEY_ARMED)\n        )\n    }\n\n    @Test\n    fun noChipEverGetsAnOutlineOfItsOwnColour() {\n        // The invariant the bug broke: the outline is never the fill.\n        for (fill in listOf(COLOR_GOLD, COLOR_KEY, COLOR_KEY_DARK, COLOR_KEY_ARMED)) {\n            assertNotEquals(\n                \"the outline must not be the colour of the chip it marks\",\n                fill,\n                GameModeView.outlineFor(fill)\n            )\n        }\n    }\n\n    @Test\n    fun theKDosBeigeAndAmberKeyColorsAreLight() {\n        assertTrue(\"the K-DOS amber should read as light\", GameModeView.isLight(COLOR_GOLD))\n        assertTrue(\n            \"the beige key colour should read as light\",\n            GameModeView.isLight(COLOR_KEY)\n        )\n        assertTrue(\n            \"the lighter bezel key colour should read as light\",\n            GameModeView.isLight(COLOR_KEY_DARK)\n        )\n        assertTrue(\n            \"the armed amber key colour should read as light\",\n            GameModeView.isLight(COLOR_KEY_ARMED)\n        )\n    }\n\n    @Test\n    fun theKDosAmberIsAboveTheLightThreshold() {\n        // K-DOS uses a lighter, more muted amber than the upstream blue/black\n        // gamepad palette. Its channel average is now above the old threshold;\n        // the important invariant is that the weighted luminance also classifies\n        // this accent as light, so remap mode selects a contrasting dark outline.\n        val r = (COLOR_GOLD shr 16) and 0xFF\n        val g = (COLOR_GOLD shr 8) and 0xFF\n        val b = COLOR_GOLD and 0xFF\n        val average = (r + g + b) / 3\n        assertTrue(\n            \"the K-DOS amber should be brighter than the old threshold\",\n            average > 140\n        )\n        assertTrue(\n            \"the weighted luminance should read K-DOS amber as light\",\n            GameModeView.isLight(COLOR_GOLD)\n        )\n    }\n}\n", encoding="utf-8")

    # Keep K-DOS as the visible app identity while retaining explicit
    # attribution to the upstream Android port in the license screen.
    launcher = java_root / "GameLauncherView.kt"
    replace_once(
        launcher,
        'return if (name.isNullOrEmpty()) "WhereQ-DOSBox" else "WhereQ-DOSBox $name"',
        'return if (name.isNullOrEmpty()) "K-DOS" else "K-DOS $name"',
    )

    licenses = java_root / "LicensesActivity.kt"
    replace_once(licenses, 'private const val TAG = "whereq-dosbox"',
                 'private const val TAG = "k-dos"')
    replace_once(licenses, 'heading("WhereQ-DOSBox is free software")',
                 'heading("K-DOS is free software")')
    replace_once(
        licenses,
        '"WhereQ-DOSBox is the Android port of DOSBox. The emulator core is " +',
        '"K-DOS is an Android DOS environment based on the DOSBox r4305 core. " +',
    )
    replace_once(
        licenses,
        '"the DOSBox r4305 core, imported with its copyright and licence " +',
        '"The core was imported through WhereQ-DOSBox from Em-DOSBox; its original " +',
    )
    replace_once(
        licenses,
        '"notices intact, and the porting work on top of it is " +',
        '"copyright and licence notices remain intact. The Android porting work " +',
    )
    replace_once(
        licenses,
        '"distributed under the same licence."',
        '"and K-DOS-specific modifications are distributed under GPLv2."',
    )

    notice = upstream / "android" / "app" / "src" / "main" / "assets" / "NOTICE"
    notice_text = notice.read_text(encoding="utf-8")
    marker = "\n\nK-DOS branding notice\n"
    if marker not in notice_text:
        notice_text += (
            marker
            + "K-DOS name, original K-DOS CRT artwork, Android app configuration and "
              "K-DOS-specific modifications: Copyright (C) 2026 kyde88.\n"
            + "K-DOS source repository: https://github.com/kyde88/K-DOS\n"
            + "K-DOS contact: davidegabri@gmail.com\n"
            + "The DOSBox and SDL notices above remain applicable to their respective components.\n"
        )
        notice.write_text(notice_text, encoding="utf-8")

    icon_script = repo_root / "branding" / "k-dos" / "android" / "make-kdos-icons.py"
    res_root = upstream / "android" / "app" / "src" / "main" / "res"
    subprocess.run(
        [sys.executable, str(icon_script), "--res-root", str(res_root)],
        check=True,
    )

    print("Applied K-DOS Android identity:")
    print(f"  applicationId: {metadata['android_application_id']}")
    print("  app label: K-DOS")
    print("  DOS configuration: cycles=max; mount C: and open DOS prompt")
    print("  K-DOS icon and beige/green UI palette generated")
    print("  upstream license notices retained")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
