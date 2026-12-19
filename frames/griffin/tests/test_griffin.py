"""Griffin 7" invariants: the arm study, the sandwich, symmetry, clearances, every check, the exports and
frame.json. The whole frame builds in seconds, so the heavy checks run once per session and are shared."""

import json
import zipfile
from math import hypot
from pathlib import Path

import pytest
from build123d import Plane

from griffin import accessories as ACC
from griffin import analysis as AN
from griffin import gear as G
from griffin import geometry as GEO
from griffin import params as P
from griffin import shell as S
from griffin.checks import carbon_mass, frame_checks, overlap, skin_checks
from griffin.export import FCSTD, LABEL, OUT, SLUG, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `griffin export` first")


@pytest.fixture(scope="session")
def frame_rows():
    return frame_checks()


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((FRAME / "frame.json").read_text(encoding="utf-8"))


# ---- the arm study -------------------------------------------------------------------------------------------


def test_arm_taper_is_as_strong_up_as_a_full_width_arm_and_lighter():
    rows = {r.name: r for r in AN.arm_study()}
    full = rows[f"uniform {P.W_CLAMP:g} mm, {P.T_ARM:g} mm"]
    chosen = AN.chosen()
    assert chosen.name.endswith(f"({LABEL})")
    assert chosen.f_vertical == pytest.approx(full.f_vertical, rel=0.02)
    assert chosen.mass < full.mass
    thin = rows[f"taper {P.W_CLAMP:g} -> {P.W_MIN:g} mm, 5 mm"]
    assert chosen.f_vertical > thin.f_vertical and chosen.k_vertical > thin.k_vertical


def test_arm_width_follows_the_moment():
    assert P.arm_width(P.U_CLAMP) == P.W_CLAMP
    assert P.arm_width(P.U_MOTOR) == P.W_MIN
    ws = [P.arm_width(u) for u in range(0, int(P.U_MOTOR) + 1, 4)]
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))


# ---- layout and the carbon sandwich --------------------------------------------------------------------------


def test_motors_are_symmetric_and_match_the_wheelbase():
    xs = {round(abs(x), 6) for x, _ in P.MOTORS.values()}
    ys = {round(abs(y), 6) for _, y in P.MOTORS.values()}
    assert len(xs) == 1 and len(ys) == 1
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
    assert 2 * hypot(next(iter(xs)), next(iter(ys))) == pytest.approx(P.WHEELBASE, abs=0.06)
    x, y = next(iter(xs)), next(iter(ys))
    if P.LAYOUT == "true_x":
        assert x == pytest.approx(y)
    elif P.LAYOUT == "wide_x":
        assert x > y


def test_props_keep_their_tip_gap():
    assert AN.min_tip_gap() >= P.TIP_GAP_MIN
    assert P.PROP_D == pytest.approx(7 * 25.4)


def test_the_sandwich_stacks_without_gaps():
    plates = {k: make() for k, make in GEO.PLATES.items()}
    assert plates["bottom_plate"].thickness == P.T_BOTTOM and plates["bottom_plate"].z == P.Z_BOTTOM
    assert plates["arm_front"].thickness == P.T_ARM and plates["arm_front"].z == P.Z_BOTTOM + P.T_BOTTOM
    assert plates["clamp_plate"].thickness == P.T_CLAMP and plates["clamp_plate"].z == P.Z_ARM + P.T_ARM
    assert plates["top_deck"].z == P.Z_FLOOR + P.BAY_H
    assert plates["arm_front"].count == plates["arm_rear"].count == 2
    assert plates["arm_rear"].thickness == P.T_ARM
    assert 6.0 <= P.T_ARM <= 8.0  # the Armor Line's thick, replaceable arms


def test_the_skeleton_is_mirror_symmetric():
    for name in ("bottom_plate", "clamp_plate", "top_deck"):
        face = GEO.PLATES[name]().face
        assert (face & face.mirror(Plane.YZ)).area == pytest.approx(face.area, rel=1e-6), name
    parts = GEO.parts()
    for right, left in (("front_right", "front_left"), ("rear_right", "rear_left")):
        a, b = parts[f"arm_{right}"], parts[f"arm_{left}"]
        assert a.volume == pytest.approx(b.volume, rel=1e-6)
        assert a.bounding_box().max.X == pytest.approx(-b.bounding_box().min.X, abs=1e-6)


def test_the_armor_is_mirror_symmetric():
    for make in (S.fuselage_top, S.belly_tub):
        bb = make().bounding_box()
        assert bb.min.X == pytest.approx(-bb.max.X, abs=1e-3), make.__name__
    for make in (S.arm_fairing, S.motor_pod, S.landing_leg):
        right, left = make("front_right"), make("front_left")
        assert right.volume == pytest.approx(left.volume, rel=1e-4), make.__name__
    pairs = [a for a in ACC.build_all() if a.name in ("roof_rail", "side_accent")]
    for a in pairs:
        assert a.part.volume == pytest.approx(a.instances[0].volume, rel=1e-4), a.name


def test_front_and_rear_arms_are_cut_separately():
    # each arm's root is a quarter of the clamp plate, which reaches further forward than back: a front arm
    # flipped into a rear corner would stand proud of the sandwich and cut into the VTX tray
    front, rear = GEO.arm("front_right").face, GEO.arm("rear_right").face
    flipped = front.mirror(Plane.XZ)
    assert (flipped - rear).area > 10.0
    assert (rear - flipped).area == pytest.approx(0.0, abs=1e-6)
    assert sum(GEO.PLATES[k]().count for k in ("arm_front", "arm_rear")) == 4


def test_cut_file_names_keep_the_decimal_thickness():
    assert _with(Path("cnc/bottom_plate_2.5mm_x1"), ".dxf").name == "bottom_plate_2.5mm_x1.dxf"


# ---- clearances ----------------------------------------------------------------------------------------------


def test_the_one_lollipop_clears_every_prop_disc():
    lolly = G.lollipop()
    assert len(lolly.solids()) == 1
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


def test_no_printed_part_reaches_into_a_prop_disc():
    for a in ACC.assembly():
        for p in (a.part, *a.instances):
            assert all(overlap(p, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values()), a.name


def test_it_stands_on_its_landing_gear_with_the_belly_well_clear():
    rows = skin_checks()
    assert rows and all(r[1] for r in rows), rows
    legs = [a for a in ACC.assembly() if a.name == "landing_leg"][0]
    lows = [p.bounding_box().min.Z for p in (legs.part, *legs.instances)]
    assert lows == pytest.approx([P.Z_GROUND] * 4, abs=1e-3)
    belly = S.belly_tub().bounding_box().min.Z
    assert belly - P.Z_GROUND >= 10.0


# ---- every check ---------------------------------------------------------------------------------------------


def test_every_skeleton_check_passes(frame_rows):
    bad = [r for r in frame_rows if not r[1]]
    assert not bad, bad


@pytest.mark.parametrize("name", [a.name for a in ACC.build_all()])
def test_every_printed_part_passes_its_print_checks(name):
    acc = next(a for a in ACC.build_all() if a.name == name)
    rows = ACC.check(acc)
    assert len(rows) == 7
    bad = [(r[0], r[2]) for r in rows if not r[1]]
    assert not bad, bad


def test_no_two_printed_parts_clash():
    assert not ACC.clashes()


# ---- exports and frame.json ----------------------------------------------------------------------------------


@needs_exports
def test_manifest_agrees_with_the_code(manifest):
    assert OUT == EXPORTS
    assert manifest["wheelbase"] == P.WHEELBASE
    assert manifest["layout"] == P.LAYOUT
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}
    assert manifest["prop"]["min_tip_gap"] == round(AN.min_tip_gap(), 1)
    assert manifest["printed_clashes"] == []
    carbon = {r["part"]: r for r in manifest["carbon"]}
    assert set(carbon) == set(GEO.PLATES)
    for key, make in GEO.PLATES.items():
        assert carbon[key]["thickness"] == make().thickness
        assert carbon[key]["qty"] == make().count
    assert manifest["carbon_mass_g"] == pytest.approx(sum(r["mass_g"] * r["qty"] for r in manifest["carbon"]), abs=0.05)
    printed = {r["part"]: r for r in manifest["printed"]}
    assert list(printed) == [a.name for a in ACC.build_all()]
    for a in ACC.build_all():
        assert printed[a.name]["qty"] == a.qty and printed[a.name]["material"] == a.material
        assert printed[a.name]["title"] == a.title
    assert manifest["arm"]["f_vertical"] == round(AN.chosen().f_vertical, 1)
    measured, _standoffs = carbon_mass()
    assert manifest["carbon_mass_g"] == pytest.approx(measured, abs=0.5)  # the cut list builds the model


@needs_exports
def test_every_export_is_there_and_nothing_stale(manifest):
    cnc = {f"{r['file']}{ext}" for r in manifest["carbon"] for ext in (".dxf", ".step", ".stl")}
    assert {p.name for p in (EXPORTS / "cnc").iterdir()} == cnc
    names = [r["part"] for r in manifest["printed"]]
    for sub, ext in (("stl", ".stl"), ("3mf", ".3mf"), ("step", ".step")):
        assert {p.name for p in (EXPORTS / "print" / sub).iterdir()} == {n + ext for n in names}, sub
    assembly = {f"{SLUG}_{k}{ext}" for k in ("frame", "complete") for ext in (".step", ".stl")}
    if "objects" in manifest["freecad"]:
        assembly.add(FCSTD)
    assert {p.name for p in (EXPORTS / "assembly").iterdir()} == assembly
    parts = {p.stem for p in (EXPORTS / "renders" / "parts").iterdir()}
    assert parts == set(names)


@needs_exports
def test_the_freecad_document_carries_the_new_name(manifest):
    fc = manifest["freecad"]
    if "skipped" in fc:
        pytest.skip(fc["skipped"])
    assert "error" not in fc, fc
    with zipfile.ZipFile(EXPORTS / "assembly" / FCSTD) as z:
        doc = z.read("Document.xml").decode("utf-8")
    assert f'<String value="{FCSTD.removesuffix(".FCStd")}"/>' in doc  # FreeCAD labels it by file name
    assert LABEL in FCSTD
    assert fc["objects"] > len(GEO.parts()) + len(ACC.assembly())


@needs_exports
def test_the_gallery_points_at_real_renders():
    md = (EXPORTS / "GALLERY.md").read_text(encoding="utf-8")
    refs = [line.split("](renders/")[1].rstrip(")") for line in md.splitlines() if "](renders/" in line]
    assert len(refs) >= 15
    assert all((EXPORTS / "renders" / r).is_file() for r in refs)


def test_frame_json_agrees_with_the_code(meta, frame_rows):
    assert meta["slug"] == SLUG and meta["package"] == SLUG and meta["cli"] == SLUG
    assert meta["name"] == LABEL and meta["display_name"] == f'{LABEL} 7"'
    assert meta["collection"] == "armor" and meta["engine"] == "standalone"
    assert meta["size_in"] == 7 and meta["props_in"] == 7
    assert meta["wheelbase_mm"] == P.WHEELBASE
    assert meta["specs"]["Wheelbase"].startswith(f"{P.WHEELBASE:g} mm")
    assert f"{P.T_ARM:g} mm" in meta["specs"]["Arms"]
    n, accs = len(frame_rows), len(ACC.build_all())
    assert f"{n}/{n} frame checks" in meta["verified"]["checks"]
    assert f"{accs}/{accs} printed parts" in meta["verified"]["checks"]
    for item in meta["gallery"]:
        assert (FRAME / item["file"]).is_file(), item
    for files in meta["downloads"].values():
        for f in files:
            assert (FRAME / f).is_file(), f
    assert (FRAME / meta["hero"]).is_file()
