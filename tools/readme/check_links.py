#!/usr/bin/env python3
"""Check every relative link and image in Markdown files, anchors included (stdlib only).

    python3 tools/readme/check_links.py                    # README.md and CHANGELOG.md
    python3 tools/readme/check_links.py docs/faq.md ...    # any Markdown files

Looks at Markdown links and images, reference definitions, and the href / src / srcset attributes of
inline HTML. A link must point at a file or folder that exists; a #fragment must match a heading in the
target Markdown file, using GitHub's anchor rules. Links to the web (http, https, mailto) are skipped;
lychee checks those in CI. Exit 0 when everything resolves, 1 otherwise.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from functools import cache
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`\n]*`")
MD_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$")
HTML_ATTR = re.compile(r"\b(?:href|src)\s*=\s*\"([^\"]+)\"")
SRCSET = re.compile(r"\bsrcset\s*=\s*\"([^\"]+)\"")
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_HEADING_ID = re.compile(r"<(?:h[1-6]|a)\b[^>]*\b(?:id|name)\s*=\s*\"([^\"]+)\"")


def strip_code(lines: list[str]) -> list[str]:
    out, fenced = [], False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
            out.append("")
            continue
        out.append("" if fenced else INLINE_CODE.sub("", line))
    return out


def slug(heading: str) -> str:
    """GitHub's heading anchor: plain text, lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # links and images -> their text
    text = re.sub(r"<[^>]+>", "", text)  # inline HTML
    text = text.replace("`", "").lower()
    kept = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in " -_" or cat[0] in "LN" or cat == "Mn":
            kept.append(ch)
    return "".join(kept).replace(" ", "-")


@cache
def anchors(path: Path) -> frozenset[str]:
    found: set[str] = set()
    counts: dict[str, int] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    fenced = False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = HEADING.match(line)
        if m:
            base = slug(m.group(2))
            n = counts.get(base, 0)
            counts[base] = n + 1
            found.add(base if n == 0 else f"{base}-{n}")
        found.update(HTML_HEADING_ID.findall(line))
    return frozenset(found)


def targets(path: Path) -> list[tuple[int, str]]:
    out = []
    for no, line in enumerate(strip_code(path.read_text(encoding="utf-8").splitlines()), 1):
        for m in MD_LINK.finditer(line):
            out.append((no, m.group(1)))
        m = REF_DEF.match(line)
        if m:
            out.append((no, m.group(1)))
        for m in HTML_ATTR.finditer(line):
            out.append((no, m.group(1)))
        for m in SRCSET.finditer(line):
            out += [(no, part.strip().split()[0]) for part in m.group(1).split(",") if part.strip()]
    return out


def check(path: Path) -> list[str]:
    problems = []
    for no, raw in targets(path):
        link = raw.strip()
        if re.match(r"^[a-z][a-z0-9+.-]*:", link, re.IGNORECASE) or link.startswith("//"):
            continue  # http, https, mailto, data: lychee's job, not ours
        file_part, _, fragment = link.partition("#")
        file_part = unquote(file_part.split("?", 1)[0])
        target = path if not file_part else (path.parent / file_part).resolve()
        where = f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}:{no}"
        if not target.exists():
            problems.append(f"{where}: missing file: {raw}")
            continue
        is_markdown = target.is_file() and target.suffix.lower() == ".md"
        if fragment and is_markdown and unquote(fragment).lower() not in anchors(target):
            problems.append(f"{where}: no heading for #{fragment} in {target.name}")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path, help="Markdown files (default: README.md CHANGELOG.md)")
    args = ap.parse_args(argv)
    files = [p.resolve() for p in args.files] or [ROOT / "README.md", ROOT / "CHANGELOG.md"]
    problems, count = [], 0
    for f in files:
        count += len(targets(f))
        problems += check(f)
    for p in problems:
        print(p)
    status = "OK" if not problems else f"FAIL: {len(problems)} broken"
    print(f"links: {status} ({count} links and images in {len(files)} file(s), web links skipped)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
