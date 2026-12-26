# frameworx: code in, carbon out.
#
#   just                    list every recipe
#   just frame dart         check -> test -> export -> render one frame
#   just ci                 what the CI guard job runs, locally
#
# Every frame is its own uv project under frames/<slug>/. Recipes take the slug (the directory name);
# the CLI name comes from that frame's frame.json. Rendering and tests use VTK off-screen, so they run
# under xvfb-run when it is installed. FreeCAD documents (.FCStd) are written when FREECAD_APPRUN
# points at an extracted FreeCAD AppImage AppRun (default: ~/.cache/frameworx-freecad/...).

set shell := ["bash", "-euo", "pipefail", "-c"]

freecad := env("FREECAD_APPRUN", home_directory() / ".cache/frameworx-freecad/squashfs-root/AppRun")
xvfb := if `command -v xvfb-run > /dev/null 2>&1 && echo yes || echo no` == "yes" { "xvfb-run -a -s '-screen 0 1600x1200x24'" } else { "" }
catalog_py := "python3 " + quote(justfile_directory() / "tools/catalog/catalog.py")
ruff := "0.17.8" # repo-wide lint; keep in step with RUFF_VERSION in .github/workflows/ci.yml

# List every recipe
default:
    @just --list --unsorted

# --------------------------------------------------------------------------------------------- frames

# uv sync one frame (frozen to its uv.lock), or every frame when no slug is given
sync slug="":
    #!/usr/bin/env bash
    set -euo pipefail
    slugs="{{ slug }}"
    [[ -n "$slugs" ]] || slugs="$({{ catalog_py }} slugs)"
    for s in $slugs; do
        {{ catalog_py }} get "$s" slug > /dev/null
        echo "==> sync $s"
        (cd "frames/$s" && uv sync --frozen)
    done

# Run every geometry check of a frame (fit, clearances, printability)
check slug:
    cd frames/{{ slug }} && uv run --frozen "$({{ catalog_py }} get {{ slug }} cli)" check

# Run a frame's pytest suite (extra arguments go to pytest, e.g. `just test dart -k arm`)
test slug *args:
    cd frames/{{ slug }} && {{ xvfb }} uv run --frozen pytest {{ args }}

# Write a frame's exports/: DXF + STEP for CNC, STL + 3MF + STEP for print, assemblies, manifest
export slug:
    #!/usr/bin/env bash
    set -euo pipefail
    cli="$({{ catalog_py }} get {{ slug }} cli)"
    cd frames/{{ slug }}
    if [[ -x "{{ freecad }}" ]]; then
        export FREECAD_APPRUN="{{ freecad }}"
        export FREECAD_CMD="${FREECAD_CMD:-{{ freecad }} freecad}" # the Stinger engine's launcher
    else
        echo "note: no FreeCAD AppRun at {{ freecad }} (set FREECAD_APPRUN): exporting everything but the .FCStd"
    fi
    {{ xvfb }} uv run --frozen "$cli" export

# Render a frame's exports/renders/*.png (VTK, off-screen)
render slug:
    cd frames/{{ slug }} && {{ xvfb }} uv run --frozen "$({{ catalog_py }} get {{ slug }} cli)" render

# Structural sizing of the arms: beam model, plus FEA where the frame has it
analyse slug:
    cd frames/{{ slug }} && {{ xvfb }} uv run --frozen "$({{ catalog_py }} get {{ slug }} cli)" analyse

# What every repair costs on an Armor Line frame, and what stands in its camera's view
service slug:
    cd frames/{{ slug }} && uv run --frozen "$({{ catalog_py }} get {{ slug }} cli)" service

# The full loop for one frame: check -> test -> export -> render
frame slug: (check slug) (test slug) (export slug) (render slug)

# The full loop for every frame, `jobs` at a time (the shell frames take a while: grab a coffee)
all-frames jobs="1":
    {{ catalog_py }} slugs | xargs -P {{ jobs }} -I{} just frame {}

# Ruff over one frame, or over every frame and the repo tooling when no slug is given
lint slug="":
    #!/usr/bin/env bash
    set -euo pipefail
    if [[ -n "{{ slug }}" ]]; then
        cd frames/{{ slug }} && uv run --frozen ruff check . && uv run --frozen ruff format --check .
    else
        uvx ruff@{{ ruff }} check frames tools && uvx ruff@{{ ruff }} format --check frames tools
    fi

# ------------------------------------------------------------------------------------------- guards

# English guard: no Cyrillic, escaped Cyrillic or retired names anywhere, binaries included
guard *paths:
    python3 tools/guard/check_english.py {{ paths }}

# Validate every frames/*/frame.json against the catalog contract (`--seed` for drafts)
catalog *args:
    python3 tools/catalog/validate.py {{ args }}

# Every line and how many frames it has, counted from frames/*/frame.json (never typed in by hand)
lines:
    @{{ catalog_py }} collections | awk -F'\t' '{ printf "%-9s %-13s %3d\n", $1, $2, $3; n += $3 } END { printf "%-23s %3d\n", "total", n }'

# Offline check of every relative link in the Markdown (needs lychee)
links:
    lychee --offline --no-progress --include-fragments --root-dir "$PWD" --exclude-path 'node_modules' --exclude-path 'site/dist' './**/*.md'

# Self-tests of the repo tooling (stdlib unittest)
tools-test:
    for d in tools/guard tools/catalog tools/ci tools/release tools/readme tools/cad_audit; do \
        if compgen -G "$d/test_*.py" > /dev/null; then python3 -m unittest discover -s "$d" -t "$d"; fi; \
    done

# 3D parametric design & CAD verification harness (DXF, STEP, STL/3MF, FreeCAD, collisions, freshness)
cad-audit *args:
    python3 tools/cad_audit/audit.py {{ args }}

# What the CI guard job runs: English guard, catalog, tooling tests, ruff, links
ci: guard catalog tools-test lint
    @if command -v lychee > /dev/null; then just links; else echo "lychee not installed: link check skipped"; fi

# The frames CI would build for the current branch against origin/main
ci-matrix base="origin/main":
    python3 tools/ci/matrix.py --changed "$(git merge-base {{ base }} HEAD)" HEAD

# --------------------------------------------------------------------------------------- web + site

# Export web models (site/public/models/<slug>.glb + .json) for the given frames, or all
web3d *slugs:
    tools/web3d/build.sh {{ slugs }}

_node:
    #!/usr/bin/env bash
    set -euo pipefail
    cd site
    if [[ -s "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ]]; then . "${NVM_DIR:-$HOME/.nvm}/nvm.sh"; nvm use --silent > /dev/null || true; fi
    [[ -d node_modules ]] || npm ci

# Microsite dev server with hot reload
site-dev: _node
    #!/usr/bin/env bash
    set -euo pipefail
    cd site
    if [[ -s "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ]]; then . "${NVM_DIR:-$HOME/.nvm}/nvm.sh"; nvm use --silent > /dev/null || true; fi
    npm run dev

# Production build of the microsite into site/dist
site-build: _node
    #!/usr/bin/env bash
    set -euo pipefail
    cd site
    if [[ -s "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ]]; then . "${NVM_DIR:-$HOME/.nvm}/nvm.sh"; nvm use --silent > /dev/null || true; fi
    npm run build

# ------------------------------------------------------------------------------------------ release

# Package one frame as dist/<slug>-exports.zip (+ dist/SHA256SUMS), exactly like a release
release-zip slug:
    tools/release/package.sh {{ slug }}

# Package every frame into dist/
release-all:
    tools/release/package.sh --all

# Release notes body for a tag (CHANGELOG section + download table)
release-notes tag:
    python3 tools/release/notes.py {{ tag }}

# Remove caches and build outputs (keeps the frame venvs)
clean:
    rm -rf dist site/dist site/.astro
    find . \( -name .venv -o -name node_modules -o -name .git \) -prune -o \
        \( -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache \) -type d -prune -exec rm -rf {} +
