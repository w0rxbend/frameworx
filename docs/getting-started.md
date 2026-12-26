# Getting started

From zero to a checked, exported and rendered frame in one sitting: what to install, how to clone without downloading a gigabyte you do not need, and the four commands every frame understands.

## Prerequisites

| Tool | Needed for | Required? |
|---|---|---|
| `git` | cloning, sparse checkouts | yes |
| [`uv`](https://docs.astral.sh/uv/) | Python 3.12, the virtual environment and every dependency, per frame | yes |
| `xvfb-run` (package `xvfb` on Debian/Ubuntu, `xorg-server-xvfb` on Arch) | renders on a machine without a display; the FreeCAD document | for `render` on headless machines |
| [FreeCAD](https://www.freecad.org/) 1.x | writing the `.FCStd` assembly document (the exports were made with 1.1) | optional |
| `libGLU` (`libglu1-mesa` on Debian/Ubuntu) | `gmsh`, used by the finite-element arm check | optional, for `analyse` with FEA |

You do **not** need to install Python yourself: each frame pins Python 3.12 (`.python-version`, `requires-python = ">=3.12,<3.13"`) and `uv` fetches it.

> [!TIP]
> Budget disk for environments, not just files. A synced frame environment is 75 MB for the lean standalone frames and up to 1.4 GB for the Stinger engine with VTK, gmsh and scikit-fem in its dev group (measured on the maintainer's machine).

## Clone it (the smart way)

The generated files in `frames/*/exports/` total about **1.7 GB**. You probably want one or two frames, not twenty-eight.

### Option A: everything

```sh
git clone https://github.com/w0rxbend/frameworx.git
```

### Option B: all the code, none of the exports

A partial clone fetches file contents only when they are checked out; a non-cone sparse pattern then skips every `exports/` folder. The checkout is a few megabytes.

```sh
git clone --filter=blob:none --sparse --no-checkout https://github.com/w0rxbend/frameworx.git
cd frameworx
git sparse-checkout set --no-cone '/*' '!/frames/*/exports/'
git checkout main
```

Want one frame's files back later? Add its folder:

```sh
git sparse-checkout add '/frames/dart/exports/'
```

### Option C: just the frames you care about

```sh
git clone --filter=blob:none --sparse https://github.com/w0rxbend/frameworx.git
cd frameworx
git sparse-checkout set frames/stinger frames/dart
```

> [!IMPORTANT]
> Eight frames run on the Stinger engine through a path dependency (`stinger = { path = "../stinger" }` in their `pyproject.toml`): Hornet, Dart, Orb, Raptor, Tiger Beetle, Tigerbee, Tigerbee LR and Tiger Beetle V2. If you sparse-check out any of them, check out `frames/stinger` too, or `uv sync` will fail to find the engine.

### Option D: you only want the files

No Python at all: every tagged release carries one zip per frame, `<slug>-exports.zip`, with that frame's `exports/`, its README, its `frame.json` and both licence files. The stable link is

```
https://github.com/w0rxbend/frameworx/releases/latest/download/<slug>-exports.zip
```

so the Swift files are at `.../download/swift-exports.zip`. See [CI/CD](project/ci-cd.md#releases).

## Your first build

Stinger is the best first frame: it is the engine's home, it is one of the quickest to check, and it needs nothing outside its own folder.

```sh
cd frames/stinger
uv sync --frozen                  # Python 3.12 + build123d + the dev group (pytest, ruff, vtk, gmsh, scikit-fem)
uv run --frozen stinger check     # every geometry check; ends with ALL CHECKS PASSED
uv run --frozen pytest -q         # the test suite (63 tests)
uv run --frozen stinger export    # rewrites exports/: DXF, STEP, STL, 3MF, manifest.json (and .FCStd if FreeCAD is found)
uv run --frozen stinger render    # rewrites exports/renders/ and exports/GALLERY.md
```

What each step looks like when it goes right:

| Step | Last line(s) you want to see |
|---|---|
| `check` | `56/56` for the frame, a block per accessory, `29/29` for the dressed quad, then `ALL CHECKS PASSED` |
| `pytest -q` | `63 passed` |
| `export` | `exports -> .../exports: 5 carbon parts, 15 printed parts, 125.5 g of carbon, checks passed` |
| `render` | `renders -> .../exports/renders: N images` |

`--frozen` tells `uv` to use the committed `uv.lock` exactly as it is and never re-resolve. Use `--locked` instead if you would rather be told when the lock file is out of date.

### A standalone frame

Standalone frames (the Shell Line, the Armor Line and the Specials) use the same verbs with one extra, `analyse`, and an `all` that runs everything in order:

```sh
cd frames/apex
uv sync --frozen
uv run --frozen apex check             # 42 frame checks + 10 printed parts
uv run --frozen apex analyse           # the wheelbase and arm studies as tables
xvfb-run -a uv run --frozen apex render
uv run --frozen apex all               # check, analyse, export, render; stops before export if any check fails
```

The Armor Line has one verb more, `service`: it takes the aircraft apart on the model and says how many screws each job costs.

The full list of commands, flags and environment variables is in the [CLI reference](hacking/cli-reference.md).

## How long things take

An open frame checks in minutes. The clad Shell Line frames boolean a lot of lofted solids, and the Armor Line carries out every service job on the solid model, so both are slower. Timings from the frame READMEs and measured runs, on four shared cores; a hosted CI runner did the Armor Line's checks and tests together in 9 to 16 minutes:

| Frame | `check` | `pytest -q` |
|---|---|---|
| Stinger 5" (measured) | 82 s of CPU time; about 6 min wall-clock on a machine busy with other jobs | a few minutes |
| Other open frames | minutes | minutes |
| Armor Line | 5 to 10 min | 13 to 24 min |
| Pebble 5", Pearl 5", Droplet 7", Stingray 7" | about 15 min | |
| Swift 7" | about 25 min | about as long |

> [!TIP]
> On a slow frame, run `check` and `pytest` in separate terminals: they do not share state, and both are CPU-bound.

## Rendering on a headless machine

VTK needs an OpenGL context. On a desktop it just works. On a server or in CI:

- **Stinger-engine frames** re-run themselves under `xvfb-run` automatically when `DISPLAY` is unset and `xvfb-run` is on the `PATH`.
- **Standalone frames** do not. Wrap the command yourself: `xvfb-run -a uv run --frozen swift render`.

## FreeCAD, if you want the `.FCStd`

The `.FCStd` document is a convenience for looking and measuring in FreeCAD; the Python stays the source of truth. Without FreeCAD, `export` writes everything except that one file.

| Frames | Variable | Example |
|---|---|---|
| Standalone (Shell Line, Armor Line, Specials) | `FREECAD_APPRUN`: path to the `AppRun` of an extracted FreeCAD AppImage | `FREECAD_APPRUN=$HOME/freecad/squashfs-root/AppRun uv run --frozen pearl export` |
| Stinger engine (Stinger Line, Tiger Line) | `FREECAD_CMD`: the command that starts FreeCAD, split like a shell would | `FREECAD_CMD="xvfb-run -a freecad" uv run --frozen dart export` |

To extract an AppImage once: `./FreeCAD_1.x.AppImage --appimage-extract` creates `squashfs-root/` with `AppRun` inside. The engine also accepts the AppImage: `FREECAD_CMD="xvfb-run -a /path/to/squashfs-root/AppRun freecad"`. Details in [Rendering and exports](hacking/rendering-and-exports.md#the-freecad-document).

## When something looks wrong

| Symptom | What it means |
|---|---|
| A wall of `Fontconfig warning` / `Fontconfig error` lines | Harmless noise from VTK's font lookup on some Linux setups. Ignore it. |
| `FreeCAD not found (set FREECAD_CMD): skipping the .FCStd document` | Engine frame, no FreeCAD on the `PATH`. Everything else was exported. |
| `{"skipped": "set FREECAD_APPRUN ..."}` in a standalone manifest | Same thing for a standalone frame. |
| `finite-element check skipped: ...` | `gmsh` could not load, usually a missing `libGLU`. The beam model still ran. |
| A standalone CLI printed nothing and exited 0 | You gave it a word it does not know (or `--help`). Standalone CLIs only react to `check`, `analyse`, `export`, `render` and `all`. |
| `uv sync` cannot find `stinger` | You are in an engine frame without `frames/stinger` checked out. |
| A check says `FAIL` | Working as intended. Read the detail column; [Checks and analysis](concepts/checks-and-analysis.md#reading-a-report) explains the format. |

Next: [Choosing a frame](choosing-a-frame.md).
