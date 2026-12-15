// Convert the project's original layered glyphs to flat transparent frames.
// Run with the herdr-whisker-quest checkout as the first argument.
import AppKit
import CoreText

let root = URL(fileURLWithPath: CommandLine.arguments[1]).appendingPathComponent("mods/wq-party")
let output = URL(fileURLWithPath: ".build/art")
try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)

struct Font: Decodable {
    var base, layerBase, stride: Int
    var colors: [String]
    var used: [String: String]
    var adv: [[Int]]
}

func bitmap(_ w: Int, _ h: Int) -> CGContext {
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setShouldAntialias(false)
    ctx.interpolationQuality = .none
    return ctx
}

func export(_ bitmap: CGContext, name: String, width: Int, height: Int, count: Int) throws {
    let data = Data(bytes: bitmap.data!, count: bitmap.bytesPerRow * bitmap.height)
    try data.write(to: output.appendingPathComponent("\(name)-\(width)-\(height)-\(count).rgba"))
    let preview = NSBitmapImageRep(cgImage: bitmap.makeImage()!)
    try preview.representation(using: .png, properties: [:])!.write(to: output.appendingPathComponent(name + ".png"))
}

let manifest = try String(contentsOf: root.appendingPathComponent("layers.js"), encoding: .utf8)
let json = manifest[manifest.firstIndex(of: "{")!...manifest.lastIndex(of: "}")!]
let layers = try JSONDecoder().decode([String: Font].self, from: Data(json.utf8))
for (name, spec) in layers {
    let slug = name.split(separator: " ")[1].lowercased()
    let url = root.appendingPathComponent("fonts/WhiskerDot1-\(slug).ttf")
    let font = CTFontCreateWithGraphicsFont(CGFont(CGDataProvider(url: url as CFURL)!)!, 64, nil, nil)
    let colors: [CGColor] = spec.colors.map { value in
        let code = UInt32(value.dropFirst(), radix: 16)!
        func c(_ shift: Int) -> CGFloat { CGFloat(code >> shift & 255) / 255 }
        return CGColor(red: c(24), green: c(16), blue: c(8), alpha: c(0))
    }
    let multi = ["props", "fx", "special"].contains(slug)
    // The extra battle poses and per-character projectiles live above the
    // unused solo range. Pack them immediately after the regular poses.
    let glyphs = spec.adv.filter { $0[0] != spec.base + 0x400 }.flatMap { Array($0[0]..<($0[0] + $0[1])) }
    let count = glyphs.count
    let width = 2 * (multi ? spec.adv.map { $0[2] }.max()! : spec.adv[0][2])
    let ctx = bitmap(width, count * 64)
    for frame in 0..<count {
        let code = String(glyphs[frame], radix: 16)
        let mask = UInt64(spec.used[code]!, radix: 16)!
        ctx.saveGState()
        ctx.translateBy(x: 0, y: CGFloat((count - frame - 1) * 64))
        for layer in colors.indices where mask & (1 << layer) != 0 {
            let scalar = UnicodeScalar(spec.layerBase + layer * spec.stride + glyphs[frame] - spec.base)!
            let characters = Array(String(scalar).utf16)
            var glyphs = [CGGlyph](repeating: 0, count: characters.count)
            CTFontGetGlyphsForCharacters(font, characters, &glyphs, characters.count)
            let path = CTFontCreatePathForGlyph(font, glyphs[0], nil)!
            ctx.setFillColor(colors[layer])
            ctx.addPath(path)
            ctx.fillPath()
        }
        ctx.restoreGState()
    }
    try export(ctx, name: slug, width: width, height: 64, count: count)
    if slug == "props" {
        // Reserve a separate lane for the bouncing banner above the chest.
        let chest = bitmap(42, 44 * 4)
        let source = ctx.makeImage()!
        for i in 0..<4 {
            let crop = CGRect(x: 0, y: (17 + i) * 64, width: width, height: 64)
            chest.draw(source.cropping(to: crop)!, in: CGRect(x: 0, y: (3 - i) * 44, width: 42, height: 44))
        }
        try export(chest, name: "treasure", width: 42, height: 44, count: 4)
    }
    if !multi && slug != "monsters" {
        // Battle strips leave room to the right for weapons and movement.
        // Give the sidebar a square portrait centered on the cat instead.
        let face = bitmap(56, 56)
        let frame = CGRect(x: 10, y: 4 * 64 + 8, width: 56, height: 56)
        face.draw(ctx.makeImage()!.cropping(to: frame)!, in: CGRect(x: 0, y: 0, width: 56, height: 56))
        try export(face, name: "face-" + slug, width: 56, height: 56, count: 1)
        // Keep indices aligned with the stage, including the poses that move.
        // Center the opaque character for each frame so a lunge stays visible.
        let strip = bitmap(36, count * 36)
        let source = ctx.makeImage()!
        let bytes = ctx.data!.assumingMemoryBound(to: UInt8.self)
        for i in 0..<count {
            var left = width, right = 0
            for x in 0..<width {
                var coverage = 0
                for y in 0..<64 where bytes[(i * 64 + y) * ctx.bytesPerRow + x * 4 + 3] > 0 { coverage += 1 }
                if coverage >= 7 { left = min(left, x); right = max(right, x) }
            }
            let start = max(0, min(width - 64, (left + right) / 2 - 32))
            let crop = CGRect(x: start, y: i * 64, width: 64, height: 64)
            strip.draw(source.cropping(to: crop)!, in: CGRect(x: 0, y: (count - i - 1) * 36, width: 36, height: 36))
        }
        try export(strip, name: "avatar-" + slug, width: 36, height: 36, count: count)
    }
}

let icons = root.deletingLastPathComponent().appendingPathComponent("wq-spaces/art")
for url in try FileManager.default.contentsOfDirectory(at: icons, includingPropertiesForKeys: nil) where url.pathExtension == "png" {
    let src = CGImageSourceCreateWithURL(url as CFURL, nil)!
    let canvas = bitmap(48, 48)
    canvas.draw(CGImageSourceCreateImageAtIndex(src, 0, nil)!, in: CGRect(x: 0, y: 0, width: 48, height: 48))
    try export(canvas, name: "zone-" + url.deletingPathExtension().lastPathComponent, width: 48, height: 48, count: 1)
}

for url in try FileManager.default.contentsOfDirectory(at: root.appendingPathComponent("scenes"), includingPropertiesForKeys: nil) where url.pathExtension == "png" {
    let scene = CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(url as CFURL, nil)!, 0, nil)!
    let ctx = bitmap(1024, 72)
    ctx.draw(scene, in: CGRect(x: 0, y: 0, width: 1024, height: 72))
    try export(ctx, name: url.deletingPathExtension().lastPathComponent, width: 1024, height: 72, count: 1)
}

let walls = URL(fileURLWithPath: CommandLine.arguments[1]).appendingPathComponent("backgrounds")
for url in try FileManager.default.contentsOfDirectory(at: walls, includingPropertiesForKeys: nil)
    where url.pathExtension == "png" && url.lastPathComponent.hasPrefix("whisker-quest-") {
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let canvas = bitmap(448, 252)
    canvas.draw(image, in: CGRect(x: 0, y: 0, width: 448, height: 252))
    let name = url.deletingPathExtension().lastPathComponent.replacingOccurrences(of: "whisker-quest-", with: "wall-")
    try export(canvas, name: name, width: 448, height: 252, count: 1)
}

// Original five-by-seven lettering. Gold catches the light from left to right.
let victory = [
    [17,17,17,17,17,10,4], [31,4,4,4,4,4,31], [15,16,16,16,16,16,15],
    [31,4,4,4,4,4,4], [14,17,17,17,17,17,14], [30,17,17,30,20,18,17],
    [17,17,10,4,4,4,4], [4,4,4,4,4,0,4]
]
let banner = bitmap(100, 20 * 8)
for frame in 0..<8 {
    for border in [1, 0] {
        for (letter, rows) in victory.enumerated() {
            for (row, bits) in rows.enumerated() {
                let gold: CGFloat = row < 3 ? 0.94 : 0.69
                let fill = CGColor(red: 1, green: gold, blue: 0.28, alpha: 1)
                let edge = CGColor(red: 0.13, green: 0.06, blue: 0.21, alpha: 1)
                banner.setFillColor(border == 1 ? edge : (frame == letter ? .white : fill))
                for col in 0..<5 where bits & (16 >> col) != 0 {
                    banner.fill(CGRect(x: 3 + letter * 12 + col * 2 - border,
                                       y: (7 - frame) * 20 + 3 + (6-row) * 2 - border,
                                       width: 2 + border * 2, height: 2 + border * 2))
                }
            }
        }
    }
}
try export(banner, name: "victory", width: 100, height: 20, count: 8)
