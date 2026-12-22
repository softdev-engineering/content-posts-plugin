// Contorno de un texto en Plus Jakarta Sans 800, como SVG para extruir en Blender.
// swift letras.swift <fuente.ttf> <TEXTO> <salida.svg>
import CoreText
import Foundation
let a = CommandLine.arguments
let d = (CTFontManagerCreateFontDescriptorsFromURL(URL(fileURLWithPath: a[1]) as CFURL) as! [CTFontDescriptor])[0]
let v = CTFontDescriptorCreateCopyWithVariation(d, 2003265652 as CFNumber, 800) // eje 'wght'
let f = CTFontCreateWithFontDescriptor(v, 1000, nil)
var ch = Array(a[2].utf16), g = [CGGlyph](repeating: 0, count: ch.count)
CTFontGetGlyphsForCharacters(f, &ch, &g, ch.count)
var x: CGFloat = 0, s = ""
func p(_ q: CGPoint) -> String { String(format: "%.1f %.1f", q.x + x, -q.y) }
for var k in g {
  CTFontCreatePathForGlyph(f, k, nil)?.applyWithBlock { e in let q = e.pointee.points
    switch e.pointee.type {
    case .moveToPoint: s += "M" + p(q[0]); case .addLineToPoint: s += "L" + p(q[0])
    case .addQuadCurveToPoint: s += "Q" + p(q[0]) + " " + p(q[1]); case .addCurveToPoint: s += "C" + p(q[0]) + " " + p(q[1]) + " " + p(q[2])
    default: s += "Z" } }
  var w = CGSize(); CTFontGetAdvancesForGlyphs(f, .horizontal, &k, &w, 1); x += w.width + 24
}
try! "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 -1000 \(x) 1200\" width=\"\(x)\" height=\"1200\"><path d=\"\(s)\"/></svg>".write(toFile: a[3], atomically: true, encoding: .utf8)
