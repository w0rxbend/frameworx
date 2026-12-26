# tools/readme

The machinery behind the root [`README.md`](../../README.md): its numbers, its lineup tables and its pictures. Nothing in the README's generated parts is typed by hand, so it cannot quietly disagree with the frames.

| Tool | Needs | What it does |
|---|---|---|
| [`gen_table.py`](gen_table.py) | Python 3.11+, stdlib | Rewrites the two generated blocks of the README from `frames/*/frame.json` and the files git sees under `frames/`. `--check` exits 1 if the README is stale |
| [`lineup.py`](lineup.py) | Pillow | Draws [`assets/lineup.webp`](../../assets/lineup.webp) (every frame on one sheet), [`assets/thumbs/<slug>.webp`](../../assets/thumbs) (the table thumbnails) and [`assets/armor.webp`](../../assets/armor.webp) (Griffin 7", bare carbon and armored) |
| [`check_links.py`](check_links.py) | Python 3.11+, stdlib | Checks every relative link, image and `#anchor` in Markdown files, using GitHub's anchor rules |
| [`readme_data.py`](readme_data.py) | stdlib | Shared by all of the above: the lines (in the catalog's order) with the README's words for each, the frame list, the repo's real numbers |

```sh
python3 tools/readme/gen_table.py            # refresh the README after changing a frame.json, adding a frame or re-exporting
python3 tools/readme/gen_table.py --check    # CI-friendly: exit 1 and print a diff when the README is stale
python3 tools/readme/check_links.py          # README.md + CHANGELOG.md; or name any Markdown files
cd frames/dart && uv run --frozen python ../../tools/readme/lineup.py    # any frame venv has Pillow
python3 -m unittest discover -s tools/readme -t tools/readme              # self-tests
```

## The generated blocks

`gen_table.py` only touches what sits between these marker pairs in the README, and leaves every other line alone:

| Markers | Becomes | From |
|---|---|---|
| `<!-- stats:start -->` / `<!-- stats:end -->` | the numbers band: frames, lines, tests, frame checks, printed parts, generated files, plus a fine-print line with lines of Python and export counts by type | `frame.json` `verified` (tests, `N/N frame checks` or `N/N checks:`, `N/N printed parts`), and the files git tracks or would track under `frames/` |
| `<!-- frames:start -->` / `<!-- frames:end -->` | one heading, pitch and table per line: thumbnail, name and size, role, 3D page and zip links, wheelbase, tagline, checks and tests | `frame.json`: `display_name`, `role`, `wheelbase_mm`, `tagline`, `collection`, `verified` |

A frame whose `verified` block is still pending shows "pending" in its row and is left out of the totals, with a note saying how many are missing. "Printed parts" counts `N/N printed parts`, `N/N small printed parts` (Coral) and `N/N TPU parts`. An Armor Line frame checks its prints inside its one count (`144/144 checks: ...`), so there the number of designs comes from the spec "Printed shell".

Which lines exist, their labels and their order (Shell Line, Armor Line, Stinger Line, Tiger Line, Specials) come from `COLLECTIONS` in [`tools/catalog/catalog.py`](../catalog/catalog.py), the same list the validator, the CI matrix and the release notes read. `readme_data.py` adds only the README's words: each line's pitch, its few words for the lineup picture, and the story order of the frames inside it (`_COPY`). A new frame needs nothing here: it is placed in its `collection` after the listed frames, by size. Add it to the line's `order` if it belongs somewhere specific in the story. A new line needs its pitch in `_COPY`; a self-test fails until it has one.

The hand-written prose outside the blocks still names the counts in words ("Twenty-eight FPV drone frames", "Five lines, twenty-eight frames", "all twenty-eight frames" in the lineup's alt text). `number_word()` spells them, and a self-test fails when the README's words fall behind `frame.json`, so adding a frame means touching those three phrases too.

## The pictures

`lineup.py` uses, per frame, the transparent hero cutout that `tools/web3d` makes for the microsite (`site/public/cutouts/<slug>.webp`, rendered by the frame's own renderer), or the frame's own `exports/renders/hero.png` when there is no cutout. Type is Inter and JetBrains Mono from `site/node_modules` when the site's dependencies are installed (`npm ci` in `site/`), with DejaVu and then Pillow's own font as fallbacks; `--sans` and `--mono` take any font file.

- **The sheet** is 2400 px wide, five tiles to a row, one block per line; a line that leaves tiles free at the end of its last row gets a card there (the Tiger Line's honest label, then the receipts in the last line, or a full-width band when no tile is free). With twenty-eight frames it is 2400 x 3292 px and about 0.4 MB.
- **The armor picture** puts Griffin 7"'s two story layers from `tools/web3d` (`site/public/cutouts/layers/griffin/skeleton.webp` and `armored.webp`) side by side, cropped with one box so the armor sits exactly on its skeleton. Its captions are true of every Armor Line frame. `--no-armor` skips it.

Regenerate the pictures after a frame's hero render or story layers change, a frame is added, or a `frame.json` name, size, wheelbase or accent changes. The sheet's "receipts" card uses the same numbers as the stats block, so refresh both together:

```sh
(cd frames/dart && uv run --frozen python ../../tools/readme/lineup.py) && python3 tools/readme/gen_table.py
```

The banners, [`assets/banner.svg`](../../assets/banner.svg) (dark) and [`assets/banner-light.svg`](../../assets/banner-light.svg) (light), are hand-assembled SVG with CSS-only motion that stops under `prefers-reduced-motion`. The lettering is Inter and JetBrains Mono (SIL Open Font License 1.1) converted to outlines, and the drawing is Swift 7"'s real `plate_5mm_x1.dxf` and `deck_2mm_x1.dxf`, traced 1:1 in millimetres. They are not regenerated by any script; edit them by hand.

## In CI

The guard job in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) runs `gen_table.py --check` and these self-tests (with the other tool suites, as `just tools-test` does locally); lychee checks the README's links offline. All of it is stdlib only and takes a few seconds. `--check` needs the full checkout (it counts files under `frames/`) and the self-tests need `tools/catalog/`, both of which the guard job has. To run the link check by hand:

```sh
python3 tools/readme/check_links.py
```
