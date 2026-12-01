"""Copy the pristine game files we patch and extract the game's text from them.

Usage: uv run python -m tools.extract [--sync]

It also writes work/review/<Table>.tsv with the English and Turkish text side by side, for
reading only (edit translations/*.tsv or use tools.apply).

--sync also regenerates translations/*.tsv from the game text (for translators, after a
game update); translations whose row id and English text are unchanged are kept.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import UnityPy

from tools.common import (
    ASSETS_FILE,
    ORIGINAL_ASSETS,
    ORIGINAL_DIR,
    PC_TABLES,
    SOURCE_DIR,
    TARGET_COL,
    WORK,
    TRANSLATIONS,
    game_data_dir,
    game_parse,
    join_entries,
    load_table,
    patched_files,
    read_tsv,
    sha256,
    source_entries,
    write_tsv,
)
from tools.fontfix import PATCHED_FONTS, dotless_i_is_fixed

ORIGINAL_HASHES = ORIGINAL_DIR / "hashes.json"


def read_tables(path: Path) -> dict[str, str]:
    tables = {}
    for obj in UnityPy.load(str(path)).objects:
        if obj.type.name == "TextAsset":
            data = obj.read()
            if data.m_Name in PC_TABLES:
                tables[data.m_Name] = data.m_Script
    return tables


def assets_look_patched(path: Path) -> bool:
    """True if most Turkish lines of the main table are already in the German column."""
    rows = game_parse(read_tables(path).get("Localization", ""))
    translated = [r for r in read_tsv(TRANSLATIONS / "Localization.tsv") if r.tr]
    hits = sum(
        1 for r in translated if r.row < len(rows) and len(rows[r.row]) > TARGET_COL and rows[r.row][TARGET_COL] == r.tr
    )
    return hits > len(translated) // 2


def bundle_looks_patched(path: Path) -> bool:
    for obj in UnityPy.load(str(path)).objects:
        if obj.type.name == "Font":
            data = obj.read()
            if data.m_Name in PATCHED_FONTS and len(data.m_FontData):
                return dotless_i_is_fixed(bytes(data.m_FontData))
    sys.exit(f"{path}: font {sorted(PATCHED_FONTS)} not found")


def snapshot_original() -> None:
    """Copy the unmodified game files to work/original once, refusing patched copies."""
    data_dir = game_data_dir()
    hashes = json.loads(ORIGINAL_HASHES.read_text()) if ORIGINAL_HASHES.exists() else {}
    for rel in patched_files(data_dir):
        target = ORIGINAL_DIR / rel
        if target.exists() and rel in hashes:
            continue
        source = target if target.exists() else data_dir / rel
        looks_patched = assets_look_patched if rel == ASSETS_FILE else bundle_looks_patched
        if looks_patched(source):
            sys.exit(
                f"{source} already contains the Turkish patch, so it cannot serve as the "
                "original.\nRestore the original files with Steam (Properties > Installed "
                "Files > Verify integrity of game files), delete the work folder and run again."
            )
        if source != target:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            print(f"saved original: {rel}")
        hashes[rel] = sha256(target)
    ORIGINAL_HASHES.write_text(json.dumps(hashes, indent=2) + "\n")


def extract_sources() -> None:
    tables = read_tables(ORIGINAL_ASSETS)
    missing = set(PC_TABLES) - set(tables)
    if missing:
        sys.exit(f"tables not found in {ASSETS_FILE}: {sorted(missing)}")
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    for name in PC_TABLES:
        (SOURCE_DIR / f"{name}.txt").write_bytes(tables[name].encode("utf-8"))


def sync_translations() -> None:
    for name in PC_TABLES:
        path = TRANSLATIONS / f"{name}.tsv"
        rows = read_tsv(path) if path.exists() else []
        entries, stale = join_entries(source_entries(name), rows)
        for r in stale:
            print(f"WARNING {name} row {r.row} ({r.id}): source changed, translation dropped: {r.tr!r}")
        write_tsv(path, entries)
        print(f"{name:40} {len(entries):5} rows")


def write_review() -> None:
    review = WORK / "review"
    review.mkdir(parents=True, exist_ok=True)
    for name in PC_TABLES:
        entries, _ = load_table(name)
        with (review / f"{name}.tsv").open("w", encoding="utf-8", newline="\n") as f:
            f.write("row\tid\ten\ttr\n")
            for e in entries:
                f.write(f"{e.row}\t{e.id}\t{e.en}\t{e.tr}\n")


def main() -> None:
    snapshot_original()
    extract_sources()
    if "--sync" in sys.argv:
        sync_translations()
    write_review()


if __name__ == "__main__":
    main()
