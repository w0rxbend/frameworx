"""Self-tests for the test-count check (stdlib unittest)."""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import suite_count

REPORT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites name="pytest tests"><testsuite name="pytest" errors="0" failures="1" skipped="1" tests="3">
<testcase classname="t" name="a"/><testcase classname="t" name="b[x]"><skipped message="no"/></testcase>
<testcase classname="t" name="c"><failure message="no"/></testcase></testsuite></testsuites>"""


class SuiteCountTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)  # a checkout with one frame.json in it and nothing else, like CI's sparse one
        self.report = self.root / "junit.xml"
        self.report.write_text(REPORT, encoding="utf-8")

    def frame(self, tests: object) -> None:
        folder = self.root / "frames" / "swan"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "frame.json").write_text(json.dumps({"verified": {"tests": tests}}), encoding="utf-8")

    def run_it(self, *argv: str, env: dict[str, str] | None = None) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch.dict(os.environ, env or {}):
            code = suite_count.main(list(argv), self.root)
        return code, out.getvalue()

    def test_the_right_count_passes_with_skipped_and_failed_tests_in_it(self) -> None:
        self.frame(3)
        self.assertEqual(self.run_it("swan", "--junit", str(self.report))[0], 0)

    def test_a_stale_count_fails_and_says_both_numbers(self) -> None:
        self.frame(2)
        code, text = self.run_it("swan", "--junit", str(self.report), env={"GITHUB_ACTIONS": "true"})
        self.assertEqual(code, 1)
        self.assertIn("swan states 2 tests and its suite has 3", text)
        self.assertIn("::error file=frames/swan/frame.json", text)

    def test_no_number_is_no_pass(self) -> None:
        self.assertEqual(self.run_it("swan", "--junit", str(self.report))[0], 2)  # no frame.json
        for bad in (None, "3", True):
            self.frame(bad)
            self.assertEqual(self.run_it("swan", "--junit", str(self.report))[0], 2)
        self.frame(3)
        self.assertEqual(self.run_it("swan", "--junit", str(self.root / "none.xml"))[0], 2)
        self.assertEqual(self.run_it("swan")[0], 2)  # no virtual environment to collect with
        self.report.write_text("<testsuites/>", encoding="utf-8")
        self.assertEqual(self.run_it("swan", "--junit", str(self.report))[0], 2)
        broken = '<testsuites><testcase name="t"><error message="collection failure"/></testcase></testsuites>'
        self.report.write_text(broken, encoding="utf-8")
        self.assertEqual(self.run_it("swan", "--junit", str(self.report))[0], 2)

    def test_what_pytest_says_when_it_collects(self) -> None:
        self.assertEqual(suite_count.parse_collected("tests/t.py::a\n\n68 tests collected in 13.81s\n"), 68)
        self.assertEqual(suite_count.parse_collected("1 test collected in 0.01s"), 1)
        self.assertEqual(suite_count.parse_collected("5/36 tests collected (31 deselected) in 0.10s"), 36)
        self.assertIsNone(suite_count.parse_collected("no tests collected in 0.01s"))


if __name__ == "__main__":
    unittest.main()
