"""The shipped files agree with the code: exports/manifest.json, frame.json, GALLERY.md, the FreeCAD document.

Fast: these read the committed exports and the parameters, they never build the geometry."""

import json
import re
import tomllib
import zipfile
from pathlib import Path

import pytest

from coral import params as P
from coral.checks import DENSITY, MASS_LIMIT, PRINT

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
FCSTD = EXPORTS / "assembly" / "Coral-5inch.FCStd"


def cyrillic(text: str) -> bool:
    """Any character from the Cyrillic block (the repo is English only; the guard checks the bytes too)."""
    return any(0x400 <= ord(c) <= 0x4FF for c in text)


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads((EXPORTS / "manifest.json").read_text())


@pytest.fixture(scope="module")
def frame() -> dict:
    return json.loads((ROOT / "frame.json").read_text())


def test_manifest_agrees_with_params(manifest):
    assert manifest["name"] == "Coral 5-inch"
    assert manifest["layout"] == "true X"
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}
    assert manifest["diagonal"] == round(P.DIAGONAL, 1)
    assert manifest["prop"] == {"diameter": P.PROP_D, "margin": P.PROP_MARGIN, "tip_gap": P.TIP_GAP}
    assert manifest["heights_z"] == {
        "deck_top": 0.0,
        "keel_bottom": P.Z_KEEL,
        "shin_end": P.Z_SPLIT,
        "foot": P.Z_FOOT,
        "ground": P.Z_GROUND,
    }


def test_manifest_frame_mass_adds_up_and_stays_in_budget(manifest):
    rows = {r["part"]: r for r in manifest["frame"]}
    assert set(rows) == set(PRINT) == {"unibody", "belly"}
    for r in rows.values():
        assert r["mass_g_solid"] == pytest.approx(r["volume_cm3"] * 1000 * DENSITY, abs=0.1)
    assert manifest["frame_mass_g"] == pytest.approx(sum(r["mass_g_solid"] for r in rows.values()), abs=0.05)
    assert manifest["frame_mass_g"] < MASS_LIMIT
    assert manifest["accessory_clashes"] == []


def test_every_printed_part_has_its_print_files(manifest):
    from coral.accessories import MODULES

    names = [r["part"] for r in manifest["frame"]] + [r["part"] for r in manifest["printed"]]
    assert sorted(r["part"] for r in manifest["printed"]) == sorted(MODULES)
    for n in names:
        for kind in ("stl", "3mf", "step"):
            f = EXPORTS / "print" / kind / f"{n}.{kind}"
            assert f.is_file() and f.stat().st_size > 0, f
    on_disk = {f.stem for kind in ("stl", "3mf", "step") for f in (EXPORTS / "print" / kind).iterdir()}
    assert on_disk == set(names), "stale print files left behind"


def test_printed_parts_are_described_in_english(manifest):
    for r in manifest["printed"]:
        assert r["title"] and r["notes"]
        assert r["material"] == ("PA-CF" if r["part"] == "leg_foot" else "TPU 95A")  # the foot is rigid, or no fuse
        assert not cyrillic(r["title"] + r["notes"]), r["part"]
    assert not cyrillic((EXPORTS / "GALLERY.md").read_text())


def test_assembly_files_and_the_freecad_document(manifest):
    for stem in ("coral_frame", "coral_complete"):
        for ext in ("step", "stl"):
            assert (EXPORTS / "assembly" / f"{stem}.{ext}").stat().st_size > 0
    fc = manifest["freecad"]
    assert "error" not in fc and fc["objects"] > 0, fc
    with zipfile.ZipFile(FCSTD) as z:
        names = z.namelist()
        doc = z.read("Document.xml").decode()
    assert "Document.xml" in names and not any(n.startswith("thumbnails/") for n in names)
    assert 'value="Coral-5inch"' in doc  # the document's label
    for obj in ("unibody", "belly", "leg_foot", "leg_tip", "battery_pad", "camera_plate", "antenna_tube"):
        assert f'value="{obj}"' in doc
    assert not list((EXPORTS / "assembly").glob("*.FCBak"))


def test_gallery_links_resolve():
    md = (EXPORTS / "GALLERY.md").read_text()
    assert md.startswith('# Coral 5" gallery')
    links = re.findall(r"\]\((renders/[^)]+)\)", md)
    assert len(links) >= 15
    for rel in links:
        assert (EXPORTS / rel).is_file(), rel


def test_frame_json_agrees_with_the_code(frame, manifest):
    assert frame["slug"] == frame["package"] == frame["cli"] == "coral"
    assert frame["display_name"] == f"{frame['name']} {frame['size_label']}" == 'Coral 5"'
    assert frame["size_in"] == 5
    assert frame["props_in"] == round(P.PROP_D / 25.4, 1) == 5.1
    assert frame["wheelbase_mm"] == manifest["diagonal"] == round(P.DIAGONAL, 1)
    assert frame["collection"] == "specials" and frame["engine"] == "standalone"
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert frame["cli"] in pyproject["project"]["scripts"]
    assert pyproject["project"]["description"].startswith("Coral 5-inch")
    assert frame["specs"]["Wheelbase"].startswith(f"{manifest['diagonal']:g} mm")
    assert f"{manifest['frame_mass_g']:g} g" in frame["specs"]["Frame mass"]


def test_frame_json_points_at_real_files(frame):
    files = [frame["hero"], *(g["file"] for g in frame["gallery"])]
    files += [f for kind in frame["downloads"].values() for f in kind]
    for f in files:
        assert (ROOT / f).is_file(), f
    assert "cnc" not in frame["downloads"]  # nothing on Coral is cut from sheet
