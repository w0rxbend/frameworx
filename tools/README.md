# tools

The repo's own machinery: small, standard-library-only Python and one shell script, so they run the
same on a laptop, in pre-commit and on a bare GitHub runner (Python 3.11+, no `pip install`).
Every one of them has a `just` recipe; see `just --list` at the repo root.

| Tool | Recipe | What it does |
|---|---|---|
| [`guard/check_english.py`](guard/check_english.py) | `just guard` | Fails on Cyrillic or a retired project name anywhere in the repo |
| [`catalog/validate.py`](catalog/validate.py) | `just catalog` | Validates every `frames/*/frame.json` against the catalog contract |
| [`catalog/catalog.py`](catalog/catalog.py) | (library) | Loads the frames, knows the lines and their order, answers "which frames build on the Stinger engine?" |
| [`ci/matrix.py`](ci/matrix.py) | `just ci-matrix` | Decides which frames CI rebuilds for a change |
| [`ci/suite_count.py`](ci/suite_count.py) | (in CI) | Fails when `verified.tests` in a `frame.json` is not the number of tests the suite has |
| [`release/package.sh`](release/package.sh) | `just release-zip <slug>` | Builds `<slug>-exports.zip` + `SHA256SUMS`, exactly as a release does |
| [`release/notes.py`](release/notes.py) | `just release-notes <tag>` | Release body: the CHANGELOG section + a download table |

`tools/web3d/` (the GLB exporter for the microsite) and `tools/readme/` have their own owners and docs.

## The English guard

frameworx is English all the way down, including inside the binaries it generates. The guard scans
every file git tracks plus every new file it does not ignore, and fails on:

- Cyrillic in file or directory names;
- Cyrillic in text, and the escaped spellings a plain `grep` misses: JSON/Python `\u` escapes, XML
  character references, STEP `\X2\` strings, DXF `\U+` codes, percent-encoded and `\x`-escaped UTF-8;
- text saved in a legacy 8-bit Cyrillic code page;
- Cyrillic inside binaries: every member of zip-based CAD files (`.FCStd`, `.3mf`), binary STL
  headers, PNG text chunks, the JSON chunk of `.glb` models, embedded UTF-8 strings in anything else;
- a retired project name, matched as a whole word (also inside `snake_case` and `CamelCase`). The
  list lives in [`guard/legacy-names.sha256`](guard/legacy-names.sha256) as salted SHA-256 hashes, so
  the repo never has to spell the old names out. Add one with the one-liner at the top of that file.

```console
$ just guard
frames/<slug>/exports/manifest.json:73:14: escaped cyrillic: "title": "...",
frames/<slug>/exports/assembly/<Name>.FCStd!Document.xml:27:28: legacy name: <String value="..."/>
english guard: FAIL: 2 finding(s) in 2 of 2161 files (1036 MB scanned in ..., legacy-name check on)
```

It spreads the work over every CPU core, so the whole repo (about a gigabyte) takes seconds. Name files or directories to scan
just those (`just guard frames/swift`); a file named explicitly is scanned even if git ignores it, which
is how the release packager checks its own zips. Under GitHub Actions the first findings also show up
as annotations on the pull request.

## The catalog contract

`frames/<slug>/frame.json` feeds the README tables, the microsite and the release notes, so its shape is
a contract. `validate.py` checks required keys and types, that every referenced file (hero, gallery,
downloads) exists inside the frame, value ranges (tagline length, 6 to 12 specs, 6 to 12 gallery images,
`#rrggbb` accents, ISO dates), that the `cli` is a real `[project.scripts]` entry, that the engine wiring
matches the `pyproject.toml` path sources, that lineage points at real frames, and that slugs, packages
and CLIs are unique. Anything named Tiger Beetle must carry the "not affiliated" line in its README.

`just catalog --seed` checks only the seeded keys, for a frame that is still being written.

The lines and their order live in one place, `COLLECTIONS` in `catalog/catalog.py`, and the validator,
the CI matrix and the release notes all read it from there:

| `collection` | Line |
|---|---|
| `shell` | Shell Line |
| `armor` | Armor Line |
| `stinger` | Stinger Line |
| `tiger` | Tiger Line |
| `specials` | Specials |

Counts are never typed in by hand: they come from `frames/*/frame.json` every time.

```sh
python3 tools/catalog/catalog.py count         # how many frames
python3 tools/catalog/catalog.py collections   # id, label and frame count of every line, in order
```

## Which frames CI rebuilds

`ci/matrix.py` turns a change set into the CI matrix:

- a file under `frames/<slug>/` rebuilds that frame (Markdown and `frame.json` do not count: prose and
  metadata cannot move geometry, and the guard job validates them anyway);
- a change to the Stinger engine host rebuilds every frame that has it as a uv path source, transitively;
- a change to `.github/workflows/ci.yml` or `tools/ci/` rebuilds everything;
- pushes to `main`, the weekly schedule and manual runs rebuild all frames (manual runs can name some).

The Shell Line frames (`HEAVY_COLLECTIONS` in `catalog/catalog.py`) go first and get 180 minutes
instead of 90, so the slowest jobs start earliest. The Armor Line runs with the rest: a hosted runner needed 9 to
16 minutes for one of its frames.

When a frame's tests have passed, `ci/suite_count.py` compares their number with `verified.tests` in its `frame.json`.
It reads the pytest report, so it costs nothing, and only that frame's folder, so the sparse checkout is enough.

## Release packaging

`release/package.sh` writes one zip per frame that unpacks into `<slug>/` with the frame's `exports/`,
`README.md`, `frame.json`, `LICENSE` and `LICENSE-HARDWARE`. Only files git knows about go in. Archives
are reproducible (sorted entries, no extra attributes, timestamps pinned to `SOURCE_DATE_EPOCH`, by
default the commit time), integrity-tested, and run through the English guard before `SHA256SUMS` is
written. The release workflow runs exactly this script, then attests every zip.

## Self-tests

```sh
just tools-test   # python3 -m unittest in tools/guard, tools/catalog, tools/ci, tools/release, tools/readme, tools/cad_audit
```

Test fixtures that need Cyrillic build it from code points at run time, so the test files pass the
guard themselves.
