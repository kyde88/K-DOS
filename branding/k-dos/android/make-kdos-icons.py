#!/usr/bin/env python3
"""Generate original K-DOS Android launcher icons from the K-DOS CRT design."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DENSITIES = {
    "mdpi": 48,
    "hdpi": 72,
    "xhdpi": 96,
    "xxhdpi": 144,
    "xxxhdpi": 192,
}
SAFE_ZONE = 72.0 / 108.0
BACKGROUND = (5, 6, 5, 255)

def load_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
        "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()

def box(draw, rect, radius, fill, outline=None, width=1):
    # Pillow versions on Ubuntu runners differ in how float rectangles are
    # rounded internally. Normalize every edge to an integer pixel first.
    coords = tuple(int(round(value)) for value in rect)
    radius_px = max(0, int(round(radius)))
    draw.rounded_rectangle(coords, radius=radius_px, fill=fill,
                            outline=outline, width=width)

def draw_monitor(size: int, transparent: bool = False) -> Image.Image:
    s = size
    image = Image.new("RGBA", (s, s), (5, 6, 5, 0) if transparent else BACKGROUND)
    draw = ImageDraw.Draw(image)

    # Standalone CRT cabinet: no stand, keyboard or extra objects.
    box(draw, (0.055*s, 0.075*s, 0.945*s, 0.925*s),
        0.065*s, "#34332E", "#090A08", max(1, int(0.018*s)))
    box(draw, (0.060*s, 0.090*s, 0.940*s, 0.910*s),
        0.060*s, "#85827A", "#45433D", max(1, int(0.014*s)))
    box(draw, (0.073*s, 0.105*s, 0.927*s, 0.895*s),
        0.052*s, "#B8B4AA", "#E0DDD5", max(1, int(0.008*s)))

    # Recessed display and black terminal glass.
    box(draw, (0.112*s, 0.160*s, 0.888*s, 0.708*s),
        0.038*s, "#66635B", "#8B887F", max(1, int(0.010*s)))
    box(draw, (0.130*s, 0.178*s, 0.870*s, 0.690*s),
        0.027*s, "#252721", "#55534C", max(1, int(0.006*s)))
    box(draw, (0.143*s, 0.191*s, 0.857*s, 0.677*s),
        0.020*s, "#020402", "#111711", max(1, int(0.004*s)))

    # Green DOS prompt and cursor.
    prompt_font = load_font(max(10, int(s * 0.095)))
    draw.text((0.185*s, 0.245*s), r"C:\>*",
              font=prompt_font, fill="#39FF14", anchor="lt")

    # Slightly taller lower bezel and centered original K-DOS wordmark.
    box(draw, (0.245*s, 0.733*s, 0.755*s, 0.878*s),
        0.018*s, "#AAA69D", "#8D8980", max(1, int(0.005*s)))

    word_font = load_font(max(7, int(s * 0.060)))
    labels = [("K", "#398B45"), ("-", "#383630"), ("D", "#E43A32"),
              ("O", "#2454D6"), ("S", "#D6A626")]
    widths = [draw.textlength(letter, font=word_font) for letter, _ in labels]
    spacing = s * 0.006
    total_width = sum(widths) + spacing * (len(labels) - 1)
    x = (s - total_width) / 2
    y = 0.765*s
    for (letter, tint), width in zip(labels, widths):
        draw.text((x, y), letter, font=word_font, fill=tint, anchor="lt")
        x += width + spacing

    return image

def make_icons(res_root: Path) -> None:
    mipmap_anydpi = res_root / "mipmap-anydpi-v26"
    mipmap_anydpi.mkdir(parents=True, exist_ok=True)
    (mipmap_anydpi / "ic_launcher.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background" />\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
        '</adaptive-icon>\n',
        encoding="utf-8",
    )

    (res_root / "values").mkdir(parents=True, exist_ok=True)
    (res_root / "values" / "colors.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources>\n'
        '    <color name="ic_launcher_background">#050605</color>\n'
        '</resources>\n',
        encoding="utf-8",
    )

    for density, legacy_size in DENSITIES.items():
        out_dir = res_root / f"mipmap-{density}"
        out_dir.mkdir(parents=True, exist_ok=True)

        square = draw_monitor(legacy_size, transparent=False)
        square.save(out_dir / "ic_launcher.png", optimize=True)

        mask = Image.new("L", (legacy_size, legacy_size), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, legacy_size - 1, legacy_size - 1), fill=255)
        rounded = square.copy()
        rounded.putalpha(mask)
        rounded.save(out_dir / "ic_launcher_round.png", optimize=True)

        adaptive_canvas = legacy_size * 9 // 4
        safe_size = max(1, int(round(adaptive_canvas * SAFE_ZONE)))
        foreground = Image.new("RGBA", (adaptive_canvas, adaptive_canvas), (0, 0, 0, 0))
        foreground_art = draw_monitor(safe_size, transparent=True)
        foreground.alpha_composite(
            foreground_art,
            ((adaptive_canvas - safe_size) // 2, (adaptive_canvas - safe_size) // 2),
        )
        foreground.save(out_dir / "ic_launcher_foreground.png", optimize=True)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--res-root", required=True, type=Path,
                        help="Android app src/main/res directory")
    args = parser.parse_args()
    make_icons(args.res_root)
    print(f"K-DOS Android launcher icons generated in {args.res_root}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
