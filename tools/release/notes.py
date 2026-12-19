#!/usr/bin/env python3
"""Write the hand-written part of a GitHub Release body (stdlib only).

    python3 tools/release/notes.py v1.2.0 > notes.md

Prints the CHANGELOG.md section for the tag (a "## [1.2.0]", "## v1.2.0" or "## 1.2.0 - date"
heading, up to the next "## " heading) when there is one, then a download table with the stable
links for every frame (grouped by line, in the catalog's order; the counts come from frames/*/frame.json)
and how to check the checksums. GitHub's generated notes (the PR list) are appended after this by
`gh release create --generate-notes`.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "catalog"))

from catalog import COLLECTIONS, ROOT, collection_counts, in_collection_order, load

REPO = "w0rxbend/frameworx"
WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def spell(n: int) -> str:
    """Small counts in words ("five lines"), bigger ones in digits ("28 frames")."""
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def changelog_section(text: str, version: str) -> str | None:
    heading = re.compile(rf"^##\s+\[?v?{re.escape(version)}\]?(?:\s|$)", re.MULTILINE)
    m = heading.search(text)
    if not m:
        return None
    body_start = text.find("\n", m.start())
    body_start = len(text) if body_start < 0 else body_start + 1
    nxt = re.compile(r"^##\s", re.MULTILINE).search(text, body_start)
    body = text[body_start : nxt.start() if nxt else len(text)]
    body = re.sub(r"^\[[^\]]+\]:\s*\S+\s*$", "", body, flags=re.MULTILINE)  # drop link reference lines
    return body.strip() or None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tag", help="release tag, e.g. v1.2.0")
    ap.add_argument("--repo", default=REPO, help="owner/name used in the download links")
    args = ap.parse_args(argv)
    version = args.tag.removeprefix("v")

    parts = []
    changelog = ROOT / "CHANGELOG.md"
    section = changelog_section(changelog.read_text(encoding="utf-8"), version) if changelog.exists() else None
    if section:
        parts.append(section)

    frames = load()
    lines = [c for c, n in collection_counts(frames).items() if n]
    rows = [
        "## Downloads",
        "",
        f"{len(frames)} frames in {spell(len(lines))} lines, one zip per frame: CNC files (DXF + STEP), print files",
        "(STL + 3MF + STEP), assemblies, renders, the frame README and both licences. The newest release of",
        f"any frame is always at `https://github.com/{args.repo}/releases/latest/download/<slug>-exports.zip`.",
        "",
        "| Frame | Line | Download |",
        "|---|---|---|",
    ]
    for f in in_collection_order(frames):
        name = f.meta.get("display_name", f.slug).replace("|", "\\|")
        url = f"https://github.com/{args.repo}/releases/download/{args.tag}/{f.slug}-exports.zip"
        rows.append(f"| {name} | {COLLECTIONS.get(f.collection, '')} | [`{f.slug}-exports.zip`]({url}) |")
    if any("tiger beetle" in f.meta.get("name", "").lower() for f in frames):
        rows += [
            "",
            'Tiger Beetle 7" is a measured reconstruction traced from the owner\'s own parts; Tigerbee 5",',
            'Tigerbee 7" LR and Tiger Beetle V2 6" HD are new designs in its style. Not affiliated with or',
            "endorsed by the maker of the Tiger Beetle frame.",
        ]
    rows += [
        "",
        "Check what you downloaded: `sha256sum --check --ignore-missing SHA256SUMS`.",
        f"Every zip also carries a build provenance attestation: `gh attestation verify <zip> --repo {args.repo}`.",
        "",
        "> [!CAUTION]",
        "> Props off on the bench, LiPos in a bag, and fly within your local rules.",
    ]
    parts.append("\n".join(rows))
    print("\n\n".join(parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
