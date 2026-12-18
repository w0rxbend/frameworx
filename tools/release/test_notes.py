"""Self-tests for the release notes builder (stdlib unittest)."""

from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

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

    def test_body_links_every_frame_for_this_tag(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(notes.main(["v9.9.9"]), 0)
        body = out.getvalue()
        for frame in notes.load():
            self.assertIn(f"/releases/download/v9.9.9/{frame.slug}-exports.zip", body)
        self.assertIn("SHA256SUMS", body)


if __name__ == "__main__":
    unittest.main()
