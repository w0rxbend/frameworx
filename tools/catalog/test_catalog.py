"""Self-tests for the catalog loader and the frame.json validator (stdlib unittest)."""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import catalog
import validate

SEED = {
    "slug": "kite",
    "name": "Kite",
    "size_label": '5"',
    "display_name": 'Kite 5"',
    "size_in": 5,
    "props_in": 5.1,
    "wheelbase_mm": 225,
    "collection": "stinger",
    "engine": "stinger",
    "package": "kite",
    "cli": "kite",
    "role": "test frame",
    "summary": "A frame that only exists in a unit test.",
    "hero": "exports/renders/hero.png",
}
RENDERS = [f"exports/renders/r{i}.png" for i in range(6)]
ENRICHED = {
    "tagline": "Small, honest, imaginary.",
    "highlights": ["one", "two", "three"],
    "specs": {f"Spec {i}": f"{i} mm" for i in range(6)},
    "accent": "#ff6a13",
    "materials": ["Carbon fibre 5 mm plate"],
    "gallery": [{"file": f, "caption": f"view {i}"} for i, f in enumerate(RENDERS)],
    "downloads": {"cnc": ["exports/cnc/arm.dxf"]},
    "lineage": [{"slug": "engine", "relation": "built on"}],
    "verified": {"checks": "12/12 frame checks", "tests": 4, "date": "2026-12-18"},
    "tags": ["freestyle", "5-inch"],
}


def make_frame(root: Path, slug: str, meta: dict, deps: tuple[str, ...] = ()) -> None:
    d = root / "frames" / slug
    pkg = meta.get("package", slug.replace("-", "_"))
    (d / "src" / pkg).mkdir(parents=True)
    (d / "src" / pkg / "__init__.py").write_text("")
    for f in ["exports/renders/hero.png", "exports/cnc/arm.dxf", *RENDERS]:
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        (d / f).write_bytes(b"x")
    (d / "README.md").write_text(f"# {meta.get('name', slug)}\n")
    (d / "uv.lock").write_text("version = 1\n")
    sources = "".join(f'{x} = {{ path = "../{x}", editable = true }}\n' for x in deps)
    (d / "pyproject.toml").write_text(
        f'[project]\nname = "{slug}"\n[project.scripts]\n{meta.get("cli", slug)} = "{pkg}.__main__:main"\n'
        + (f"[tool.uv.sources]\n{sources}" if deps else "")
    )
    (d / "frame.json").write_text(json.dumps(meta))


class CatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        engine = {**SEED, **ENRICHED, "slug": "engine", "name": "Engine", "display_name": 'Engine 5"'}
        engine.update(package="engine", cli="engine", engine="engine", lineage=[])
        make_frame(self.root, "engine", engine)
        make_frame(self.root, "kite", {**SEED, **ENRICHED}, deps=("engine",))
        loner = {**SEED, **ENRICHED, "slug": "loner", "name": "Loner", "display_name": 'Loner 5"'}
        loner.update(package="loner", cli="loner", engine="standalone", collection="specials")
        make_frame(self.root, "loner", loner)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def frames(self) -> dict[str, catalog.Frame]:
        return catalog.by_slug(catalog.load(self.root))

    def errors(self, slug: str, seed: bool = False) -> list[str]:
        everyone = self.frames()
        return validate.validate_frame(everyone[slug], everyone, seed).errors

    def edit(self, frame: str, /, **changes: object) -> None:
        path = self.root / "frames" / frame / "frame.json"
        meta = json.loads(path.read_text())
        for k, v in changes.items():
            if v is None:
                meta.pop(k, None)
            else:
                meta[k] = v
        path.write_text(json.dumps(meta))

    def test_valid_catalog(self) -> None:
        for slug in ("engine", "kite", "loner"):
            self.assertEqual(self.errors(slug), [], slug)
        self.assertEqual(validate.cross_checks(list(self.frames().values())), [])

    def test_dependents_are_found_through_path_sources(self) -> None:
        self.assertEqual(catalog.dependents(catalog.load(self.root), "engine"), ["kite"])

    def test_missing_enrichment_only_fails_the_full_contract(self) -> None:
        self.edit("kite", tagline=None, specs=None)
        self.assertEqual(self.errors("kite", seed=True), [])
        self.assertEqual(len(self.errors("kite")), 2)

    def test_types_and_ranges(self) -> None:
        self.edit("kite", wheelbase_mm="225", accent="orange", tagline="x" * 61, highlights=["a"])
        errs = " | ".join(self.errors("kite"))
        for needle in ("wheelbase_mm: expected number", "accent", "61 characters", "highlights: 1 items"):
            self.assertIn(needle, errs)

    def test_referenced_files_must_exist_inside_the_frame(self) -> None:
        self.edit("kite", hero="exports/renders/missing.png", downloads={"cnc": ["../engine/README.md"]})
        errs = " | ".join(self.errors("kite"))
        self.assertIn("missing.png' does not exist", errs)
        self.assertIn("inside the frame directory", errs)

    def test_slug_cli_and_engine_wiring(self) -> None:
        self.edit("kite", slug="other", cli="nope")
        errs = " | ".join(self.errors("kite"))
        self.assertIn("does not match the directory name", errs)
        self.assertIn("is not a [project.scripts] entry", errs)
        self.edit("loner", engine="stinger")
        self.assertIn("no path source to the engine host", " ".join(self.errors("loner")))

    def test_lineage_must_point_at_real_frames(self) -> None:
        self.edit("kite", lineage=[{"slug": "ghost", "relation": "haunted by"}])
        self.assertIn("'ghost' is not a frame", " ".join(self.errors("kite")))

    def test_duplicate_package_is_a_cross_check_error(self) -> None:
        self.edit("loner", package="kite")
        problems = validate.cross_checks(list(self.frames().values()))
        self.assertTrue(any("package 'kite'" in p for p in problems), problems)

    def test_every_line_is_accepted_and_an_unknown_one_is_not(self) -> None:
        for collection in catalog.COLLECTIONS:
            self.edit("loner", collection=collection)
            self.assertEqual(self.errors("loner"), [], collection)
        self.edit("loner", collection="armour")
        errs = " | ".join(self.errors("loner"))
        self.assertIn("collection 'armour' is not one of shell, armor, stinger, tiger, specials", errs)

    def test_armor_sorts_after_shell_and_only_shell_is_heavy(self) -> None:
        self.edit("loner", collection="armor")
        make_frame(
            self.root,
            "hull",
            {
                **SEED,
                **ENRICHED,
                "slug": "hull",
                "name": "Hull",
                "display_name": 'Hull 7"',
                "package": "hull",
                "cli": "hull",
                "engine": "standalone",
                "collection": "shell",
            },
        )
        frames = catalog.load(self.root)
        heavy = {f.slug: f.heavy for f in frames}
        self.assertEqual(heavy, {"engine": False, "hull": True, "kite": False, "loner": False})
        self.assertEqual([f.slug for f in catalog.in_collection_order(frames)], ["hull", "loner", "engine", "kite"])
        self.assertEqual(
            catalog.collection_counts(frames), {"shell": 1, "armor": 1, "stinger": 2, "tiger": 0, "specials": 0}
        )

    def test_unknown_lines_sort_last_and_are_still_counted(self) -> None:
        self.edit("kite", collection="mystery")
        frames = catalog.load(self.root)
        self.assertEqual(catalog.in_collection_order(frames)[-1].slug, "kite")
        self.assertEqual(list(catalog.collection_counts(frames))[-1], "mystery")

    def test_tiger_beetle_needs_the_disclaimer(self) -> None:
        self.edit("loner", name="Tiger Beetle Mini", display_name='Tiger Beetle Mini 5"')
        self.assertIn("Not affiliated", " ".join(self.errors("loner")))
        readme = self.root / "frames" / "loner" / "README.md"
        readme.write_text(
            "# Tiger Beetle Mini\n\nNot affiliated with or endorsed by the maker of the Tiger Beetle frame.\n"
        )
        self.assertEqual(self.errors("loner"), [])


class CollectionOrderTests(unittest.TestCase):
    def test_five_lines_in_the_house_order(self) -> None:
        self.assertEqual(
            list(catalog.COLLECTIONS.items()),
            [
                ("shell", "Shell Line"),
                ("armor", "Armor Line"),
                ("stinger", "Stinger Line"),
                ("tiger", "Tiger Line"),
                ("specials", "Specials"),
            ],
        )
        self.assertEqual(catalog.HEAVY_COLLECTIONS, {"shell"})


class RealCatalogTests(unittest.TestCase):
    """The repository's own frames: counts are computed from frames/*/frame.json, never hard-coded."""

    def run_cli(self, *argv: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(catalog.main(list(argv)), 0)
        return out.getvalue()

    def test_count_and_collections_agree_with_the_files(self) -> None:
        on_disk = sorted((catalog.ROOT / "frames").glob("*/frame.json"))
        self.assertEqual(int(self.run_cli("count")), len(on_disk))
        rows = [line.split("\t") for line in self.run_cli("collections").splitlines()]
        self.assertEqual([r[0] for r in rows][: len(catalog.COLLECTIONS)], list(catalog.COLLECTIONS))
        self.assertEqual(sum(int(r[2]) for r in rows), len(on_disk))
        by_line: dict[str, int] = {}
        for path in on_disk:
            line = json.loads(path.read_text(encoding="utf-8")).get("collection")
            by_line[line] = by_line.get(line, 0) + 1
        self.assertEqual({r[0]: int(r[2]) for r in rows if int(r[2])}, by_line)

    def test_every_frame_is_on_a_known_line(self) -> None:
        unknown = {f.slug: f.collection for f in catalog.load() if f.collection not in catalog.COLLECTIONS}
        self.assertEqual(unknown, {})

    def test_issue_forms_offer_every_frame_in_line_order(self) -> None:
        """The "Which frame?" dropdowns of the bug and build report forms list each frame once."""
        frames = catalog.by_slug(catalog.load())
        option = re.compile(r"^ {8}- (.+) \(([a-z0-9-]+)\)$", re.MULTILINE)
        for form in ("bug_report.yml", "build_report.yml"):
            text = (catalog.ROOT / ".github" / "ISSUE_TEMPLATE" / form).read_text(encoding="utf-8")
            offered = option.findall(text)
            slugs = [slug for _, slug in offered]
            self.assertEqual(sorted(slugs), sorted(frames), form)
            for label, slug in offered:
                self.assertTrue(label.startswith(frames[slug].meta["display_name"]), (form, label))
            ranks = [catalog.collection_rank(frames[s].collection) for s in slugs]
            self.assertEqual(ranks, sorted(ranks), f"{form}: frames not grouped in line order")


if __name__ == "__main__":
    unittest.main()
