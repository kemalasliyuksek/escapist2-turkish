"""Fix glyphs the game's font draws wrong for Turkish.

EscapistsMobileFont_2016 maps U+0131 (dotless i) to a broken outline that looks like a
mirrored "7". We replace it with the lowercase "i" outline minus its dot.
"""

from __future__ import annotations

import io

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

PATCHED_FONTS = {"EscapistsMobileFont_2016"}


def _contours(glyph: Glyph) -> list[list[tuple[int, int, int]]]:
    contours = []
    start = 0
    for end in glyph.endPtsOfContours:
        contours.append(
            [(*glyph.coordinates[i], glyph.flags[i]) for i in range(start, end + 1)]
        )
        start = end + 1
    return contours


def _stem_of_i(font: TTFont) -> tuple[str, str, list[tuple[int, int, int]]]:
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    i_name, dotless_name = cmap[ord("i")], cmap[0x131]
    i_glyph = glyf[i_name]
    i_glyph.expand(glyf)
    # The stem is the contour whose lowest point sits on the baseline.
    stem = min(_contours(i_glyph), key=lambda c: min(y for _, y, _ in c))
    return i_name, dotless_name, stem


def dotless_i_is_fixed(font_bytes: bytes) -> bool:
    """True if the font already carries our dotless i (i.e. it is a patched copy)."""
    font = TTFont(io.BytesIO(font_bytes))
    _, dotless_name, stem = _stem_of_i(font)
    glyph = font["glyf"][dotless_name]
    if glyph.numberOfContours != 1:
        return False
    return list(glyph.coordinates) == [(x, y) for x, y, _ in stem]


def fix_dotless_i(font_bytes: bytes) -> bytes:
    font = TTFont(io.BytesIO(font_bytes))
    font.recalcTimestamp = False  # keep builds reproducible
    glyf = font["glyf"]
    i_name, dotless_name, stem = _stem_of_i(font)
    new = Glyph()
    new.numberOfContours = 1
    new.coordinates = GlyphCoordinates([(x, y) for x, y, _ in stem])
    new.flags = bytearray(f & 0x01 for _, _, f in stem)  # keep only the on-curve bit
    new.endPtsOfContours = [len(stem) - 1]
    new.program = Program()
    new.program.fromBytecode(b"")
    new.recalcBounds(glyf)
    glyf[dotless_name] = new

    font["hmtx"][dotless_name] = font["hmtx"][i_name]
    # Optional per-size width caches that would still carry the old glyph's widths.
    for tag in ("hdmx", "LTSH"):
        if tag in font:
            del font[tag]

    out = io.BytesIO()
    font.save(out)
    return out.getvalue()
