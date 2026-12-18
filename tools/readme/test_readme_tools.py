"""Self-tests for the README tools (stdlib unittest): python3 -m unittest discover -s tools/readme -t tools/readme"""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import check_links
import gen_table
import readme_data

SKELETON = (
    "# x\n\n<!-- stats:start -->\n<!-- stats:end -->\n\ntext\n\n<!-- frames:start -->\nold\n<!-- frames:end -->\n"
)


class GenTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = readme_data.load_frames()

    def test_every_frame_is_listed_once(self):
        out = gen_table.render(SKELETON, self.frames)
        for f in self.frames:
            self.assertEqual(out.count(f"](frames/{f.slug}/)"), 1, f.slug)

    def test_render_is_idempotent_and_keeps_the_rest(self):
        once = gen_table.render(SKELETON, self.frames)
        self.assertEqual(gen_table.render(once, self.frames), once)
        self.assertTrue(once.startswith("# x\n"))
        self.assertIn("\ntext\n", once)
        self.assertNotIn("\nold\n", once)

    def test_missing_markers_fail_loudly(self):
        with self.assertRaises(SystemExit):
            gen_table.render("# no markers here\n", self.frames)

    def test_check_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            readme = Path(tmp) / "README.md"
            readme.write_text(SKELETON, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gen_table.main(["--check", "--readme", str(readme)]), 1)
                self.assertEqual(gen_table.main(["--readme", str(readme)]), 0)
                self.assertEqual(gen_table.main(["--check", "--readme", str(readme)]), 0)

    def test_lines_come_in_story_order(self):
        keys = [f.meta.get("collection") for f in self.frames]
        order = [line.key for line in readme_data.LINES]
        self.assertEqual(keys, sorted(keys, key=order.index))

    def test_table_cells_escape_pipes(self):
        self.assertEqual(gen_table.md("a | b"), "a \\| b")


class Links(unittest.TestCase):
    def test_github_anchor_rules(self):
        self.assertEqual(check_links.slug("What's inside"), "whats-inside")
        self.assertEqual(check_links.slug("About the `Tiger Beetle`"), "about-the-tiger-beetle")
        self.assertEqual(check_links.slug("[Docs](docs/README.md) map"), "docs-map")
        self.assertEqual(check_links.slug("CI/CD"), "cicd")

    def test_finds_broken_links_and_skips_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "t.md"
            (Path(tmp) / "here.png").write_bytes(b"")
            md.write_text(
                "# Top\n\n## Two\n\n[a](#two) [b](#three) ![c](here.png) [d](gone.md) `[e](skip.md)`\n"
                '<img src="nope.webp">\n\n```\n[f](skip.md)\n```\n',
                encoding="utf-8",
            )
            problems = check_links.check(md)
        self.assertEqual(len(problems), 3, problems)
        self.assertTrue(any("#three" in p for p in problems))
        self.assertTrue(any("gone.md" in p for p in problems))
        self.assertTrue(any("nope.webp" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
