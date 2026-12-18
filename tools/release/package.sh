#!/usr/bin/env bash
# Package frames as release assets: <out>/<slug>-exports.zip plus <out>/SHA256SUMS.
#
#   tools/release/package.sh dart              # one frame  -> dist/dart-exports.zip
#   tools/release/package.sh --all             # every frame
#   tools/release/package.sh -o out swift orb  # pick the output directory
#   tools/release/package.sh --skip-guard pebble  # local draft only: skip the English guard
#
# Each zip unpacks into <slug>/ and holds exactly what the release contract promises: the frame's
# exports/ tree, README.md, frame.json, LICENSE (GPL-3.0-or-later, the code) and LICENSE-HARDWARE
# (CERN-OHL-S-2.0, the design files). Only files git knows about (tracked, or new and not ignored)
# go in, so editor backups and FreeCAD lock files never ship.
#
# Archives are reproducible: sorted entries, no extra attributes, every timestamp pinned to
# SOURCE_DATE_EPOCH (default: the HEAD commit time). Same commit, same bytes, same SHA256SUMS.
# Every archive is integrity-tested and run through the English guard before it is listed.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
out="$root/dist"
all=0
guard=1
slugs=()

usage() { sed -n '2,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
while (($#)); do
    case "$1" in
        -o | --out) out="$2"; shift 2 ;;
        --all) all=1; shift ;;
        --skip-guard) guard=0; shift ;;
        -h | --help) usage; exit 0 ;;
        -*) echo "package: unknown option $1" >&2; usage >&2; exit 2 ;;
        *) slugs+=("$1"); shift ;;
    esac
done
if ((all)); then
    mapfile -t slugs < <(python3 "$root/tools/catalog/catalog.py" slugs)
fi
if ((${#slugs[@]} == 0)); then
    usage >&2
    exit 2
fi
for tool in zip unzip git python3 sha256sum; do
    command -v "$tool" > /dev/null || { echo "package: $tool is required" >&2; exit 2; }
done
for f in LICENSE LICENSE-HARDWARE; do
    [[ -f "$root/$f" ]] || { echo "package: $f is missing at the repo root" >&2; exit 1; }
done

mkdir -p "$out"
out="$(cd "$out" && pwd)"
export TZ=UTC LC_ALL=C
epoch="${SOURCE_DATE_EPOCH:-$(git -C "$root" log -1 --format=%ct 2> /dev/null || date +%s)}"
stamp="$(date -u -d "@$epoch" +%Y%m%d%H%M.%S)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

for slug in "${slugs[@]}"; do
    frame="frames/$slug"
    if [[ ! -f "$root/$frame/frame.json" || ! -d "$root/$frame/exports" ]]; then
        echo "package: $frame is not a frame with exports/ (frame.json and exports/ expected)" >&2
        exit 1
    fi
    stage="$work/$slug"
    mkdir -p "$stage"
    count=0
    while IFS= read -r -d '' path; do
        [[ -f "$root/$path" ]] || continue # tracked but deleted in the working tree
        rel="${path#"$frame"/}"
        mkdir -p "$stage/$(dirname "$rel")"
        cp -p "$root/$path" "$stage/$rel"
        count=$((count + 1))
    done < <(git -C "$root" ls-files -z --cached --others --exclude-standard -- \
        "$frame/exports" "$frame/README.md" "$frame/frame.json")
    if [[ ! -f "$stage/frame.json" || ! -f "$stage/README.md" ]]; then
        echo "package: $slug: README.md and frame.json must be tracked (or at least not ignored)" >&2
        exit 1
    fi
    cp "$root/LICENSE" "$root/LICENSE-HARDWARE" "$stage/"
    find "$stage" -exec chmod u+rw,go+r {} + -exec touch -h -t "$stamp" {} +
    zipfile="$out/$slug-exports.zip"
    rm -f "$zipfile"
    (cd "$work" && find "$slug" -type f | sort | zip -X -D -9 -q "$zipfile" -@)
    unzip -tq "$zipfile" > /dev/null
    if ((!guard)); then
        echo "package: WARNING: $slug-exports.zip was NOT checked by the English guard (--skip-guard)" >&2
    elif ! python3 "$root/tools/guard/check_english.py" --root "$root" --summary-only "$zipfile" > "$work/guard.log"; then
        cat "$work/guard.log" >&2
        echo "package: $slug-exports.zip failed the English guard" >&2
        exit 1
    fi
    size="$(du -h "$zipfile" | cut -f1)"
    printf 'packaged %-34s %6s  %4d files + 2 licences\n' "$(basename "$zipfile")" "$size" "$count"
    rm -rf "$stage"
done

cd "$out"
zips=(*-exports.zip) # the glob sorts under LC_ALL=C
sha256sum -- "${zips[@]}" > SHA256SUMS
echo "checksums -> $out/SHA256SUMS (${#zips[@]} archives)"
