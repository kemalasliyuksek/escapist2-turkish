"""Write the Turkish translations into the German column and produce the patched files in dist/.

Rows without a Turkish translation fall back to English, so a partial build never shows
German text. Usage: uv run python -m tools.build
"""

from __future__ import annotations

import sys

import UnityPy

from tools.common import (
    DIST_ASSETS,
    DIST_DIR,
    ENGLISH_COL,
    LINE_SEP,
    ORIGINAL_ASSETS,
    ORIGINAL_DIR,
    PC_TABLES,
    TARGET_COL,
    Entry,
    decode_cell,
    encode_cell,
    font_bundle,
    game_parse,
    load_table,
)
from tools.fontfix import PATCHED_FONTS, fix_dotless_i


def patch_table(text: str, entries: list[Entry]) -> str:
    lines = text.split(LINE_SEP)
    for e in entries:
        cells = lines[e.row].split("\t")
        if cells[0].strip() != e.id:
            raise ValueError(f"row {e.row}: id mismatch {cells[0]!r} != {e.id!r}")
        if decode_cell(cells[ENGLISH_COL]) != e.en:
            raise ValueError(f"row {e.row} ({e.id}): English text differs from source")
        while len(cells) <= TARGET_COL:
            cells.append("")
        cells[TARGET_COL] = encode_cell(e.tr) if e.tr else cells[ENGLISH_COL]
        lines[e.row] = "\t".join(cells)
    return LINE_SEP.join(lines)


def patch_fonts(env) -> int:
    fixed = 0
    for obj in env.objects:
        if obj.type.name != "Font":
            continue
        data = obj.read()
        if data.m_Name in PATCHED_FONTS and len(data.m_FontData):
            data.m_FontData = list(fix_dotless_i(bytes(data.m_FontData)))
            data.save()
            fixed += 1
    return fixed


def build_font_bundle() -> None:
    rel = font_bundle(ORIGINAL_DIR)
    env = UnityPy.load(str(ORIGINAL_DIR / rel))
    if patch_fonts(env) != len(PATCHED_FONTS):
        sys.exit(f"{rel}: font not found")
    out = DIST_DIR / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(env.file.save(packer="original"))
    print(f"built {out}")


def expected_text(e: Entry) -> str:
    return e.tr if e.tr else e.en


def main() -> None:
    if not ORIGINAL_ASSETS.exists():
        sys.exit("run `uv run python -m tools.extract` first")
    tables = {}
    for name in PC_TABLES:
        tables[name], stale = load_table(name)
        if stale:
            print(f"WARNING {name}: {len(stale)} translations do not match this game version and stay English")

    env = UnityPy.load(str(ORIGINAL_ASSETS))
    done = set()
    fonts_fixed = patch_fonts(env)
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        if data.m_Name not in tables:
            continue
        data.m_Script = patch_table(data.m_Script, tables[data.m_Name])
        data.save()
        done.add(data.m_Name)
    if fonts_fixed != len(PATCHED_FONTS):
        sys.exit(f"resources.assets: expected {len(PATCHED_FONTS)} font(s), fixed {fonts_fixed}")
    build_font_bundle()
    if done != set(PC_TABLES):
        sys.exit(f"tables not patched: {sorted(set(PC_TABLES) - done)}")

    DIST_ASSETS.parent.mkdir(parents=True, exist_ok=True)
    DIST_ASSETS.write_bytes(env.file.save())

    # Re-read the written file and parse it the way the game does.
    check = UnityPy.load(str(DIST_ASSETS))
    translated = total = 0
    for obj in check.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        if data.m_Name not in tables:
            continue
        rows = game_parse(data.m_Script)
        for e in tables[data.m_Name]:
            got = rows[e.row][TARGET_COL].replace("\\n", "\n")
            want = expected_text(e).replace("\\n", "\n")
            if got != want:
                sys.exit(f"verify failed: {data.m_Name} row {e.row} ({e.id}): {got!r} != {want!r}")
            total += 1
            translated += bool(e.tr)
    print(f"built {DIST_ASSETS} ({translated}/{total} rows translated)")


if __name__ == "__main__":
    main()
