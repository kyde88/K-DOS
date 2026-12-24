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
                 "https://github.com/kyde88/K-DOS/blob/main/PRIVACY.md")
    replace_once(strings, "https://github.com/whereq/whereq-dosbox",
                 "https://github.com/kyde88/K-DOS")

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
