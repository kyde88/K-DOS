#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
source_path = root / "dospad/Main/DOSPadEmulator.m"
source = source_path.read_text(encoding="utf-8")

marker = "// Use config file 'name' under <diskc>/config."
helper = r"""// K-DOS: keep the app-level DOSBox configuration at maximum cycles.
// This also updates an existing Documents/config/dospad.cfg when the app is upgraded.
- (void)enforceMaxCyclesInConfigAtPath:(NSString*)path
{
    if (![[path.lastPathComponent lowercaseString] isEqualToString:@"dospad.cfg"])
        return;

    NSError *readError = nil;
    NSString *contents = [NSString stringWithContentsOfFile:path
                                                    encoding:NSUTF8StringEncoding
                                                       error:&readError];
    if (!contents) {
        NSLog(@"K-DOS: unable to read DOSPad config: %@", readError);
        return;
    }

    NSMutableArray<NSString*> *lines = [[contents componentsSeparatedByCharactersInSet:
        [NSCharacterSet newlineCharacterSet]] mutableCopy];

    NSInteger cpuStart = NSNotFound;
    NSInteger cpuEnd = (NSInteger)lines.count;
    for (NSInteger i = 0; i < (NSInteger)lines.count; i++) {
        NSString *trimmed = [lines[i] stringByTrimmingCharactersInSet:
            [NSCharacterSet whitespaceAndNewlineCharacterSet]];
        if ([trimmed.uppercaseString isEqualToString:@"[CPU]"]) {
            cpuStart = i;
            continue;
        }
        if (cpuStart != NSNotFound && [trimmed hasPrefix:@"["]) {
            cpuEnd = i;
            break;
        }
    }

    if (cpuStart == NSNotFound) {
        [lines addObject:@""];
        [lines addObject:@"[cpu]"];
        [lines addObject:@"cycles=max"];
    } else {
        BOOL cycleLineWritten = NO;
        for (NSInteger i = cpuStart + 1; i < cpuEnd; i++) {
            NSString *trimmed = [lines[i] stringByTrimmingCharactersInSet:
                [NSCharacterSet whitespaceAndNewlineCharacterSet]];
            if ([trimmed.lowercaseString hasPrefix:@"cycles="]) {
                if (!cycleLineWritten) {
                    lines[i] = @"cycles=max";
                    cycleLineWritten = YES;
                } else {
                    [lines removeObjectAtIndex:i];
                    i--;
                    cpuEnd--;
                }
            }
        }
        if (!cycleLineWritten)
            [lines insertObject:@"cycles=max" atIndex:cpuStart + 1];
    }

    NSString *updated = [lines componentsJoinedByString:@"\n"];
    if (![updated hasSuffix:@"\n"])
        updated = [updated stringByAppendingString:@"\n"];

    NSError *writeError = nil;
    if (![updated writeToFile:path atomically:YES encoding:NSUTF8StringEncoding error:&writeError])
        NSLog(@"K-DOS: unable to update DOSBox cycles setting: %@", writeError);
}

"""

if "K-DOS: keep the app-level DOSBox configuration at maximum cycles." not in source:
    if marker not in source:
        raise SystemExit("Cannot find DOSPad config method insertion point")
    source = source.replace(marker, helper + marker, 1)

source = source.replace(
    'if ([fm fileExistsAtPath:path])\n\t\treturn path;',
    'if ([fm fileExistsAtPath:path]) {\n\t\t[self enforceMaxCyclesInConfigAtPath:path];\n\t\treturn path;\n\t}',
    1
)

source = source.replace(
    'if ([fm fileExistsAtPath:path])\n\t\treturn path;',
    'if ([fm fileExistsAtPath:path]) {\n\t\t[self enforceMaxCyclesInConfigAtPath:path];\n\t\treturn path;\n\t}',
    1
)

copy_return = '\treturn path;\n}\n\n\n- (id)init'
if copy_return not in source:
    raise SystemExit("Cannot find DOSPad config copy return point")
source = source.replace(
    copy_return,
    '\t[self enforceMaxCyclesInConfigAtPath:path];\n\treturn path;\n}\n\n\n- (id)init',
    1
)

source_path.write_text(source, encoding="utf-8")
print("Applied K-DOS max-cycles config migration.")

# K-DOS: retain the SDL/OpenGL screen view directly in the scene container.
# A wrapper UIView can leave the landscape GL surface blank on rotation.
vc_path = root / "dospad/Main/DPEmulatorViewController.m"
vc_source = vc_path.read_text(encoding="utf-8")
start_marker = "-(void)updateScreen"
end_marker = "- (void)toggleScreenSize"
start = vc_source.find(start_marker)
end = vc_source.find(end_marker, start if start >= 0 else 0)
if start < 0 or end < 0:
    raise SystemExit("Cannot find DPEmulatorViewController updateScreen method")

replacement = """-(void)updateScreen
{
    CGRect viewRect = _rootContainer.bounds;
    CGRect displayRect = CGRectIsEmpty(_screenRect) ? viewRect : _screenRect;

    if (_currentScene.isPortrait)
    {
        [self fillScreen:displayRect];
        CGFloat zoomFactor = 1.06;
        CGSize zoomedSize = CGSizeMake(displayRect.size.width * zoomFactor,
                                       displayRect.size.height * zoomFactor);
        [self scaleScreenViewToSize:zoomedSize
                             center:CGPointMake(CGRectGetMidX(displayRect),
                                                CGRectGetMidY(displayRect))];
    }
    else if (shouldShrinkScreen)
    {
        if (ISIPAD()) {
            viewRect.size.height -= 250;
            [self putScreen:viewRect scaleMode:[DPSettings shared].screenScaleMode];
        } else {
            [self putScreen:viewRect scaleMode:DPScreenScaleModeAspectFit4x3];
        }
    }
    else
    {
        CGRect fittedRect = [self putScreen:displayRect
                                  scaleMode:[DPSettings shared].screenScaleMode];
        CGFloat zoomFactor = 1.06;
        CGSize zoomedSize = CGSizeMake(fittedRect.size.width * zoomFactor,
                                       fittedRect.size.height * zoomFactor);
        [self scaleScreenViewToSize:zoomedSize
                             center:CGPointMake(CGRectGetMidX(fittedRect),
                                                CGRectGetMidY(fittedRect))];
    }
}

"""
vc_source = vc_source[:start] + replacement + vc_source[end:]
# Keep the original createSceneView screen-node handling: the SDL/OpenGL
# surface must remain a direct child of the scene container.
vc_path.write_text(vc_source, encoding="utf-8")
print("Applied K-DOS shared portrait/landscape screen sizing without a wrapper.")
# K-DOS: enforce the main-layer CAPS key at runtime and remove it from FN.
# This makes the position independent of any stale or alternate keyboard JSON.
kb_path = root / "dospad/Views/KeyboardView.m"
kb_source = kb_path.read_text(encoding="utf-8")
needle = """\tif (!infoList) {
\t\tNSLog(@"keyboard layout file error: %@", err);
\t\treturn;
\t}
"""
patch = """\tif (!infoList) {
\t\tNSLog(@"keyboard layout file error: %@", err);
\t\treturn;
\t}

    if ([_layoutFilename isEqualToString:@"kbd11x5_kdos_land"]) {
        BOOL isFnLayer = [kbdFile.lastPathComponent containsString:@"_fn"];
        NSMutableArray<NSDictionary*> *kdosLayout = [NSMutableArray array];
        for (NSDictionary *original in infoList) {
            NSString *scancode = original[@"scancode"];
            if ([scancode isEqualToString:@"key-caps-lock"])
                continue;

            NSMutableDictionary *item = [original mutableCopy];
            double y = [item[@"y"] doubleValue];
            if (!isFnLayer && (y > 0.408 && y < 0.412)) {
                if ([scancode isEqualToString:@"key-a"]) {
                    item[@"x"] = @0.114; item[@"width"] = @0.095;
                } else if ([scancode isEqualToString:@"key-s"]) {
                    item[@"x"] = @0.213; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-d"]) {
                    item[@"x"] = @0.292; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-f"]) {
                    item[@"x"] = @0.371; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-g"]) {
                    item[@"x"] = @0.450; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-h"]) {
                    item[@"x"] = @0.529; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-j"]) {
                    item[@"x"] = @0.608; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-k"]) {
                    item[@"x"] = @0.687; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-l"]) {
                    item[@"x"] = @0.766; item[@"width"] = @0.075;
                } else if ([scancode isEqualToString:@"key-enter"]) {
                    item[@"x"] = @0.845; item[@"width"] = @0.155;
                }
            }
            [kdosLayout addObject:item];
        }

        if (!isFnLayer) {
            [kdosLayout addObject:@{
                @"x": @0.005, @"y": @0.410,
                @"width": @0.105, @"height": @0.180,
                @"scancode": @"key-caps-lock", @"label": @"CAPS", @"alt": @""
            }];
        }
        infoList = kdosLayout;
    }
"""
if '[_layoutFilename isEqualToString:@"kbd11x5_kdos_land"]' not in kb_source:
    if needle not in kb_source:
        raise SystemExit("Cannot find KeyboardView JSON parse guard")
    kb_source = kb_source.replace(needle, patch, 1)
    kb_path.write_text(kb_source, encoding="utf-8")
    print("Applied K-DOS Caps Lock runtime layout.")
else:
    print("K-DOS Caps Lock runtime layout already present.")

# K-DOS: keep the three-line keyboard handle clearly visible in both orientations.
keyboard_view_path = root / "dospad/Views/KeyboardView.m"
keyboard_view_source = keyboard_view_path.read_text(encoding="utf-8")
old_thumb_color = '_thumbView.textColor = [[ColorTheme defaultTheme] colorByName:@"key-text-color"];'
new_thumb_color = '_thumbView.textColor = UIColor.whiteColor;'
if old_thumb_color in keyboard_view_source:
    keyboard_view_source = keyboard_view_source.replace(old_thumb_color, new_thumb_color, 1)
elif new_thumb_color not in keyboard_view_source:
    raise SystemExit("Cannot find K-DOS keyboard-handle text color line")
keyboard_view_path.write_text(keyboard_view_source, encoding="utf-8")
print("Applied white K-DOS keyboard-handle color.")
