"""Self-tests for the release notes builder (stdlib unittest)."""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "catalog"))

import catalog
import notes

CHANGELOG = """# Changelog

## [Unreleased]

- still cooking

## [1.2.0] - 2026-12-18

### Added
- A frame.

## v1.1.0

- Older.

[1.2.0]: https://github.com/w0rxbend/frameworx/compare/v1.1.0...v1.2.0
"""


class NotesTests(unittest.TestCase):
    def test_section_by_keep_a_changelog_heading(self) -> None:
        self.assertEqual(notes.changelog_section(CHANGELOG, "1.2.0"), "### Added\n- A frame.")

    def test_section_by_v_heading_and_link_lines_dropped(self) -> None:
        self.assertEqual(notes.changelog_section(CHANGELOG, "1.1.0"), "- Older.")

    def test_missing_or_prefix_versions_do_not_match(self) -> None:
        self.assertIsNone(notes.changelog_section(CHANGELOG, "9.9.9"))
        self.assertIsNone(notes.changelog_section(CHANGELOG, "1.2"))

    def body(self, tag: str = "v9.9.9") -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(notes.main([tag]), 0)
        return out.getvalue()

    def test_body_links_every_frame_for_this_tag(self) -> None:
        body = self.body()
        for frame in notes.load():
            self.assertIn(f"/releases/download/v9.9.9/{frame.slug}-exports.zip", body)
        self.assertIn("SHA256SUMS", body)

    def test_table_follows_the_line_order_with_labels(self) -> None:
        rows = re.findall(r"^\| (.+?) \| (.*?) \| \[`([a-z0-9-]+)-exports\.zip`\]", self.body(), re.MULTILINE)
        frames = catalog.by_slug(catalog.load())
        self.assertEqual(len(rows), len(frames))
        ranks = [list(notes.COLLECTIONS).index(frames[slug].collection) for _, _, slug in rows]
        self.assertEqual(ranks, sorted(ranks))
        for _, label, slug in rows:
            self.assertEqual(label, notes.COLLECTIONS[frames[slug].collection])

    def test_counts_come_from_the_frame_files(self) -> None:
        on_disk = sorted((notes.ROOT / "frames").glob("*/frame.json"))
        lines = {json.loads(p.read_text(encoding="utf-8"))["collection"] for p in on_disk}
        self.assertIn(f"{len(on_disk)} frames in {notes.spell(len(lines))} lines", self.body())

    def test_spell(self) -> None:
        self.assertEqual([notes.spell(n) for n in (1, 5, 12, 28)], ["one", "five", "twelve", "28"])


if __name__ == "__main__":
    unittest.main()
