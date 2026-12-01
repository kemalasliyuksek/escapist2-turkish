"""Validate translations against their English source. It never edits translations.

Usage: uv run python -m tools.check [TABLE ...] [--warnings]
"""

from __future__ import annotations

import re
import sys
from collections import Counter

from tools.common import PC_TABLES, Entry, encode_cell, load_table

PLACEHOLDER = re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*")
MARKUP = re.compile(r"\[[^\]]*\]")
TAG = re.compile(r"<[^>]+>")
# A letter glued to a placeholder breaks the game's token lookup ($ItemToGetı), and a
# suffix after an apostrophe ($ItemToGet'ı) cannot follow vowel harmony for every name.
GLUED = re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*(?:[^\W\x00-\x7f]|'\w)")
# Keyboard markup like [ESC] or [W, A, S, D] is plain text the translator may adapt;
# only engine markup must survive verbatim.
ENGINE_MARKUP = re.compile(r"\[(?:IN|TICON)=[^\]]*\]|\[User\]")
# Letters outside Turkish + ASCII usually mean a typo or a stray character from another
# script; the game font may not even have a glyph for them.
TURKISH_LETTERS = set("abcçdefgğhıijklmnoöprsştuüvyzqwxâîû" "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWXÂÎÛ")


def problems(e: Entry) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    tr = e.tr
    try:
        encode_cell(tr)
    except ValueError as exc:
        errors.append(str(exc))
    if Counter(PLACEHOLDER.findall(e.en)) != Counter(PLACEHOLDER.findall(tr)):
        errors.append(f"placeholders differ: {sorted(PLACEHOLDER.findall(e.en))} vs {sorted(PLACEHOLDER.findall(tr))}")
    if Counter(ENGINE_MARKUP.findall(e.en)) != Counter(ENGINE_MARKUP.findall(tr)):
        errors.append(f"engine markup differs: {ENGINE_MARKUP.findall(e.en)} vs {ENGINE_MARKUP.findall(tr)}")
    if Counter(TAG.findall(e.en)) != Counter(TAG.findall(tr)):
        errors.append(f"rich-text tags differ: {TAG.findall(e.en)} vs {TAG.findall(tr)}")
    foreign = sorted({ch for ch in tr if ch.isalpha() and ch not in TURKISH_LETTERS})
    if foreign:
        errors.append(f"letters outside the Turkish alphabet: {foreign}")
    glued = GLUED.findall(tr)
    if glued:
        errors.append(f"suffix attached to placeholder: {glued}")
    if e.en.count("\\n") != tr.count("\\n"):
        warnings.append(f"line breaks: en={e.en.count(chr(92) + 'n')} tr={tr.count(chr(92) + 'n')}")
    other_markup = set(MARKUP.findall(e.en)) - set(ENGINE_MARKUP.findall(e.en))
    if other_markup and not MARKUP.search(tr):
        warnings.append(f"bracket text dropped: {sorted(other_markup)}")
    if tr != tr.strip() and e.en == e.en.strip():
        warnings.append("leading/trailing whitespace")
    if "  " in tr and "  " not in e.en:
        warnings.append("double space")
    if tr and tr == e.en and re.search(r"[A-Za-z]{3}", tr):
        warnings.append("identical to English")
    return errors, warnings


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_warnings = "--warnings" in sys.argv
    tables = args or PC_TABLES
    n_err = n_warn = done_all = total_all = 0
    for name in tables:
        entries, stale = load_table(name)
        for r in stale:
            print(f"ERROR {name} row {r.row} {r.id}: translation does not match the game text (run extract --sync)")
        n_err += len(stale)
        done = [e for e in entries if e.tr]
        for e in done:
            errors, warnings = problems(e)
            for msg in errors:
                print(f"ERROR {name} row {e.row} {e.id}: {msg}")
            if show_warnings:
                for msg in warnings:
                    print(f"warn  {name} row {e.row} {e.id}: {msg}")
            n_err += len(errors)
            n_warn += len(warnings)
        done_all += len(done)
        total_all += len(entries)
        if args or done:
            print(f"{name:40} {len(done):5}/{len(entries):5}")
    print(f"total {done_all}/{total_all} rows translated, {n_err} errors, {n_warn} warnings")
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
