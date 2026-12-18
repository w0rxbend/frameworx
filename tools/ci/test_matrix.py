"""Self-tests for the CI frame matrix (stdlib unittest), run against the real catalog."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matrix

FRAMES = matrix.load()
SLUGS = {f.slug for f in FRAMES}
HOST = next((f.slug for f in FRAMES if f.meta.get("engine") == "engine"), None)


def pick(changed: list[str]) -> list[str]:
    return matrix.select(FRAMES, changed)[0]


class MatrixTests(unittest.TestCase):
    def test_docs_only_change_builds_nothing(self) -> None:
        any_slug = sorted(SLUGS)[0]
        changed = [f"frames/{any_slug}/README.md", f"frames/{any_slug}/frame.json", "docs/index.md", "site/x.astro"]
        self.assertEqual(pick(changed), [])

    def test_a_frame_change_builds_that_frame(self) -> None:
        standalone = sorted(f.slug for f in FRAMES if not f.path_sources and f.slug != HOST)
        if standalone:
            self.assertEqual(pick([f"frames/{standalone[0]}/src/x.py"]), [standalone[0]])

    @unittest.skipUnless(HOST, "no engine host in this catalog")
    def test_engine_change_builds_every_dependent(self) -> None:
        chosen = pick([f"frames/{HOST}/src/{HOST}/frame.py"])
        expected = {HOST} | set(matrix.dependents(FRAMES, HOST))
        self.assertEqual(set(chosen), expected)
        self.assertGreater(len(chosen), 1)

    def test_ci_change_builds_everything(self) -> None:
        self.assertEqual(set(pick([".github/workflows/ci.yml"])), SLUGS)
        self.assertEqual(set(pick(["tools/ci/matrix.py"])), SLUGS)

    def test_output_shape_heavy_first(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(matrix.main(["--all"]), 0)
        include = json.loads(out.getvalue())["include"]
        self.assertEqual({i["slug"] for i in include}, SLUGS)
        heavy = [i["heavy"] for i in include]
        self.assertEqual(heavy, sorted(heavy, reverse=True))
        for i in include:
            self.assertEqual(set(i), {"slug", "cli", "heavy", "timeout"})


if __name__ == "__main__":
    unittest.main()
