#!/usr/bin/env python3
"""Hold the test count a frame states against the suite that really ran (stdlib only).

    python3 tools/ci/suite_count.py swan --junit junit-swan.xml   # after pytest --junitxml: costs nothing
    python3 tools/ci/suite_count.py swan coral                    # asks pytest to collect, 3 to 20 s per frame
    python3 tools/ci/suite_count.py --all                         # every frame, about 4 minutes

`verified.tests` in frames/<slug>/frame.json feeds the README, the site and the lineup picture, and is typed in by
hand after a run. A suite that grew since then makes all of them wrong, and nothing else notices.

It reads the frame's own frame.json and nothing outside the frame, so it works in CI's sparse checkout. Skipped tests
count: they are part of the suite. Exit 0 when every count is right, 1 when one is not, 2 when there is nothing to
count.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_COLLECTED = re.compile(r"^(?:(\d+)/)?(\d+) tests? collected", re.MULTILINE)


class NoCount(Exception):
    """There is no number to compare: no report, no suite, or a collection that broke."""


def stated(slug: str, root: Path = ROOT) -> int:
    path = root / "frames" / slug / "frame.json"
    try:
        n = json.loads(path.read_text(encoding="utf-8"))["verified"]["tests"]
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise NoCount(f"{path}: no verified.tests ({type(exc).__name__})") from exc
    if not isinstance(n, int) or isinstance(n, bool):
        raise NoCount(f"{path}: verified.tests is {n!r}, not a whole number")
    return n


def from_junit(path: Path) -> int:
    """The number of test cases in a pytest report. A module that failed to import is an error, not a test."""
    try:
        cases = ET.parse(path).getroot().findall(".//testcase")  # noqa: S314 - pytest wrote it
    except (OSError, ET.ParseError) as exc:
        raise NoCount(f"{path}: no readable test report ({type(exc).__name__})") from exc
    if not cases:
        raise NoCount(f"{path}: the report holds no test")
    if any("collection failure" in (e.get("message") or "") for c in cases for e in c.findall("error")):
        raise NoCount(f"{path}: part of the suite was not collected")
    return len(cases)


def parse_collected(text: str) -> int | None:
    """What `pytest --collect-only -q` says at its end; with a -k or -m from the settings, the whole suite."""
    found = _COLLECTED.findall(text)
    return int(found[-1][1]) if found else None


def collect(slug: str, root: Path = ROOT) -> int:
    folder = root / "frames" / slug
    python = folder / ".venv" / "bin" / "python"
    if not python.is_file():
        raise NoCount(f"{slug}: no virtual environment (run `just sync {slug}`)")
    cmd = [str(python), "-B", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"]
    env = {**os.environ, "MPLBACKEND": "Agg"}
    run = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, env=env, timeout=600, check=False)
    n = parse_collected(run.stdout)
    if run.returncode or n is None:
        tail = " | ".join((run.stdout + run.stderr).strip().splitlines()[-3:])
        raise NoCount(f"{slug}: pytest could not collect the suite: {tail}")
    return n


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*", metavar="SLUG")
    ap.add_argument("--all", action="store_true", help="every frame")
    ap.add_argument("--junit", type=Path, metavar="FILE", help="the report of the one frame's run")
    args = ap.parse_args(argv)
    slugs = sorted(p.parent.name for p in (root / "frames").glob("*/frame.json")) if args.all else args.slugs
    if not slugs or (args.junit and len(slugs) != 1):
        ap.error("name the frames, or --all; --junit takes exactly one frame")

    worst = 0
    for slug in slugs:
        try:
            says, has = stated(slug, root), from_junit(args.junit) if args.junit else collect(slug, root)
        except NoCount as exc:
            print(f"suite count: {exc}", file=sys.stderr)
            worst = 2
            continue
        if says == has:
            print(f"{slug}: {has} tests, as stated")
            continue
        worst = max(worst, 1)
        text = f"{slug} states {says} tests and its suite has {has}: set verified.tests and verified.date"
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::error file=frames/{slug}/frame.json,title=Stale test count::{text}")
        print(f"{text}, then the frame's README, docs/choosing-a-frame.md and `python3 tools/readme/gen_table.py`")
    return worst


if __name__ == "__main__":
    sys.exit(main())
