"""Self-tests for the README tools (stdlib unittest): python3 -m unittest discover -s tools/readme -t tools/readme"""

from __future__ import annotations

import contextlib
import io
import re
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
        cls.stats = readme_data.stats(cls.frames)  # counted once, so a file written meanwhile cannot flip a test

    def test_every_frame_is_listed_once(self):
        out = gen_table.render(SKELETON, self.frames, st=self.stats)
        for f in self.frames:
            self.assertEqual(out.count(f"](frames/{f.slug}/)"), 1, f.slug)

    def test_render_is_idempotent_and_keeps_the_rest(self):
        once = gen_table.render(SKELETON, self.frames, st=self.stats)
        self.assertEqual(gen_table.render(once, self.frames, st=self.stats), once)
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


class Lines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = readme_data.load_frames()

    def test_lines_follow_the_catalog(self):
        known = readme_data.catalog_collections()
        self.assertIsNotNone(known, "tools/catalog/catalog.py is missing")
        self.assertEqual([line.key for line in readme_data.LINES], list(known))
        self.assertEqual([line.name for line in readme_data.LINES], list(known.values()))

    def test_every_line_has_readme_copy(self):
        copy = {line.key for line in readme_data._COPY}
        for line in readme_data.LINES:
            self.assertIn(line.key, copy, f"add the README's pitch for {line.name} to readme_data._COPY")

    def test_every_frame_is_in_a_known_line(self):
        keys = {line.key for line in readme_data.LINES}
        strays = [f.slug for f in self.frames if f.meta.get("collection") not in keys]
        self.assertEqual(strays, [])

    def test_story_orders_name_frames_of_that_line(self):
        line_of = {f.slug: f.meta.get("collection") for f in self.frames}
        for line in readme_data.LINES:
            for slug in line.order:
                self.assertEqual(line_of.get(slug), line.key, f"{line.name} lists {slug!r}")

    def test_number_words(self):
        words = {0: "zero", 5: "five", 17: "seventeen", 20: "twenty", 28: "twenty-eight", 99: "ninety-nine"}
        for n, word in words.items():
            self.assertEqual(readme_data.number_word(n), word)
        self.assertEqual(readme_data.number_word(1234), "1,234")

    def test_tpu_parts_count_as_printed_parts(self):
        f = readme_data.Frame("x", {"verified": {"checks": "34/34 frame checks, 4/4 TPU parts (7/7 each)", "tests": 3}})
        self.assertEqual(f.printed_parts, (4, 4))
        self.assertEqual(f.frame_checks, (34, 34))
        self.assertTrue(f.is_verified)

    def test_small_printed_parts_count(self):
        text = "39/39 frame checks, 5/5 small printed parts (7/7 each), no clashes"
        self.assertEqual(readme_data.Frame("x", {"verified": {"checks": text, "tests": 1}}).printed_parts, (5, 5))

    def test_one_count_for_everything(self):
        def frame(checks):
            return readme_data.Frame(
                "x", {"specs": {"Printed shell": "10 designs, 2 spares"}, "verified": {"checks": checks, "tests": 1}}
            )

        f = frame("144/144 checks: carbon skeleton, arms")
        self.assertEqual(f.frame_checks, (144, 144))
        self.assertEqual(f.printed_parts, (10, 10))
        self.assertTrue(f.is_verified)
        self.assertIsNone(frame("143/144 checks: carbon skeleton, arms").printed_parts)
        f = frame("44/44 frame checks, 17/17 joint checks, 3/3 skin checks")
        self.assertEqual((f.frame_checks, f.skin_checks), ((44, 44), (3, 3)))
        self.assertIsNone(frame("17/17 joint checks").frame_checks)

    def test_every_frame_is_counted(self):
        for f in self.frames:
            if f.verified.get("checks"):
                self.assertIsNotNone(f.frame_checks, f"{f.slug}: {f.verified['checks']}")
                self.assertIsNotNone(f.printed_parts, f"{f.slug}: {f.verified['checks']}")

    def test_the_pages_state_the_test_counts_of_the_frame_files(self):
        """frame.json is held against the suite in CI (tools/ci/suite_count.py), and the hand-written pages against it."""
        table = (readme_data.ROOT / "docs" / "choosing-a-frame.md").read_text(encoding="utf-8")
        checks = (readme_data.ROOT / "docs" / "concepts" / "checks-and-analysis.md").read_text(encoding="utf-8")
        found = re.findall(r"^\|[^|\n]*\| ([^|\n]+) \| (\d+) \|$", checks, re.MULTILINE)
        for f in self.frames:
            short = f.display_name.split('"')[0].rsplit(" ", 1)[0]
            rows = [n for name, n in found if name == f.display_name] or [n for name, n in found if name == short]
            self.assertEqual(rows, [str(f.tests)], f"{f.slug} in docs/concepts/checks-and-analysis.md")
            rows = re.findall(rf"^\| {re.escape(f.display_name)} \|[^|]*\| (\d+) \|", table, re.MULTILINE)
            self.assertEqual(rows, [str(f.tests)], f"{f.slug} in docs/choosing-a-frame.md")
            page = (f.dir / "README.md").read_text(encoding="utf-8")
            said = {int(n) for n in re.findall(r"\b(\d+) tests\b", page)}
            self.assertLessEqual(said, {f.tests}, f"{f.slug}: its README states another count")

    def test_readme_prose_counts_match_the_frames(self):
        text = (readme_data.ROOT / "README.md").read_text(encoding="utf-8")
        n, lines = len(self.frames), len(readme_data.by_line(self.frames))
        word, lines_word = readme_data.number_word(n), readme_data.number_word(lines)
        expected = {
            f"{word.capitalize()} FPV drone frames.": "the headline under the badges",
            f"{lines_word.capitalize()} lines, {word} frames": "the first line of What's inside",
            f"all {word} frames": "the lineup picture's alt text",
        }
        for phrase, where in expected.items():
            self.assertTrue(phrase in text, f"README.md should say {phrase!r} ({where})")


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
