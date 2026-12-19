#!/usr/bin/env bash
# Build the microsite's web models: site/public/models/<slug>.glb + <slug>.json + index.json
#
#   tools/web3d/build.sh [slug...]        every frame when no slug is given
#
# Per frame, in three stages (see tools/web3d/README.md):
#   1. mesh.py     in the frame's own venv: capture the hero assembly, triangulate every part
#                  (cached in tools/web3d/.cache/<slug>/, skipped while newer than the frame's code)
#   2. compose.py  glTF binary: Y-up, centred, one named node per part, PBR materials, explode offsets
#   3. optimize.mjs  dedup, weld, simplify if over budget, meshopt + quantization; final metadata
# then index.json lists every model in the output folder.
#
# Environment:
#   WEB3D_OUT=dir        output folder (default: site/public/models)
#   WEB3D_CACHE=dir      stage-1 cache (default: tools/web3d/.cache)
#   WEB3D_FRESH=1        ignore the cache: re-capture and re-triangulate every frame asked for
#   WEB3D_REUSE=1        trust any cached triangulation, however old (fast re-runs of stages 2 and 3)
#   WEB3D_CUTOUTS=1      also render transparent hero cutouts to site/public/cutouts/<slug>.webp; for the
#                        Armor Line also the registered story layers site/public/cutouts/layers/<slug>/
#                        {skeleton,armored}.webp (WEB3D_LAYERS=1: for every frame)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../.." && pwd)"
out="${WEB3D_OUT:-$root/site/public/models}"
cache="${WEB3D_CACHE:-$here/.cache}"
fresh="${WEB3D_FRESH:-0}"
reuse="${WEB3D_REUSE:-0}"
cutouts="${WEB3D_CUTOUTS:-0}"
layers_all="${WEB3D_LAYERS:-0}"

# The shell-line frames carry printed skins with many curved faces: they get a bigger budget.
SHELL_LINE=" swift stingray droplet pearl pebble "
MAX_TRIS_DEFAULT=180000
MAX_TRIS_SHELL=300000

log() { printf '\033[1;35m[web3d]\033[0m %s\n' "$*" >&2; }
die() { log "error: $*"; exit 1; }

command -v uv >/dev/null || die "uv is required (https://docs.astral.sh/uv/)"
if ! command -v node >/dev/null && [ -s "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ]; then
  # shellcheck disable=SC1091
  . "${NVM_DIR:-$HOME/.nvm}/nvm.sh" >/dev/null 2>&1 || true
fi
command -v node >/dev/null || die "node >= 20 is required"
# libuv's io_uring backend can stall module loading for minutes on a busy machine: use the thread pool
export UV_USE_IO_URING=0
export PYTHONDONTWRITEBYTECODE=1

if [ ! -d "$here/node_modules/@gltf-transform/functions" ]; then
  log "installing the optimiser (npm ci in tools/web3d)"
  (cd "$here" && npm ci --no-audit --no-fund --loglevel=error)
fi

if [ "$#" -gt 0 ]; then
  slugs=("$@")
else
  slugs=()
  for f in "$root"/frames/*/frame.json; do slugs+=("$(basename "$(dirname "$f")")"); done
fi

# newest modification time (epoch seconds) of the code a frame's geometry comes from
sources_mtime() {
  local slug="$1" dirs=("$root/frames/$1/src" "$root/frames/$1/frame.json")
  if grep -q '"engine": *"\(stinger\|engine\)"' "$root/frames/$slug/frame.json"; then
    dirs+=("$root/frames/stinger/src")
  fi
  find "${dirs[@]}" -type f \( -name '*.py' -o -name '*.json' -o -name '*.csv' -o -name '*.npz' \) \
    -not -path '*/__pycache__/*' -printf '%T@\n' 2>/dev/null | sort -n | tail -1 | cut -d. -f1
}

mkdir -p "$out"
failed=()
for slug in "${slugs[@]}"; do
  fdir="$root/frames/$slug"
  [ -f "$fdir/frame.json" ] || die "no such frame: $slug"
  c="$cache/$slug"
  mkdir -p "$c"
  t0=$(date +%s)

  need=1
  if [ "$fresh" != 1 ] && [ -f "$c/mesh.npz" ] && [ -f "$c/pieces.json" ]; then
    src=$(sources_mtime "$slug")
    have=$(stat -c %Y "$c/mesh.npz")
    if [ "$reuse" = 1 ] || { [ -n "$src" ] && [ "$have" -ge "$src" ]; }; then need=0; fi
  fi
  if [ "$need" = 1 ]; then
    log "$slug: capturing the hero assembly and triangulating (this is the slow part)"
    if ! (cd "$fdir" && uv run --frozen --no-sync python "$here/mesh.py" --out "$c") >"$c/stage1.log" 2>&1; then
      grep -v '^Fontconfig' "$c/stage1.log" | tail -20 >&2
      log "$slug: stage 1 failed (log: $c/stage1.log)"
      failed+=("$slug")
      continue
    fi
    grep '^\[web3d\]' "$c/stage1.log" >&2 || true
  else
    log "$slug: triangulation cache is up to date"
  fi

  (cd "$fdir" && uv run --frozen --no-sync python "$here/compose.py" \
    --cache "$c" --glb "$c/raw.glb" --json "$c/raw.json") >&2 || { failed+=("$slug"); continue; }

  budget=$MAX_TRIS_DEFAULT
  case "$SHELL_LINE" in *" $slug "*) budget=$MAX_TRIS_SHELL ;; esac
  node "$here/optimize.mjs" "$c/raw.glb" "$out/$slug.glb" --max-triangles "$budget" \
    --meta "$c/raw.json" --meta-out "$out/$slug.json" >"$c/optimize.json" || { failed+=("$slug"); continue; }
  # The single quotes are intended: this is JavaScript with template literals, not shell.
  # shellcheck disable=SC2016
  node -e '
    const lines = require("fs").readFileSync(process.argv[1], "utf8").trim().split("\n");
    const r = JSON.parse(lines[lines.length - 1]);
    console.error(`[web3d] ${process.argv[2]}: ${r.nodes} parts, ${r.triangles} triangles` +
      (r.simplified ? ` (from ${r.triangles_in})` : "") + `, ${(r.bytes / 1e6).toFixed(2)} MB`);
  ' "$c/optimize.json" "$slug"

  if [ "$cutouts" = 1 ]; then
    mkdir -p "$root/site/public/cutouts"
    layers=()
    if [ "$layers_all" = 1 ] || grep -q '"collection": *"armor"' "$fdir/frame.json"; then
      layers=(--layers "$root/site/public/cutouts/layers/$slug")
    fi
    (cd "$fdir" && xvfb-run -a uv run --frozen --no-sync python "$here/cutout.py" \
      --cache "$c" --out "$root/site/public/cutouts/$slug.webp" "${layers[@]}") >"$c/cutout.log" 2>&1 \
      || log "$slug: cutout failed (log: $c/cutout.log)"
  fi
  log "$slug: done in $(($(date +%s) - t0)) s"
done

node "$here/index.mjs" "$out" >&2
if [ "${#failed[@]}" -gt 0 ]; then
  die "failed: ${failed[*]}"
fi
