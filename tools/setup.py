"""One command for players: save the originals, build the patch and install it.

Usage:
  uv run python -m tools.setup [GAME_FOLDER]            install the Turkish patch
  uv run python -m tools.setup --restore [GAME_FOLDER]  put the original files back

GAME_FOLDER is only needed when the game is not in a Steam library we can find.
"""

from __future__ import annotations

import os
import sys

from tools import build, extract, install


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        os.environ["E2_GAME_DIR"] = args[0]
    if "--restore" in sys.argv:
        install.main(restore=True)
        return
    extract.main()
    build.main()
    install.main()
    print("\nDone. In Steam: The Escapists 2 > Properties > General > Language > Deutsch.")


if __name__ == "__main__":
    main()
