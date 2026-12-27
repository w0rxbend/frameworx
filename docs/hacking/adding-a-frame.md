# Adding a frame

Everything a new `frames/<slug>/` needs before it can be merged: the folder layout, the `frame.json` catalog entry (and the validator that enforces it), tests, how CI picks it up, the README every frame carries, and how it reaches the microsite and the release.

## The folder

```
frames/<slug>/
  README.md          the frame's page, on GitHub and on the microsite
  frame.json         the catalog entry (below)
  pyproject.toml     a uv project: Python 3.12, its CLI under [project.scripts]
  uv.lock            committed: CI runs `uv sync --frozen`
  src/<package>/     the code
  tests/             pytest
  exports/           generated, committed: cnc/ print/ assembly/ renders/ analysis/ manifest.json GALLERY.md
```

Rules the tooling enforces:

- `<slug>` is lowercase kebab-case and is the folder name (`tiger-beetle-v2`).
- `<package>` is a valid Python package name and `src/<package>/__init__.py` exists (`tigerbeetle_v2`).
- The CLI named in `frame.json` is a `[project.scripts]` entry of `pyproject.toml`.
- A frame on the engine depends on it through a uv path source, `stinger = { path = "../stinger", editable = true }`, and declares `"engine": "stinger"`. A standalone frame has no path sources.
- `uv.lock` exists. Run `uv lock` after creating the project.

## `frame.json`

The catalog entry. The README generator, the microsite and the release packager read it; `python3 tools/catalog/validate.py` (or `just catalog`) checks it, and CI runs that on every change.

### Seed keys (required from the first commit)

| Key | Type | Example | Rule |
|---|---|---|---|
| `slug` | string | `"swift"` | equals the folder name |
| `name` | string | `"Swift"` | |
| `size_label` | string | `"7\""` | |
| `display_name` | string | `"Swift 7\""` | should be `name` + space + `size_label` (a warning otherwise); unique across frames |
| `size_in` | number | `7` | positive |
| `props_in` | number | `7` | positive |
| `wheelbase_mm` | number | `290` | positive |
| `collection` | string | `"shell"` | one of `shell`, `armor`, `stinger`, `tiger`, `specials` (the list, and its order, live in `COLLECTIONS` in `tools/catalog/catalog.py`) |
| `engine` | string | `"standalone"` | one of `standalone`, `stinger` (runs on the engine), `engine` (hosts it: only Stinger) |
| `package` | string | `"swift"` | unique |
| `cli` | string | `"swift"` | unique; a `[project.scripts]` entry |
| `role` | string | `"7-inch shell, camera-drone style"` | a short class line |
| `summary` | string | one or two sentences | |
| `hero` | string | `"exports/renders/hero.png"` | a file inside the frame folder |

### Enrichment keys (required before release)

| Key | Type | Rule |
|---|---|---|
| `tagline` | string | at most 60 characters |
| `highlights` | list of strings | 3 to 5 short factual bullets |
| `specs` | object, string to string | 6 to 12 entries, e.g. `"Wheelbase": "290 mm"` |
| `accent` | string | `#rrggbb`, the frame's accent colour from its render palette |
| `materials` | list of strings | at least one |
| `gallery` | list of `{"file", "caption"}` | 6 to 12 images, each file must exist |
| `downloads` | object | keys among `cnc`, `print`, `assembly`; each a non-empty list of files that exist (warning if outside `exports/`, since only `exports/` ships in the release zip) |
| `lineage` | list of `{"slug", "relation"}` | each slug a real frame, never itself |
| `verified` | object | exactly `checks` (string), `tests` (non-negative integer), `date` (`YYYY-MM-DD`, not in the future) |
| `tags` | list of strings | lowercase kebab-case |

Run `python3 tools/catalog/validate.py --seed <slug>` while the frame is a draft, and without `--seed` before you open the pull request. A real, complete example is [`frames/swift/frame.json`](../../frames/swift/frame.json).

> [!IMPORTANT]
> Every value in `frame.json` must be true and sourced: from the code, the manifest, the analysis output or the README. `specs` and `highlights` appear on the microsite in very large type. A wrong number there is a very loud wrong number.

## Tests

Each frame has its own `tests/`, run by `pytest` from the frame folder. At minimum, a new frame needs tests that:

- run every frame check and every printed-part check, and fail if any fails (`test_every_frame_check_passes`, a parametrised `test_accessory`);
- check that installed printed parts do not clash;
- check the exports: DXFs hold only arcs, lines and circles (`test_dxf_holds_only_arcs_and_lines`), STLs are closed meshes lying on the bed;
- assert the design decisions the README claims. If the README says "the smallest round wheelbase whose props clear the body", there should be a test with that name.

Engine designs add a `conftest.py` that imports the package first, so the engine is configured before any test module imports it:

```python
"""Importing the design first configures the engine; every test module can then import it in any order."""

import dart  # noqa: F401
```

Tests render under VTK, so run them under a display: `xvfb-run -a uv run --frozen pytest -q`, or `just test <slug>`.

## CI picks it up by itself

There is no list of frames to edit. `tools/ci/matrix.py` discovers every `frames/*/frame.json`, and on a pull request it builds:

- every frame whose files changed (Markdown changes excepted: docs never change geometry);
- every frame that builds on a changed frame, transitively (so a change to `frames/stinger` rebuilds all eight engine designs);
- everything, if the CI itself changed.

Each frame job does `uv sync --frozen`, `ruff check`, `<cli> check`, then `pytest` under `xvfb-run`. Frames in the `shell` collection are treated as **heavy**: they start first and get a 180 minute timeout, against 90 for the rest. The Armor Line runs with the rest: a hosted runner needed 9 to 16 minutes for a whole Armor job. Details in [CI/CD](../project/ci-cd.md).

## The README

Every frame README follows the same arc, so a reader who knows one knows them all. Use an existing one as the template: [Swift](../../frames/swift/README.md) for a shell frame, [Griffin](../../frames/griffin/README.md) for an armored one, [Dart](../../frames/dart/README.md) for an engine design, [Longbow](../../frames/longbow/README.md) for a standalone open frame.

1. **Title and hero render.** `# Name Size`, then `exports/renders/hero.png`.
2. **One paragraph:** what it is and what it is for.
3. **At a glance:** a table of the numbers that matter (wheelbase, props, motors, stack, video, battery, carbon mass, printed mass).
4. **Why it looks the way it does:** the design decisions, each with its reason.
5. **What it carries:** the gear envelopes, with sources where they came from a datasheet.
6. **How strong:** the arm study or FEA results, with the assumptions stated.
7. **What the checks cover**, and **what is not verified.** The second list is not optional.
8. **What to order:** carbon cut list, hardware, printed parts, from the manifest.
9. **Printing and cutting notes**, then **assembly**, in order.
10. **Safety:** props off on the bench, battery care, local rules. One short paragraph, no lecture.
11. **Rebuild it:** the exact commands, with honest timings.
12. **What is in `exports/`**, and the **licence** line.

Rules for every README:

- English only. No Cyrillic, and no transliterated words either. The [English guard](cli-reference.md#repository-tools) checks text, file names and binaries.
- Every number from the code or the outputs. If you cannot source it, leave it out or label it as an assumption.
- Images are relative (`exports/renders/...`) and must exist.
- If the frame is based on someone else's product, say so plainly, do not use their photos or logos, and add a non-affiliation line. The validator enforces this for the Tiger Beetle reconstruction.

## Exports and renders

Commit the generated `exports/`. Reviewers read the diff of `manifest.json` to see which numbers moved, and the release zips are built from what is committed. Regenerate everything in one go:

```sh
just export <slug>
just render <slug>
```

## The microsite and the release

Both pick the new frame up without configuration:

- **Microsite.** The Pages workflow rebuilds the site whenever a frame's `README.md`, `frame.json` or renders change. Frame pages are generated from those files.
- **Release.** `tools/release/package.sh --all` packages every frame in the catalog into `<slug>-exports.zip` on the next tag.

## Checklist

- [ ] `uv sync --frozen` works from a fresh clone (the lock is committed).
- [ ] `just check <slug>`: all checks pass.
- [ ] `just test <slug>`: all tests pass, and `python3 tools/ci/suite_count.py <slug>` finds as many as `verified.tests` states.
- [ ] `just lint <slug>` and `just guard frames/<slug>` are clean.
- [ ] `python3 tools/catalog/validate.py <slug>` passes the full contract.
- [ ] `exports/` and `exports/renders/` regenerated and committed.
- [ ] README complete, including what is not verified.
- [ ] Added to the comparison tables in [Choosing a frame](../choosing-a-frame.md) and to the lineage in the [Introduction](../introduction.md#the-family-tree) (docs pull request, or ask in yours).
