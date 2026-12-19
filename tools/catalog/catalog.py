#!/usr/bin/env python3
"""The frame catalog: every frames/<slug>/ with its frame.json and pyproject.toml (stdlib only).

Shared by the validator, the CI matrix builder, the release packager and the justfile.

    python3 tools/catalog/catalog.py slugs                 # every slug, one per line
    python3 tools/catalog/catalog.py get dart cli          # one field of one frame.json
    python3 tools/catalog/catalog.py dependents stinger    # frames built on that frame's engine
    python3 tools/catalog/catalog.py count                 # how many frames there are
    python3 tools/catalog/catalog.py collections           # id, label and frame count of every line, in order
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

# The product lines, in the order every consumer lists them (README, site, release notes):
# frame.json "collection" id -> label. Armor sits right after Shell, its closest relative.
COLLECTIONS: dict[str, str] = {
    "shell": "Shell Line",
    "armor": "Armor Line",
    "stinger": "Stinger Line",
    "tiger": "Tiger Line",
    "specials": "Specials",
}
# Lines whose checks and tests cost many minutes of B-rep booleans (Swift's check alone is about 40 min
# on a desktop). The Armor Line wears printed shells too, but far simpler ones: Hawk's whole `check` took
# 11 s on the same desktop (December 2026), so the Armor Line runs with the light frames.
HEAVY_COLLECTIONS = frozenset({"shell"})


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
    def collection(self) -> str:
        """The frame's line id ("" when frame.json has none, or not a string: the validator reports it)."""
        value = self.meta.get("collection")
        return value if isinstance(value, str) else ""

    @property
    def heavy(self) -> bool:
        """Shell Line frames: their skins cost minutes of B-rep booleans per check and test run."""
        return self.collection in HEAVY_COLLECTIONS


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


def collection_rank(collection: str) -> int:
    """Position of a line in the canonical order; an unknown id sorts after every known one."""
    order = list(COLLECTIONS)
    return order.index(collection) if collection in COLLECTIONS else len(order)


def in_collection_order(frames: list[Frame]) -> list[Frame]:
    """Frames grouped by line (canonical order), then by slug."""
    return sorted(frames, key=lambda f: (collection_rank(f.collection), f.slug))


def collection_counts(frames: list[Frame]) -> dict[str, int]:
    """Frames per line, every known line listed (in order) even when empty, unknown ids last."""
    counts = dict.fromkeys(COLLECTIONS, 0)
    for f in in_collection_order(frames):
        counts[f.collection] = counts.get(f.collection, 0) + 1
    return counts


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
    sub.add_parser("count")
    sub.add_parser("collections")
    args = ap.parse_args(argv)
    frames = load()
    if args.cmd == "slugs":
        print("\n".join(f.slug for f in frames))
        return 0
    if args.cmd == "count":
        print(len(frames))
        return 0
    if args.cmd == "collections":
        for cid, n in collection_counts(frames).items():
            print(f"{cid}\t{COLLECTIONS.get(cid, '(unknown)')}\t{n}")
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
