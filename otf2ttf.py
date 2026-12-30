#!/usr/bin/env python3
"""Approximate cubic CFF outlines with quadratic TrueType curves for ReportLab."""
import sys

from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from cu2qu.pens import Cu2QuPen

MAX_ERROR = 1.0  # max deviation when approximating curves, in font units


def otf_to_ttf(source, dest):
    font = TTFont(source)
    font.sfntVersion = "\x00\x01\x00\x00"  # TrueType flavor
    glyph_order = font.getGlyphOrder()
    glyphs = font.getGlyphSet()
    glyphs_dict = {}
    for name in glyph_order:
        tt_pen = TTGlyphPen(None)
        cu2qu_pen = Cu2QuPen(tt_pen, MAX_ERROR, reverse_direction=True)
        glyphs[name].draw(cu2qu_pen)
        glyphs_dict[name] = tt_pen.glyph()
    glyf = newTable("glyf")
    glyf.glyphOrder = glyph_order
    glyf.glyphs = glyphs_dict
    font["glyf"] = glyf
    for glyph in glyphs_dict.values():
        glyph.recalcBounds(glyf)
    maxp = font["maxp"]
    maxp.tableVersion = 0x00010000
    for attr in ("maxTwilightPoints", "maxStorage", "maxFunctionDefs",
                 "maxInstructionDefs", "maxStackElements",
                 "maxSizeOfInstructions", "maxComponentElements",
                 "maxComponentDepth"):
        if not hasattr(maxp, attr):
            setattr(maxp, attr, 0)
    maxp.maxZones = 1
    maxp.recalc(font)
    font["head"].glyphDataFormat = 0
    if "loca" not in font:
        font["loca"] = newTable("loca")
    for tag in ("CFF ", "VORG"):
        if tag in font:
            del font[tag]
    font.save(dest)
    print("written:", dest)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 otf2ttf.py SOURCE.otf DEST.ttf")
    otf_to_ttf(sys.argv[1], sys.argv[2])
