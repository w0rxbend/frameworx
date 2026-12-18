#!/usr/bin/env python3
"""The frame catalog: every frames/<slug>/ with its frame.json and pyproject.toml (stdlib only).

Shared by the validator, the CI matrix builder, the release packager and the justfile.

    python3 tools/catalog/catalog.py slugs                 # every slug, one per line
    python3 tools/catalog/catalog.py get dart cli          # one field of one frame.json
    python3 tools/catalog/catalog.py dependents stinger    # frames built on that frame's engine
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Frame:
    slug: str
    path: Path
    meta: dict = field(repr=False)
    pyproject: dict = field(repr=False)

    @cached_property
    def path_sources(self) -> set[str]:
        """Slugs of sibling frames this one depends on through a uv path source (../<slug>)."""
        sources = self.pyproject.get("tool", {}).get("uv", {}).get("sources", {})
        out = set()
        for spec in sources.values():
            p = spec.get("path") if isinstance(spec, dict) else None
            if p and Path(p).parent == Path(".."):
                out.add(Path(p).name)
        return out

    @property
    def cli(self) -> str:
        return self.meta.get("cli") or self.slug

    @property
    def heavy(self) -> bool:
        """Fully shelled frames: minutes of B-rep booleans per test run."""
        return self.meta.get("collection") == "shell"


def load(root: Path = ROOT) -> list[Frame]:
    out = []
    for d in sorted((root / "frames").iterdir()):
        meta_file, py_file = d / "frame.json", d / "pyproject.toml"
        if not d.is_dir() or not meta_file.exists():
            continue
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        pyproject = tomllib.loads(py_file.read_text(encoding="utf-8")) if py_file.exists() else {}
        out.append(Frame(d.name, d, meta, pyproject))
    return out


def by_slug(frames: list[Frame]) -> dict[str, Frame]:
    return {f.slug: f for f in frames}


def dependents(frames: list[Frame], slug: str) -> list[str]:
    """Every frame that (directly or transitively) builds on frames/<slug> through a path source."""
    found: set[str] = set()
    todo = [slug]
    while todo:
        cur = todo.pop()
        for f in frames:
            if cur in f.path_sources and f.slug not in found:
                found.add(f.slug)
                todo.append(f.slug)
    return sorted(found - {slug})


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("slugs")
    g = sub.add_parser("get")
    g.add_argument("slug")
    g.add_argument("key")
    d = sub.add_parser("dependents")
    d.add_argument("slug")
    args = ap.parse_args(argv)
    frames = load()
    if args.cmd == "slugs":
        print("\n".join(f.slug for f in frames))
        return 0
    known = by_slug(frames)
    if args.slug not in known:
        print(f"unknown frame {args.slug!r}; known: {', '.join(known)}", file=sys.stderr)
        return 2
    if args.cmd == "get":
        value = known[args.slug].meta.get(args.key)
        if value is None:
            print(f"{args.slug}: frame.json has no {args.key!r}", file=sys.stderr)
            return 1
        print(value if isinstance(value, str) else json.dumps(value))
        return 0
    print("\n".join(dependents(frames, args.slug)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
