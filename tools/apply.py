"""Merge hand-written translations into a working file.

The batch file has one `row<TAB or space>turkish text` line per translation; blank lines and lines
starting with `#` are ignored. This only copies text that was written by hand.
Usage: uv run python -m tools.apply TABLE BATCH_FILE
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from tools.common import TRANSLATIONS, load_table, write_tsv

LINE = re.compile(r"^(\d+)[\t ](.*)$")


def main() -> None:
    table, batch = sys.argv[1], Path(sys.argv[2])
    path = TRANSLATIONS / f"{table}.tsv"
    entries, stale = load_table(table)
    if stale:
        sys.exit(f"{table}: {len(stale)} translations do not match the game text; run extract --sync first")
    by_row = {e.row: e for e in entries}
    updated = 0
    for n, line in enumerate(batch.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        match = LINE.match(line)
        if not match:
            sys.exit(f"{batch}:{n}: expected 'row<TAB or space>text'")
        row, text = match.groups()
        entry = by_row.get(int(row))
        if entry is None:
            sys.exit(f"{batch}:{n}: row {row} is not a translatable row of {table}")
        entry.tr = text
        updated += 1
    write_tsv(path, entries)
    print(f"{table}: {updated} rows updated")


if __name__ == "__main__":
    main()
