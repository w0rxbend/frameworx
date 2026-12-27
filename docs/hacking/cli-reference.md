# CLI reference

Every command, flag, environment variable and `just` recipe, for all twenty-eight frames. The frames come in three CLI flavours (engine frames, standalone frames, where the Armor Line has one command more, and the Tiger Beetle reconstruction), and this page spells out exactly how they differ.

## Which CLI is which

Every frame installs one console script, named in its `pyproject.toml` and in `frame.json` (`cli`). Run it from the frame's folder with `uv run --frozen <cli> <command>`.

| Line | Frame | Folder | CLI | Flavour |
|---|---|---|---|---|
| Shell | Pebble 5" | `frames/pebble` | `pebble` | standalone |
|  | Pearl 5" | `frames/pearl` | `pearl` | standalone |
|  | Droplet 7" | `frames/droplet` | `droplet` | standalone |
|  | Stingray 7" | `frames/stingray` | `stingray` | standalone |
|  | Swift 7" | `frames/swift` | `swift` | standalone |
| Armor | Griffin 7" | `frames/griffin` | `griffin` | standalone |
|  | Badger 7" | `frames/badger` | `badger` | standalone |
|  | Mirage 7" | `frames/mirage` | `mirage` | standalone |
|  | Vulcan 7" | `frames/vulcan` | `vulcan` | standalone |
|  | Blizzard 7" | `frames/blizzard` | `blizzard` | standalone |
|  | Hawk 7" | `frames/hawk` | `hawk` | standalone |
|  | Fastback 7" | `frames/fastback` | `fastback` | standalone |
|  | Comet 7" | `frames/comet` | `comet` | standalone |
|  | Eagle 7" | `frames/eagle` | `eagle` | standalone |
|  | Valkyrie 7" | `frames/valkyrie` | `valkyrie` | standalone |
| Stinger | Stinger 5" | `frames/stinger` | `stinger` | engine |
|  | Hornet 5" | `frames/hornet` | `hornet` | engine |
|  | Dart 5" | `frames/dart` | `dart` | engine |
|  | Raptor 7" | `frames/raptor` | `raptor` | engine |
|  | Orb 7" | `frames/orb` | `orb` | engine |
| Tiger | Tiger Beetle 7" | `frames/tiger-beetle` | `tigerbeetle` | reconstruction |
|  | Tigerbee 5" | `frames/tigerbee` | `tigerbee` | engine |
|  | Tiger Beetle V2 6" HD | `frames/tiger-beetle-v2` | `tigerbeetle-v2` | engine |
|  | Tigerbee 7" LR | `frames/tigerbee-lr` | `tigerbee-lr` | engine |
| Specials | Swan 3.5" | `frames/swan` | `swan` | standalone |
|  | Coral 5" | `frames/coral` | `coral` | standalone |
|  | Apex 5" | `frames/apex` | `apex` | standalone |
|  | Longbow 7.5" | `frames/longbow` | `longbow` | standalone |

## Engine frames

```
<cli> {check,export,render,all,analyse} [--out DIR] [--no-freecad]
```

| Command | Does | Exit code |
|---|---|---|
| `check` | frame checks, then each printed part's checks, then a clash check of every installed part against every other, then the dressed-quad checks (joints, screws, what a crash reaches first); prints `ALL CHECKS PASSED` or `SOME CHECKS FAILED` | 1 if any check failed |
| `export` | writes `exports/`: DXF + STEP + STL per carbon part, STL + 3MF + STEP per printed part, the frame and complete assemblies, `manifest.json` with every check result, and the `.FCStd` if FreeCAD is found. Computes the checks itself | 1 if any check failed (the files are still written, and the manifest says `all_checks_passed: false`) |
| `render` | writes `exports/renders/*.png` and `exports/GALLERY.md`, and prints how many pictures it made | 0 |
| `all` | `export`, then `render` | 1 if any check failed |
| `analyse` | the arm's beam model; then, if `gmsh` and `scikit-fem` import, the FEA with two stress plots. Writes `exports/analysis/analysis.json` | 0 |

| Flag | Default | Meaning |
|---|---|---|
| `--out DIR` | the frame's `exports/` | where to write |
| `--no-freecad` | off | skip the `.FCStd` even if FreeCAD is installed |

Behaviours worth knowing:

- **`render` and `analyse` find their own display.** If `DISPLAY` is unset and `xvfb-run` is on the `PATH`, they re-run themselves once under `xvfb-run -a -s "-screen 0 1600x1200x24"`. The guard variable `STINGER_XVFB` stops it looping.
- **The FEA is optional.** If `gmsh` or `scikit-fem` fail to import (gmsh needs the system's `libGLU`), you get `finite-element check skipped: <reason>` and the beam model still runs.
- **`--help`** works and lists the choices. An unknown command is an argparse error (exit 2).

## Standalone frames

```
<cli> [check|analyse|export|render|all]              # Shell Line, Specials
<cli> [check|service|analyse|export|render|all]      # Armor Line
```

The command is the first argument; with none, it is `check`.

| Command | Does |
|---|---|
| `check` | frame checks, each printed part's checks (one summary line per part, failures in full), the printed-part clash check, and on the Shell Line the joint and skin checks, with the arms' first mode printed last as `OPEN`. On the Armor Line four sections, 143 or 144 rows and a total. Exit 1 if anything failed |
| `service` | Armor Line only: what every job on the finished aircraft costs in screws, nuts, plugs and tools, against its limit, and what stands in the camera's picture |
| `analyse` | prints the frame's studies (wheelbase, arm, bridges; Armor Line: the arm on its root spring and what breaks its joint; Longbow: the box-beam study and the balance; Coral: layout, arm and layers). `export` writes the same tables to `exports/analysis/` |
| `export` | writes `exports/` and the manifest, then the `.FCStd` if `FREECAD_APPRUN` is set; prints a one-line summary (Armor Line: `exported; carbon <g> g, prints <g> g, hardware <g> g`; Coral: `exported; printed frame <g> g; FreeCAD: ...`) |
| `render` | writes `exports/renders/*.png` and `exports/GALLERY.md` |
| `all` | `check`; **if it fails, stops with exit 1**; otherwise the rest in one process, sharing the slow geometry |

The Armor Line's ten `__main__.py` files are one text but for the frame's name, and a test keeps them so. Coral's is Swift's shape without a skin group (its stance rows are among its frame checks), and its check ends with `accessory clashes: none`.

Behaviours worth knowing:

- **No automatic virtual display.** Wrap `render` (and `export`, which renders nothing but builds the FreeCAD document under `xvfb-run` itself) on a headless machine: `xvfb-run -a uv run --frozen swift render`.
- **No flags.** Output always goes to the frame's own `exports/`.
- **An unknown command does nothing and exits 0** on the Shell Line and the Specials. `swift nonsense` is not an error. Type carefully in scripts. The Armor Line prints its usage and exits 2.
- **The Armor Line's 3D studies are not in the CLI.** They live in `frames/<slug>/studies/` and are run with extra packages: `uv run --frozen --with gmsh==5.0.0 --with scikit-fem==12.0.2 --with pypardiso==0.4.7 python studies/arm_fea.py`, about a quarter of an hour.

## The Tiger Beetle reconstruction

```
tigerbeetle {trace,check,export,render,all} [--out DIR] [--no-freecad]
```

Like the engine CLI, with one extra and one missing:

| Command | Does |
|---|---|
| `trace` | re-reads the two scans in `references/` and rewrites `src/tigerbeetle/data/reconstruction.json` (about 5 minutes) |
| `check`, `export`, `render`, `all` | as on the engine; `render` also draws the model over both scans and prints the fit |
| (no `analyse`) | the reconstruction is not sized by calculation |

Its render re-runs under `xvfb-run` the same way, guarded by `TB_XVFB`. It finds FreeCAD with the engine's `find_freecad()`, so it reads `FREECAD_CMD`.

## Environment variables

| Variable | Read by | Meaning |
|---|---|---|
| `FREECAD_CMD` | engine frames, Tiger Beetle | the command that starts FreeCAD, split like a shell would (`"xvfb-run -a /opt/freecad/AppRun freecad"`). If unset, the first of `freecad`, `FreeCAD`, `freecadcmd`, `FreeCADCmd` on the `PATH` |
| `FREECAD_APPRUN` | standalone frames, `just export` | path to an extracted FreeCAD AppImage's `AppRun`. Must exist, or the export records `{"skipped": "set FREECAD_APPRUN to a FreeCAD AppRun to build the .FCStd"}` in the manifest |
| `DISPLAY` | every renderer | if unset, engine frames re-run under `xvfb-run` |
| `STINGER_XVFB`, `TB_XVFB` | engine frames, Tiger Beetle | internal: set on the re-run under `xvfb-run` so it happens once |
| `MPLBACKEND` | matplotlib, if anything imports it | CI sets `Agg`, so nothing tries to open a window |

## `uv` flags you will use

| Command | When |
|---|---|
| `uv sync --frozen` | install exactly what `uv.lock` says, including the dev group (pytest, ruff, vtk, pillow, gmsh, scikit-fem where used) |
| `uv run --frozen <cli> ...` | run without re-resolving |
| `uv run --frozen pytest -q` | the frame's tests; add `-k name` to pick some, `-x` to stop at the first failure |
| `uv run --frozen ruff check .` | lint with the frame's own ruff version and rules |
| `uv run --frozen python -m orb.aero` | Orb's aerodynamics study |

## The `justfile`

The repository root has a [`justfile`](../../justfile) that wraps all of the above by **slug** (the folder name), looking up the CLI in `frame.json`. Run `just` to list recipes.

| Recipe | Does |
|---|---|
| `just sync [slug]` | `uv sync --frozen` one frame, or all |
| `just check <slug>` | the frame's `check` |
| `just test <slug> [args]` | its pytest, under `xvfb-run` when installed (`just test dart -k arm`) |
| `just export <slug>` | its `export`, with `FREECAD_APPRUN` and `FREECAD_CMD` set from `~/.cache/frameworx-freecad/squashfs-root/AppRun` if that exists |
| `just render <slug>` | its `render` |
| `just analyse <slug>` | its `analyse` |
| `just frame <slug>` | check, test, export, render |
| `just all-frames [jobs]` | `frame` for every frame, `jobs` at a time |
| `just lint [slug]` | ruff for one frame, or the whole repo |
| `just guard [paths]` | the English guard |
| `just catalog [args]` | validate every `frame.json` (`--seed` for drafts) |
| `just lines` | every line and how many frames it has, counted from `frame.json` |
| `just links` | offline check of every relative link in the Markdown (needs `lychee`) |
| `just service <slug>` | Armor Line: what every repair costs, and what stands in the camera's picture |
| `just tools-test` | the repo tooling's own unit tests |
| `just cad-audit [slugs]` | an independent look at the exports: cut files, solids, meshes, FreeCAD documents, clashes and whether they are up to date with the code |
| `just ci` | what CI's guard job runs, locally |
| `just ci-matrix [base]` | which frames CI would build for your branch |
| `just web3d [slugs]` | web models for the microsite |
| `just site-dev`, `just site-build` | the microsite, live or built |
| `just release-zip <slug>`, `just release-all` | release zips into `dist/`, exactly as CI makes them |
| `just release-notes <tag>` | the release notes body for a tag |
| `just clean` | remove caches and build outputs (keeps the venvs) |

## Repository tools

| Command | Does |
|---|---|
| `python3 tools/guard/check_english.py [paths]` | fails on Cyrillic (also escaped, and inside binaries, CAD zips, STL headers, PNG and GLB metadata) and on retired names |
| `python3 tools/catalog/validate.py [--seed] [slugs]` | checks every `frame.json` against the catalog contract |
| `python3 tools/catalog/catalog.py slugs` | every slug, one per line |
| `python3 tools/catalog/catalog.py get <slug> <key>` | one field of one `frame.json` |
| `python3 tools/catalog/catalog.py dependents stinger` | every frame built on the engine |
| `python3 tools/catalog/catalog.py count` | how many frames there are |
| `python3 tools/catalog/catalog.py collections` | every line in order, with its label and frame count |
| `python3 tools/ci/matrix.py --all \| --only <slugs> \| --changed <base> <head>` | the CI frame matrix |
| `python3 tools/cad_audit/audit.py [slugs]` | audits a frame's exported files against its geometry; a file that no live part was compared with makes a `SKIP`, not a `PASS` |
| `python3 tools/ci/suite_count.py [slugs]` | whether `verified.tests` is the number of tests pytest collects; `--all` takes about 4 minutes |
| `tools/release/package.sh <slug> \| --all [-o dir]` | reproducible release zips plus `SHA256SUMS` |

All of them are standard-library Python or Bash: no install needed.
