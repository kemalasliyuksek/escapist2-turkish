# The Escapists 2 Turkish translation

Turkish translation of The Escapists 2 (Steam; tested on the native Linux build 5292929,
tools also handle the Windows layout).
Turkish is written into the **German** column of the game's localization tables, so
English stays intact; players select German as the game language in Steam to get Turkish.

## Rules

- Every Turkish string is written by hand, in context. No machine translation and no
  scripted find/replace of words: the same English word may need different Turkish in
  different sentences, speakers or situations. Scripts only extract, validate and pack.
- Follow `docs/glossary.md` for game terms and `docs/style-guide.md` for tone.
- `&`-prefixed ids are random variants of one line: translate each one separately and keep
  them varied.
- Placeholders (`$ItemToGet`, `$name`, ...) are replaced at runtime with names we cannot
  inflect. Build sentences so the placeholder stays in the nominative case; never glue a
  suffix to it (`check` rejects `$ItemToGetı`).
- Keep engine markup verbatim: `[IN=...]`, `[TIC## Copyright

The repository is public. Never commit the game's English text or any game file: the TSVs
carry only a hash of the English (`en_sha`), and the text is read locally from the
player's game into `work/`. Player-facing docs (README.md, CONTRIBUTING.md) are Turkish.

## Layout

- `translations/<Table>.tsv`: working files, columns `row id en_sha tr`. `row` is the line
  index in the original table; do not edit `row`, `id` or `en_sha`. Fill `tr`. Translations
  are licensed CC BY-NC-SA 4.0 (`translations/LICENSE`); tools are MIT.
- `work/review/<Table>.tsv`: local, read-only view with English and Turkish side by side,
  written by `extract`.
- `tools/`: `extract` (save the original game files to `work/original` after checking they
  are not already patched, extract the game text to `work/source`, write the review view;
  `--sync` regenerates the TSVs keeping matching `tr`), `check` (validation only), `build`
  (writes the patched files to `dist/` and verifies them), `install` (copies them into the
  game; `--restore` puts the originals back), `setup` (extract + build + install for
  players).
- The game is found through Steam library folders (Linux, Flatpak, Windows) or
  `E2_GAME_DIR`.
- `tools/fontfix.py`: the game font draws `ı` (U+0131) wrong; build replaces the glyph. The
  UI font is loaded from `StreamingAssets/<Platform>/AssetBundles/fonts.dynamic`, not from
  the copy in `resources.assets`, so both are patched.
- `work/`, `dist/`: generated, not committed.

## Commands

```sh
uv run pytest
uv run python -m tools.extract [--sync]
uv run python -m tools.apply Table batch.tsv   # merge hand-written "row<TAB>tr" lines
uv run python -m tools.check [Table ...] [--warnings]
uv run python -m tools.build
uv run python -m tools.install            # writes into the Steam dir: run outside the sandbox
uv run python -m tools.install --restore
uv run python -m tools.setup [--restore] [GAME_FOLDER]
```
