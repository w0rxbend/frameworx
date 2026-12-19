#!/usr/bin/env python3
"""Validate every frames/*/frame.json against the catalog contract (stdlib only).

The contract lives in the project brief and is what the README generator, the microsite and the
release packager read. This checks shape (required keys and their types), that every referenced file
exists inside the frame, and the cross-frame facts: unique slugs / packages / CLIs, a CLI that the
pyproject really installs, the engine wiring, and lineage that points at real frames.

    python3 tools/catalog/validate.py            # full contract (seed + enrichment)
    python3 tools/catalog/validate.py --seed     # only the seeded keys (for a frame still being written)
    python3 tools/catalog/validate.py swift orb  # just these frames (cross-checks still use all)

Exit 0 when clean, 1 on any error. Warnings never fail the run.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

from catalog import COLLECTIONS, ROOT, Frame, by_slug, collection_counts, load

ENGINES = ("standalone", "stinger", "engine")
DOWNLOAD_KINDS = ("cnc", "print", "assembly")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PACKAGE = re.compile(r"^[a-z_][a-z0-9_]*$")
TAG = re.compile(r"^[a-z0-9]+(?:[-.][a-z0-9]+)*$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
NUM = (int, float)

# key -> (type, required in --seed mode)
SEED = {
    "slug": (str, True),
    "name": (str, True),
    "size_label": (str, True),
    "display_name": (str, True),
    "size_in": (NUM, True),
    "props_in": (NUM, True),
    "wheelbase_mm": (NUM, True),
    "collection": (str, True),
    "engine": (str, True),
    "package": (str, True),
    "cli": (str, True),
    "role": (str, True),
    "summary": (str, True),
    "hero": (str, True),
}
ENRICHED = {
    "tagline": str,
    "highlights": list,
    "specs": dict,
    "accent": str,
    "materials": list,
    "gallery": list,
    "downloads": dict,
    "lineage": list,
    "verified": dict,
    "tags": list,
}
TIGER_DISCLAIMER = re.compile(r"not\s+affiliated\s+with\s*,?\s+or\s+endorsed\s+by", re.IGNORECASE)


class Result:
    def __init__(self, frame: str) -> None:
        self.frame = frame
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def type_name(t: type | tuple) -> str:
    return "number" if t == NUM else t.__name__


def is_type(value: object, t: type | tuple) -> bool:
    if t == NUM:
        return isinstance(value, NUM) and not isinstance(value, bool)
    return isinstance(value, t)


def check_rel_file(res: Result, frame: Frame, where: str, value: object) -> None:
    """A path relative to the frame directory that exists and stays inside it."""
    if not isinstance(value, str) or not value:
        res.err(f"{where}: expected a relative file path, got {value!r}")
        return
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or "\\" in value:
        res.err(f"{where}: {value!r} must be a forward-slash path inside the frame directory")
        return
    target = frame.path / p
    if not target.is_file():
        res.err(f"{where}: {value!r} does not exist (looked for {os.path.relpath(target, ROOT)})")


def str_list(res: Result, where: str, value: list, lo: int, hi: int | None = None) -> list[str]:
    if not all(isinstance(x, str) and x.strip() for x in value):
        res.err(f"{where}: every item must be a non-empty string")
        return []
    n = len(value)
    if n < lo or (hi is not None and n > hi):
        res.err(f"{where}: {n} items, expected {lo}{'' if hi is None else f'..{hi}'}")
    if len(set(value)) != n:
        res.warn(f"{where}: duplicate items")
    return value


def validate_frame(frame: Frame, everyone: dict[str, Frame], seed_only: bool) -> Result:
    res = Result(frame.slug)
    m = frame.meta
    if not isinstance(m, dict):
        res.err("frame.json must be a JSON object")
        return res

    for key, (t, _) in SEED.items():
        if key not in m:
            res.err(f"missing required key {key!r}")
        elif not is_type(m[key], t):
            res.err(f"{key}: expected {type_name(t)}, got {type(m[key]).__name__}")
        elif t is str and not m[key].strip():
            res.err(f"{key}: must not be empty")
    if not seed_only:
        for key, t in ENRICHED.items():
            if key not in m:
                res.err(f"missing key {key!r} (added by the frame's author; use --seed to skip)")
            elif not is_type(m[key], t):
                res.err(f"{key}: expected {type_name(t)}, got {type(m[key]).__name__}")
    for key in sorted(set(m) - set(SEED) - set(ENRICHED)):
        res.warn(f"unknown key {key!r} (not in the contract; consumers will ignore it)")

    def has(key: str, t: type | tuple) -> bool:
        return key in m and is_type(m[key], t)

    # ---- seeded keys
    if has("slug", str) and m["slug"] != frame.slug:
        res.err(f"slug {m['slug']!r} does not match the directory name {frame.slug!r}")
    if not SLUG.match(frame.slug):
        res.err(f"directory name {frame.slug!r} is not a kebab-case slug")
    if has("collection", str) and m["collection"] not in COLLECTIONS:
        res.err(f"collection {m['collection']!r} is not one of {', '.join(COLLECTIONS)} (tools/catalog/catalog.py)")
    if has("engine", str) and m["engine"] not in ENGINES:
        res.err(f"engine {m['engine']!r} is not one of {', '.join(ENGINES)}")
    for key in ("size_in", "props_in", "wheelbase_mm"):
        if has(key, NUM) and not m[key] > 0:
            res.err(f"{key}: must be positive, got {m[key]}")
    if has("name", str) and has("size_label", str) and has("display_name", str):
        expected = f"{m['name']} {m['size_label']}"
        if m["display_name"] != expected:
            res.warn(f"display_name {m['display_name']!r} differs from name + size_label ({expected!r})")
        words = m["display_name"].split()
        if len(set(words)) != len(words):
            res.warn(f"display_name {m['display_name']!r} repeats a word")
    if has("package", str):
        pkg = m["package"]
        if not PACKAGE.match(pkg):
            res.err(f"package {pkg!r} is not a valid Python package name")
        elif not (frame.path / "src" / pkg / "__init__.py").is_file():
            res.err(f"package {pkg!r}: src/{pkg}/__init__.py not found")
    if has("cli", str):
        scripts = frame.pyproject.get("project", {}).get("scripts", {})
        if m["cli"] not in scripts:
            res.err(f"cli {m['cli']!r} is not a [project.scripts] entry of pyproject.toml ({', '.join(scripts)})")
    if has("hero", str):
        check_rel_file(res, frame, "hero", m["hero"])
    if not (frame.path / "uv.lock").is_file():
        res.err("uv.lock missing: CI runs `uv sync --frozen`")
    if not (frame.path / "README.md").is_file():
        res.err("README.md missing")

    # ---- engine wiring: the host frame vs. its dependents
    deps = frame.path_sources - {frame.slug}
    for dep in sorted(deps):
        if dep not in everyone:
            res.err(f"pyproject path source ../{dep} is not a frame in frames/")
    if has("engine", str):
        hosts = [f.slug for f in everyone.values() if f.meta.get("engine") == "engine"]
        if m["engine"] == "standalone" and deps:
            res.err(f"engine 'standalone' but pyproject depends on {', '.join(sorted(deps))}")
        if m["engine"] == "stinger" and not any(h in deps for h in hosts):
            res.err(f"engine 'stinger' but pyproject has no path source to the engine host ({', '.join(hosts)})")
        if m["engine"] == "engine" and deps:
            res.err("the engine host must not depend on another frame")

    # ---- Tiger Beetle: an honest reconstruction, with the disclaimer wherever the name is prominent
    if has("name", str) and "tiger beetle" in m["name"].lower():
        readme = frame.path / "README.md"
        if readme.is_file() and not TIGER_DISCLAIMER.search(readme.read_text(encoding="utf-8")):
            res.err("README must carry: 'Not affiliated with or endorsed by the maker of the Tiger Beetle frame.'")

    # ---- enrichment
    if has("tagline", str):
        if not m["tagline"].strip():
            res.err("tagline: must not be empty")
        elif len(m["tagline"]) > 60:
            res.err(f"tagline: {len(m['tagline'])} characters, the limit is 60")
    if has("highlights", list):
        str_list(res, "highlights", m["highlights"], 3, 5)
    if has("specs", dict):
        specs = m["specs"]
        if not all(isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip() for k, v in specs.items()):
            res.err("specs: every label and value must be a non-empty string")
        if not 6 <= len(specs) <= 12:
            res.err(f"specs: {len(specs)} entries, expected 6..12")
    if has("accent", str) and not HEX.match(m["accent"]):
        res.err(f"accent {m['accent']!r} is not a #rrggbb colour")
    if has("materials", list):
        str_list(res, "materials", m["materials"], 1)
    if has("gallery", list):
        items = m["gallery"]
        if not 6 <= len(items) <= 12:
            res.err(f"gallery: {len(items)} images, expected 6..12")
        files = []
        for i, item in enumerate(items):
            where = f"gallery[{i}]"
            if not isinstance(item, dict) or set(item) - {"file", "caption"}:
                res.err(f"{where}: expected {{'file', 'caption'}}, got {item!r}")
                continue
            check_rel_file(res, frame, f"{where}.file", item.get("file"))
            if not isinstance(item.get("caption"), str) or not item["caption"].strip():
                res.err(f"{where}.caption: must be a non-empty string")
            files.append(item.get("file"))
        if len(set(files)) != len(files):
            res.warn("gallery: the same image appears twice")
    if has("downloads", dict):
        dl = m["downloads"]
        if not dl:
            res.err("downloads: expected at least one of cnc / print / assembly")
        for kind, paths in dl.items():
            if kind not in DOWNLOAD_KINDS:
                res.err(f"downloads.{kind}: unknown kind (allowed: {', '.join(DOWNLOAD_KINDS)})")
                continue
            if not isinstance(paths, list) or not paths:
                res.err(f"downloads.{kind}: expected a non-empty list of paths")
                continue
            for i, p in enumerate(paths):
                check_rel_file(res, frame, f"downloads.{kind}[{i}]", p)
                if isinstance(p, str) and not p.startswith("exports/"):
                    res.warn(f"downloads.{kind}[{i}]: {p!r} is outside exports/ and will not be in the release zip")
    if has("lineage", list):
        for i, item in enumerate(m["lineage"]):
            where = f"lineage[{i}]"
            if not isinstance(item, dict) or set(item) != {"slug", "relation"}:
                res.err(f"{where}: expected {{'slug', 'relation'}}, got {item!r}")
                continue
            if item["slug"] not in everyone:
                res.err(f"{where}.slug: {item['slug']!r} is not a frame")
            elif item["slug"] == frame.slug:
                res.err(f"{where}.slug: a frame cannot descend from itself")
            if not isinstance(item["relation"], str) or not item["relation"].strip():
                res.err(f"{where}.relation: must be a non-empty string")
    if has("verified", dict):
        v = m["verified"]
        if set(v) - {"checks", "tests", "date"} or not {"checks", "tests", "date"} <= set(v):
            res.err(f"verified: expected exactly checks / tests / date, got {sorted(v)}")
        if "checks" in v and (not isinstance(v["checks"], str) or not v["checks"].strip()):
            res.err("verified.checks: must be a non-empty string")
        if "tests" in v and not (isinstance(v["tests"], int) and not isinstance(v["tests"], bool) and v["tests"] >= 0):
            res.err(f"verified.tests: expected a non-negative integer, got {v['tests']!r}")
        if "date" in v:
            try:
                day = dt.date.fromisoformat(v["date"]) if isinstance(v["date"], str) else None
            except ValueError:
                day = None
            if day is None or len(v["date"]) != 10:
                res.err(f"verified.date: expected YYYY-MM-DD, got {v['date']!r}")
            elif day > dt.date.today() + dt.timedelta(days=1):
                res.err(f"verified.date: {v['date']} is in the future")
    if has("tags", list):
        for t in str_list(res, "tags", m["tags"], 1):
            if not TAG.match(t):
                res.err(f"tags: {t!r} is not lowercase kebab-case")
    return res


def cross_checks(frames: list[Frame]) -> list[str]:
    errors = []
    for key in ("package", "cli", "display_name"):
        seen: dict[str, str] = {}
        for f in frames:
            v = f.meta.get(key)
            if isinstance(v, str):
                if v in seen:
                    errors.append(f"{key} {v!r} is used by both {seen[v]} and {f.slug}")
                seen[v] = f.slug
    hosts = [f.slug for f in frames if f.meta.get("engine") == "engine"]
    if len(hosts) > 1:
        errors.append(f"more than one engine host: {', '.join(hosts)}")
    if any(f.meta.get("engine") == "stinger" for f in frames) and not hosts:
        errors.append("frames use engine 'stinger' but no frame has engine 'engine'")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*", help="only these frames (default: all)")
    ap.add_argument("--seed", action="store_true", help="only require the seeded keys")
    ap.add_argument("--quiet", "-q", action="store_true", help="print problems only")
    args = ap.parse_args(argv)

    try:
        frames = load()
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        print(f"catalog: cannot load the frames: {exc}")
        return 1
    if not frames:
        print("catalog: no frames/*/frame.json found")
        return 1
    everyone = by_slug(frames)
    unknown = [s for s in args.slugs if s not in everyone]
    if unknown:
        print(f"catalog: unknown frame(s) {', '.join(unknown)}")
        return 2
    chosen = [everyone[s] for s in args.slugs] if args.slugs else frames

    gha = os.environ.get("GITHUB_ACTIONS") == "true"
    n_err = n_warn = 0
    for frame in chosen:
        res = validate_frame(frame, everyone, args.seed)
        n_err += len(res.errors)
        n_warn += len(res.warnings)
        if not res.errors and not res.warnings:
            if not args.quiet:
                print(f"ok    {frame.slug}")
            continue
        print(f"{'FAIL' if res.errors else 'warn'}  {frame.slug}")
        rel = os.path.relpath(frame.path / "frame.json", ROOT)
        for e in res.errors:
            print(f"      error: {e}")
            if gha:
                print(f"::error file={rel},title=frame.json contract::{e}")
        for w in res.warnings:
            print(f"      warning: {w}")
            if gha:
                print(f"::warning file={rel},title=frame.json contract::{w}")
    for e in cross_checks(frames):
        n_err += 1
        print(f"FAIL  catalog: {e}")
    mode = "seed keys" if args.seed else "full contract"
    verdict = "FAIL" if n_err else "OK"
    lines = {COLLECTIONS.get(c, repr(c)): n for c, n in collection_counts(frames).items() if n}
    print(f"catalog: {len(frames)} frames in {len(lines)} lines ({', '.join(f'{k} {n}' for k, n in lines.items())})")
    print(f"catalog: {verdict}: {len(chosen)} frame(s), {n_err} error(s), {n_warn} warning(s) ({mode})")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
