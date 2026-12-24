import AppKit
import Foundation

func color(_ hex: UInt32, alpha: CGFloat = 1.0) -> NSColor {
    return NSColor(
        calibratedRed: CGFloat((hex >> 16) & 0xff) / 255.0,
        green: CGFloat((hex >> 8) & 0xff) / 255.0,
        blue: CGFloat(hex & 0xff) / 255.0,
        alpha: alpha
    )
}

func roundedRect(_ rect: NSRect, radius: CGFloat, fill: NSColor, stroke: NSColor? = nil, lineWidth: CGFloat = 1) {
    let path = NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
    fill.setFill()
    path.fill()
    if let stroke = stroke {
        stroke.setStroke()
        path.lineWidth = lineWidth
        path.stroke()
    }
}

func drawText(_ text: String, x: CGFloat, y: CGFloat, size: CGFloat, tint: NSColor, bold: Bool = true, monospaced: Bool = true) {
    let font: NSFont
    if monospaced {
        font = NSFont.monospacedSystemFont(ofSize: size, weight: bold ? .bold : .regular)
    } else {
        font = NSFont.systemFont(ofSize: size, weight: bold ? .bold : .regular)
    }
    let attributes: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: tint
    ]
    (text as NSString).draw(at: NSPoint(x: x, y: y), withAttributes: attributes)
}

func bitmap(width: Int, height: Int, draw: (NSRect) -> Void) -> NSBitmapImageRep {
    let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil,
        pixelsWide: width,
        pixelsHigh: height,
        bitsPerSample: 8,
        samplesPerPixel: 4,
        hasAlpha: true,
        isPlanar: false,
        colorSpaceName: .deviceRGB,
        bytesPerRow: 0,
        bitsPerPixel: 0
    )!
    NSGraphicsContext.saveGraphicsState()
    let context = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = context
    context.imageInterpolation = .high
    draw(NSRect(x: 0, y: 0, width: width, height: height))
    context.flushGraphics()
    NSGraphicsContext.restoreGraphicsState()
    return rep
}

func savePNG(_ rep: NSBitmapImageRep, to url: URL) throws {
    let data = rep.representation(using: .png, properties: [:])!
    try data.write(to: url, options: .atomic)
}

func drawIcon(size: Int) -> NSBitmapImageRep {
    let s = CGFloat(size)
    return bitmap(width: size, height: size) { bounds in
        NSGradient(colors: [color(0x5D5749), color(0x24231E)])!.draw(in: NSBezierPath(rect: bounds), angle: 90)

        // Monitor stand and base
        let stem = NSBezierPath()
        stem.move(to: NSPoint(x: s * 0.43, y: s * 0.20))
        stem.line(to: NSPoint(x: s * 0.57, y: s * 0.20))
        stem.line(to: NSPoint(x: s * 0.61, y: s * 0.31))
        stem.line(to: NSPoint(x: s * 0.39, y: s * 0.31))
        stem.close()
        color(0x9E9277).setFill()
        stem.fill()
        roundedRect(NSRect(x: s * 0.29, y: s * 0.13, width: s * 0.42, height: s * 0.075), radius: s * 0.025, fill: color(0xC8B99A), stroke: color(0x675E4D), lineWidth: max(1, s * 0.009))

        // Beige CRT casing
        let body = NSRect(x: s * 0.095, y: s * 0.285, width: s * 0.81, height: s * 0.56)
        roundedRect(body, radius: s * 0.075, fill: color(0xCDBF9F), stroke: color(0x514A3D), lineWidth: max(1, s * 0.018))
        roundedRect(NSRect(x: s * 0.115, y: s * 0.305, width: s * 0.77, height: s * 0.52), radius: s * 0.06, fill: color(0xB8AA8D), stroke: color(0xE7D9B7), lineWidth: max(1, s * 0.008))

        // Recessed CRT screen
        roundedRect(NSRect(x: s * 0.16, y: s * 0.445, width: s * 0.68, height: s * 0.345), radius: s * 0.035, fill: color(0x282821), stroke: color(0x746A55), lineWidth: max(1, s * 0.012))
        roundedRect(NSRect(x: s * 0.178, y: s * 0.462, width: s * 0.644, height: s * 0.31), radius: s * 0.02, fill: color(0x030704), stroke: color(0x111811), lineWidth: max(1, s * 0.004))
        drawText("C:\\>", x: s * 0.225, y: s * 0.625, size: s * 0.085, tint: color(0x39FF14))
        roundedRect(NSRect(x: s * 0.43, y: s * 0.625, width: s * 0.045, height: s * 0.012), radius: s * 0.002, fill: color(0x39FF14))

        // Brand plate and power LED
        drawText("K-DOS", x: s * 0.43, y: s * 0.325, size: s * 0.047, tint: color(0x403A2F), bold: true)
        roundedRect(NSRect(x: s * 0.79, y: s * 0.33, width: s * 0.035, height: s * 0.018), radius: s * 0.008, fill: color(0x39B94A), stroke: color(0x766A53), lineWidth: max(1, s * 0.003))

        // Compact retro keyboard
        roundedRect(NSRect(x: s * 0.18, y: s * 0.045, width: s * 0.64, height: s * 0.075), radius: s * 0.018, fill: color(0xBFB293), stroke: color(0x4F493C), lineWidth: max(1, s * 0.009))
        for row in 0..<2 {
            for col in 0..<10 {
                let keyW = s * 0.045
                let keyH = s * 0.018
                let x = s * 0.205 + CGFloat(col) * s * 0.058
                let y = s * 0.085 - CGFloat(row) * s * 0.027
                roundedRect(NSRect(x: x, y: y, width: keyW, height: keyH), radius: s * 0.004, fill: color(0xE0D5B8), stroke: color(0x80745D), lineWidth: max(0.5, s * 0.002))
            }
        }
    }
}

func drawMonitorBackground(width: Int, height: Int) -> NSBitmapImageRep {
    let w = CGFloat(width)
    let h = CGFloat(height)
    return bitmap(width: width, height: height) { bounds in
        // Landscape bezel uses fixed pixel proportions derived from screen height,
        // keeping left/right and top/bottom border thickness consistent.
        NSGradient(colors: [color(0x454239), color(0x25231D)])!.draw(in: NSBezierPath(rect: bounds), angle: 90)

        let outer = h * 0.005
        let outerCase = NSRect(x: outer, y: outer, width: w - 2 * outer, height: h - 2 * outer)
        roundedRect(outerCase, radius: h * 0.075, fill: color(0xB7A98C), stroke: color(0x514A3D), lineWidth: h * 0.012)

        let inner = h * 0.015
        roundedRect(NSRect(x: inner, y: inner, width: w - 2 * inner, height: h - 2 * inner),
                    radius: h * 0.06, fill: color(0xD2C4A5), stroke: color(0xE9DDBE), lineWidth: h * 0.006)

        let recess = h * 0.035
        roundedRect(NSRect(x: recess, y: recess, width: w - 2 * recess, height: h - 2 * recess),
                    radius: h * 0.045, fill: color(0x746A56), stroke: color(0x8B8069), lineWidth: h * 0.006)

        let glass = h * 0.05
        roundedRect(NSRect(x: glass, y: glass, width: w - 2 * glass, height: h - 2 * glass),
                    radius: h * 0.026, fill: color(0x030603), stroke: color(0x39352D), lineWidth: h * 0.004)

        // Small original K-DOS wordmark on the grey lower bezel, completely
        // below the DOS viewport so the emulator cannot cover it.
        drawText("K", x: w * 0.830, y: h * 0.006, size: h * 0.028, tint: color(0x398B45), bold: true)
        drawText("D", x: w * 0.853, y: h * 0.006, size: h * 0.028, tint: color(0xE43A32), bold: true)
        drawText("O", x: w * 0.876, y: h * 0.006, size: h * 0.028, tint: color(0x2454D6), bold: true)
        drawText("S", x: w * 0.899, y: h * 0.006, size: h * 0.028, tint: color(0xD6A626), bold: true)

        roundedRect(NSRect(x: w * 0.945, y: h * 0.012, width: h * 0.018, height: h * 0.018),
                    radius: h * 0.009, fill: color(0x39B94A), stroke: color(0x766A53), lineWidth: h * 0.002)
    }
}

func drawPortraitBackground(width: Int, height: Int) -> NSBitmapImageRep {
    let w = CGFloat(width)
    let h = CGFloat(height)
    return bitmap(width: width, height: height) { bounds in
        NSGradient(colors: [color(0x27251F), color(0x11110F)])!.draw(in: NSBezierPath(rect: bounds), angle: 90)

        // Compact portrait CRT: the upper screen remains unchanged, while
        // the lower control panel is shallower and ends well before L/R.
        let caseBottom: CGFloat = 990
        let caseTop: CGFloat = 20
        roundedRect(NSRect(x: 18, y: h - caseBottom, width: w - 36, height: caseBottom - caseTop),
                    radius: 34, fill: color(0x9E9279), stroke: color(0x4B4438), lineWidth: 5)
        roundedRect(NSRect(x: 27, y: h - (caseBottom - 10), width: w - 54, height: caseBottom - caseTop - 20),
                    radius: 29, fill: color(0xD0C2A3), stroke: color(0xE9DDBE), lineWidth: 4)

        // Upper CRT bezel: the interactive DOS viewport stays in the same position.
        roundedRect(NSRect(x: 38, y: h - 684, width: w - 76, height: 650),
                    radius: 28, fill: color(0x8B806B), stroke: color(0xBCAF91), lineWidth: 5)
        roundedRect(NSRect(x: 55, y: h - 668, width: w - 110, height: 620),
                    radius: 19, fill: color(0x38362E), stroke: color(0x766D5B), lineWidth: 4)
        roundedRect(NSRect(x: 60, y: h - 650, width: w - 120, height: 585),
                    radius: 12, fill: color(0x020503), stroke: color(0x171C15), lineWidth: 3)

        // Shorter lower control panel, separated from the L/R controls.
        roundedRect(NSRect(x: 38, y: h - 982, width: w - 76, height: 278),
                    radius: 22, fill: color(0xC8B99A), stroke: color(0x8D8069), lineWidth: 4)
        roundedRect(NSRect(x: 55, y: h - 965, width: w - 110, height: 250),
                    radius: 14, fill: color(0xCFC2A4), stroke: color(0xE5D8B9), lineWidth: 2)

        // Center the label over the functional floppy-drive button.
        drawText("PERSONAL COMPUTER", x: 151, y: h - 737, size: 15,
                 tint: color(0x776B56), bold: true, monospaced: false)

        // K-DOS wordmark: top-right of the control panel, above the power button.
        drawText("K", x: 684, y: h - 765, size: 40, tint: color(0x398B45), bold: true)
        drawText("D", x: 718, y: h - 765, size: 40, tint: color(0xE43A32), bold: true)
        drawText("O", x: 752, y: h - 765, size: 40, tint: color(0x2454D6), bold: true)
        drawText("S", x: 786, y: h - 765, size: 40, tint: color(0xD6A626), bold: true)
    }
}

func drawCDDriveArtwork(width: Int = 620, height: Int = 172) -> NSBitmapImageRep {
    let w = CGFloat(width)
    let h = CGFloat(height)
    return bitmap(width: width, height: height) { bounds in
        // Original beige 1990s CD-ROM drive fascia, matching the floppy button.
        roundedRect(NSRect(x: 3, y: 3, width: w - 6, height: h - 6),
                    radius: 12, fill: color(0xEADDBD), stroke: color(0x8A7D64), lineWidth: 4)
        roundedRect(NSRect(x: 18, y: h * 0.56, width: w - 36, height: h * 0.18),
                    radius: 5, fill: color(0x827761), stroke: color(0xB7A98C), lineWidth: 2)
        roundedRect(NSRect(x: 26, y: h * 0.60, width: w - 52, height: h * 0.09),
                    radius: 3, fill: color(0x34332D))
        roundedRect(NSRect(x: 42, y: h * 0.16, width: w * 0.28, height: h * 0.15),
                    radius: 4, fill: color(0xB2A588), stroke: color(0x8A7D64), lineWidth: 2)
        roundedRect(NSRect(x: 44, y: h * 0.18, width: w * 0.24, height: h * 0.08),
                    radius: 2, fill: color(0x4C493F))
        // Eject control and status LED.
        roundedRect(NSRect(x: w - 76, y: h * 0.17, width: 43, height: h * 0.20),
                    radius: 5, fill: color(0xC9B997), stroke: color(0x8A7D64), lineWidth: 2)
        roundedRect(NSRect(x: w - 64, y: h * 0.245, width: 19, height: 5),
                    radius: 2, fill: color(0x5C5648))
        roundedRect(NSRect(x: w - 112, y: h * 0.24, width: 10, height: 10),
                    radius: 5, fill: color(0x39B94A), stroke: color(0x827761), lineWidth: 1)
        drawText("CD-ROM", x: w * 0.39, y: h * 0.18, size: 18,
                 tint: color(0x655B48), bold: true, monospaced: false)
    }
}

let repositoryRoot = URL(fileURLWithPath: CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ".")
let iconDirectory = repositoryRoot.appendingPathComponent("Resources/Assets.xcassets/AppIcon.appiconset")
let themeAssets = repositoryRoot.appendingPathComponent("Resources/default.idostheme/assets")
try FileManager.default.createDirectory(at: iconDirectory, withIntermediateDirectories: true)
try FileManager.default.createDirectory(at: themeAssets, withIntermediateDirectories: true)

let iconFiles: [(String, Int)] = [
    ("icon-20.png", 20), ("icon-29.png", 29), ("icon-40.png", 40),
    ("icon-58.png", 58), ("icon-60.png", 60), ("icon-76.png", 76),
    ("icon-80.png", 80), ("icon-87.png", 87), ("icon-120.png", 120),
    ("icon-152.png", 152), ("icon-167.png", 167), ("icon-180.png", 180),
    ("iTunesArtwork@2x.png", 1024)
]
for (name, dimension) in iconFiles {
    try savePNG(drawIcon(size: dimension), to: iconDirectory.appendingPathComponent(name))
}

try savePNG(drawMonitorBackground(width: 1600, height: 900), to: themeAssets.appendingPathComponent("kdos-monitor-1600x900.png"))
try savePNG(drawMonitorBackground(width: 1800, height: 900), to: themeAssets.appendingPathComponent("kdos-monitor-1800x900.png"))
try savePNG(drawPortraitBackground(width: 900, height: 1600), to: themeAssets.appendingPathComponent("kdos-portrait-900x1600.png"))
try savePNG(drawPortraitBackground(width: 900, height: 1800), to: themeAssets.appendingPathComponent("kdos-portrait-900x1800.png"))
try savePNG(drawCDDriveArtwork(), to: themeAssets.appendingPathComponent("kdos-cd-drive.png"))
print("Generated K-DOS icon set, CRT theme backgrounds and CD-ROM artwork.")
