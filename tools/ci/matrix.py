#!/usr/bin/env python3
"""Build the CI frame matrix (stdlib only).

    python3 tools/ci/matrix.py --all                      # every frame
    python3 tools/ci/matrix.py --changed HEAD^1 HEAD      # frames touched between two commits
    python3 tools/ci/matrix.py --only swift orb           # exactly these
    git diff --name-only A B | python3 tools/ci/matrix.py --stdin

Rules for a change set:
* a file under frames/<slug>/ selects that frame, unless it is Markdown or frame.json (prose and catalog
  metadata never change geometry; the guard job validates them);
* selecting the engine host (frames/stinger) also selects every frame built on it, transitively;
* a change to the CI itself (.github/workflows/ci.yml, tools/ci/) selects everything.

Prints the matrix JSON; under GitHub Actions it also writes `matrix`, `count` and `slugs` to
$GITHUB_OUTPUT and a table to the job summary. Heavy frames (the Shell Line, see
catalog.HEAVY_COLLECTIONS) come first so the longest jobs start earliest: there are more frames than
concurrent jobs on GitHub's Free plan (20), so the rest queue behind them.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "catalog"))

from catalog import ROOT, Frame, dependents, load

EVERYTHING = (".github/workflows/ci.yml", "tools/ci/")
# Minutes per frame job, heavy (Shell Line) vs. the rest. Swift alone needs ~80 min of check + pytest on a
# fast desktop and hosted runners are slower. The Armor v2.0 frames need about 28 min (Griffin, cloud container).
TIMEOUT_MIN = {True: 180, False: 90}


def inert(p: PurePosixPath) -> bool:
    """Files that cannot change what a frame builds or tests."""
    return p.suffix.lower() == ".md" or (len(p.parts) == 3 and p.name == "frame.json")


def select(frames: list[Frame], changed: list[str]) -> tuple[list[str], dict[str, str]]:
    """Slugs to build and, for each, why."""
    known = {f.slug for f in frames}
    why: dict[str, str] = {}
    for path in changed:
        if path.startswith(EVERYTHING):
            return sorted(known), dict.fromkeys(sorted(known), f"CI changed ({path})")
        p = PurePosixPath(path)
        if len(p.parts) >= 3 and p.parts[0] == "frames" and p.parts[1] in known and not inert(p):
            why.setdefault(p.parts[1], f"changed ({path})")
    for slug in list(why):
        for dep in dependents(frames, slug):
            why.setdefault(dep, f"builds on {slug}")
    return sorted(why), why


def changed_files(base: str, head: str) -> list[str]:
    out = subprocess.run(
        ["git", "-C", str(ROOT), "diff", "--name-only", "--no-renames", base, head],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [line for line in out.splitlines() if line]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true", help="every frame")
    g.add_argument("--changed", nargs=2, metavar=("BASE", "HEAD"), help="frames changed between two commits")
    g.add_argument("--stdin", action="store_true", help="read changed paths from stdin")
    g.add_argument("--only", nargs="+", metavar="SLUG", help="exactly these frames")
    args = ap.parse_args(argv)

    frames = load()
    if args.only:
        unknown = sorted(set(args.only) - {f.slug for f in frames})
        if unknown:
            print(f"matrix: unknown frame(s): {', '.join(unknown)}", file=sys.stderr)
            return 2
        slugs, why = sorted(set(args.only)), dict.fromkeys(args.only, "requested")
    elif args.all:
        slugs, why = [f.slug for f in frames], dict.fromkeys((f.slug for f in frames), "full run")
    else:
        changed = changed_files(*args.changed) if args.changed else [s.strip() for s in sys.stdin if s.strip()]
        slugs, why = select(frames, changed)

    meta = {f.slug: f for f in frames}
    include = [
        {"slug": s, "cli": meta[s].cli, "heavy": meta[s].heavy, "timeout": TIMEOUT_MIN[meta[s].heavy]}
        for s in sorted(slugs, key=lambda s: (not meta[s].heavy, s))
    ]
    matrix = {"include": include}
    print(json.dumps(matrix, indent=2))

    if out := os.environ.get("GITHUB_OUTPUT"):
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(f"matrix={json.dumps(matrix, separators=(',', ':'))}\n")
            fh.write(f"count={len(include)}\n")
            fh.write(f"slugs={' '.join(i['slug'] for i in include)}\n")
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"### Frame matrix: {len(include)} of {len(frames)} frames\n\n")
            if include:
                fh.write("| frame | why | heavy |\n|---|---|---|\n")
                for i in include:
                    fh.write(f"| `{i['slug']}` | {why[i['slug']]} | {'yes' if i['heavy'] else ''} |\n")
            else:
                fh.write("No frame changed: the frame jobs are skipped.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
