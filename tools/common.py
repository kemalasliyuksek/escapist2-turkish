"""Shared paths, game discovery and the cell format rules of the game's localization tables."""

from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRANSLATIONS = ROOT / "translations"
WORK = ROOT / "work"
ORIGINAL_DIR = WORK / "original"
DIST_DIR = ROOT / "dist"
SOURCE_DIR = WORK / "source"

GAME_FOLDER = "The Escapists 2"
DATA_FOLDER = "TheEscapists2_Data"

# Game files we patch, relative to the data folder. The UI font is loaded from the
# fonts.dynamic asset bundle, not from the copy inside resources.assets; the bundle sits
# in a per-platform folder (StreamingAssets/Linux/..., StreamingAssets/Windows/...).
ASSETS_FILE = "resources.assets"
FONT_BUNDLE_GLOB = "StreamingAssets/*/AssetBundles/fonts.dynamic"

ORIGINAL_ASSETS = ORIGINAL_DIR / ASSETS_FILE
DIST_ASSETS = DIST_DIR / ASSETS_FILE

# Order matches Localization.LoadDictionarys in Assembly-CSharp. Console-only
# tables (PS4, Switch, Xbone) and unused ones (Cutscenes, GDC) are not loaded on PC.
PC_TABLES = [
    "Localization",
    "LocalizationItems",
    "LocalizationSteam",
    "LocalizationSpeech",
    "LocalizationSpeech_CenterPerks",
    "LocalizationSpeech_WildWest",
    "LocalizationSpeech_Transport_Train",
    "LocalizationSpeech_Transport_Plane",
    "LocalizationSpeech_Transport_Boat",
    "LocalizationSpeech_Space",
    "LocalizationSpeech_POW",
    "LocalizationSpeech_OilRig",
    "LocalizationSpeech_Gulag",
    "LocalizationSpeech_Dictatorship",
    "LocalizationSpeech_Area17",
    "LocalizationSpeech_Tutorial",
    "LocalizationQuests",
    "LocalizationTutorial",
    "LocalizationEditor",
    "Localization_DLC02",
    "LocalizationSpeech_DLC02",
    "Localization_DLC03",
    "LocalizationSpeech_DLC03",
    "Localization_DLC04",
    "LocalizationSpeech_DLC04",
    "Localization_DLC05",
    "LocalizationSpeech_DLC05",
    "Localization_DLC06",
    "LocalizationSpeech_DLC06",
]

ENGLISH_COL = 1
# Turkish replaces the German column, so English stays intact and the game shows
# Turkish when its Steam language is set to German.
TARGET_COL = 2

LINE_SEP = "\r\n"
# The game's English text is copyrighted, so the working files only carry a short hash
# of it; the text itself is read from the player's own game files (work/source).
TSV_HEADER = ["row", "id", "en_sha", "tr"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


# --- locating the game -------------------------------------------------------------


def _steam_roots() -> list[Path]:
    home = Path.home()
    roots = [
        home / ".local/share/Steam",
        home / ".steam/steam",
        home / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
    ]
    for var in ("ProgramFiles(x86)", "ProgramFiles"):
        if os.environ.get(var):
            roots.append(Path(os.environ[var]) / "Steam")
    return roots


def _library_dirs(steam_root: Path) -> list[Path]:
    libraries = [steam_root]
    vdf = steam_root / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        text = vdf.read_text(encoding="utf-8", errors="replace")
        for raw in re.findall(r'"path"\s+"([^"]+)"', text):
            libraries.append(Path(raw.replace("\\\\", "\\")))
    return libraries


def game_data_dir() -> Path:
    """The game's data folder: $E2_GAME_DIR if set, otherwise searched in Steam libraries."""
    if os.environ.get("E2_GAME_DIR"):
        data = Path(os.environ["E2_GAME_DIR"]) / DATA_FOLDER
        if not (data / ASSETS_FILE).exists():
            sys.exit(f"E2_GAME_DIR is set, but {data / ASSETS_FILE} does not exist")
        return data
    for root in _steam_roots():
        for library in _library_dirs(root):
            data = library / "steamapps" / "common" / GAME_FOLDER / DATA_FOLDER
            if (data / ASSETS_FILE).exists():
                return data
    sys.exit(
        "The Escapists 2 was not found in the Steam libraries. Pass the game folder, e.g.\n"
        '  uv run python -m tools.setup "D:\\SteamLibrary\\steamapps\\common\\The Escapists 2"'
    )


def font_bundle(data_dir: Path) -> str:
    """Path of the font bundle relative to data_dir (its folder differs per platform)."""
    found = sorted(p.relative_to(data_dir).as_posix() for p in data_dir.glob(FONT_BUNDLE_GLOB))
    if len(found) != 1:
        sys.exit(f"expected one {FONT_BUNDLE_GLOB} under {data_dir}, found {found}")
    return found[0]


def patched_files(data_dir: Path) -> list[str]:
    return [ASSETS_FILE, font_bundle(data_dir)]


# --- table cells -------------------------------------------------------------------


def decode_cell(raw: str) -> str:
    """Return the text the game displays for a raw table cell (see Localization.LoadCSV).

    The literal two-character sequence ``\\n`` is kept as-is; the game turns it into a
    line break when reading, and the working files keep it so every row stays on one line.
    """
    if len(raw) > 2:
        raw = raw.replace('"', "\b").replace("\b\b", '"').replace("\b", "")
        raw = raw.replace("\u00a0", " ")
    return raw


def encode_cell(text: str) -> str:
    """Inverse of decode_cell for text written by translators."""
    if "\t" in text or "\r" in text or "\n" in text:
        raise ValueError(f"tab or raw line break in cell: {text!r}")
    encoded = text.replace('"', '""')
    if '"' in encoded and len(encoded) <= 2:
        raise ValueError(f"the game cannot represent a quote in a cell this short: {text!r}")
    return encoded


def game_parse(data: str) -> list[list[str]]:
    """Mirror of CVSReader + LoadCSV row handling, used to verify built tables."""
    lines = data.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    rows: list[list[str]] = []
    for line in lines:
        rows.append([decode_cell(c) for c in line.split("\t")])
    return rows


# --- entries -----------------------------------------------------------------------


@dataclass
class Entry:
    row: int
    id: str
    en: str
    tr: str


@dataclass
class TsvRow:
    row: int
    id: str
    en_sha: str
    tr: str


def live_entries(text: str) -> list[Entry]:
    """Rows the game actually loads, mirroring the skip rules of Localization.LoadCSV."""
    lines = text.split(LINE_SEP)
    entries: list[Entry] = []
    first = True
    for row, line in enumerate(lines[1:], start=1):
        cells = line.split("\t")
        key = cells[0].strip()
        if not key:
            continue
        if first:
            first = False
            if key.startswith("OVERRIDE="):
                continue
        if key.lower() == "end":
            break
        en = decode_cell(cells[ENGLISH_COL]) if len(cells) > ENGLISH_COL else ""
        if not en.strip():
            continue
        entries.append(Entry(row, key, en, ""))
    return entries


def join_entries(source: list[Entry], rows: list[TsvRow]) -> tuple[list[Entry], list[TsvRow]]:
    """Attach translations to the game's source rows.

    A translation applies to the source row with the same row number, id and English
    hash. If rows moved (another game build), it falls back to the one source row with
    the same id and hash. Returns every source row (tr empty when untranslated) and the
    translations that matched nothing.
    """
    by_row = {e.row: e for e in source}
    by_key: dict[tuple[str, str], list[Entry]] = {}
    for e in source:
        by_key.setdefault((e.id, text_hash(e.en)), []).append(e)
    entries = {e.row: Entry(e.row, e.id, e.en, "") for e in source}
    stale: list[TsvRow] = []
    for r in rows:
        if not r.tr:
            continue
        src = by_row.get(r.row)
        if src is None or src.id != r.id or text_hash(src.en) != r.en_sha:
            candidates = by_key.get((r.id, r.en_sha), [])
            src = candidates[0] if len(candidates) == 1 else None
        if src is None or entries[src.row].tr:
            stale.append(r)
            continue
        entries[src.row].tr = r.tr
    return [entries[e.row] for e in source], stale


def read_tsv(path: Path) -> list[TsvRow]:
    rows: list[TsvRow] = []
    with path.open(encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    header = lines[0].rstrip("\r").split("\t")
    if header != TSV_HEADER:
        raise ValueError(f"{path}: unexpected header {header}")
    for n, line in enumerate(lines[1:], start=2):
        line = line.rstrip("\r")
        if not line:
            continue
        cells = line.split("\t")
        if len(cells) != 4:
            raise ValueError(f"{path}:{n}: expected 4 columns, got {len(cells)}")
        rows.append(TsvRow(int(cells[0]), cells[1], cells[2], cells[3]))
    return rows


def write_tsv(path: Path, entries: list[Entry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(TSV_HEADER) + "\n")
        for e in entries:
            f.write(f"{e.row}\t{e.id}\t{text_hash(e.en)}\t{e.tr}\n")


def source_entries(name: str) -> list[Entry]:
    path = SOURCE_DIR / f"{name}.txt"
    if not path.exists():
        sys.exit("game text not extracted: run `uv run python -m tools.extract` first")
    return live_entries(path.read_bytes().decode("utf-8"))


def load_table(name: str) -> tuple[list[Entry], list[TsvRow]]:
    """Every source row of a table with its Turkish text, plus unmatched translations."""
    return join_entries(source_entries(name), read_tsv(TRANSLATIONS / f"{name}.tsv"))
