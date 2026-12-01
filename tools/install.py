"""Install the built files from dist/ into the game, or put the originals back.

Usage: uv run python -m tools.install [--restore]
"""

from __future__ import annotations

import json
import shutil
import sys

from tools.common import DIST_DIR, ORIGINAL_DIR, WORK, game_data_dir, patched_files, sha256

INSTALLED_LOCK = WORK / "installed.json"
ORIGINAL_HASHES = ORIGINAL_DIR / "hashes.json"


def main(restore: bool = False) -> None:
    if not ORIGINAL_HASHES.exists():
        sys.exit("run `uv run python -m tools.extract` first")
    data_dir = game_data_dir()
    original = json.loads(ORIGINAL_HASHES.read_text())
    installed = json.loads(INSTALLED_LOCK.read_text()) if INSTALLED_LOCK.exists() else {}
    files = patched_files(data_dir)

    # Refuse before touching anything if a game file is neither ours nor the original.
    for rel in files:
        if rel not in original:
            sys.exit(f"no saved original for {rel}: run `uv run python -m tools.extract` first")
        current = sha256(data_dir / rel)
        if current not in (original[rel], installed.get(rel)):
            sys.exit(
                f"{data_dir / rel} is neither the original nor our last install; the game was "
                "probably updated.\nDelete the work and dist folders and run setup again."
            )
        source = (ORIGINAL_DIR if restore else DIST_DIR) / rel
        if not source.exists():
            sys.exit(f"missing {source}: run tools.extract / tools.build first")
        if restore and sha256(source) != original[rel]:
            sys.exit(f"{source} was modified after it was saved")

    for rel in files:
        source = (ORIGINAL_DIR if restore else DIST_DIR) / rel
        shutil.copyfile(source, data_dir / rel)
        installed[rel] = sha256(data_dir / rel)
        print(f"{'restored' if restore else 'installed'} {rel}")

    if restore:
        INSTALLED_LOCK.unlink(missing_ok=True)
    else:
        INSTALLED_LOCK.write_text(json.dumps(installed, indent=2) + "\n")


if __name__ == "__main__":
    main(restore="--restore" in sys.argv)
