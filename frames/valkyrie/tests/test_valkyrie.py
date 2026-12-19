"""Valkyrie's invariants. The whole build takes seconds, so the suite runs every check the CLI runs, then
holds the exports, the manifest and frame.json to the code."""

import json
from math import hypot
from pathlib import Path

import pytest
from build123d import Plane

from valkyrie import accessories as ACC
from valkyrie import analysis as AN
from valkyrie import gear as G
from valkyrie import geometry as GEO
from valkyrie import params as P
from valkyrie.checks import overlap

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"


@pytest.fixture(scope="session")
def frame_rows():
    from valkyrie.checks import frame_checks

    return frame_checks()


@pytest.fixture(scope="session")
def part_rows():
    return {a.name: ACC.check(a) for a in ACC.build_all()}


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((ROOT / "frame.json").read_text(encoding="utf-8"))


# ---- the layout


def test_wheelbase_is_the_motor_diagonal():
    for a, b in (("front_right", "rear_left"), ("front_left", "rear_right")):
        (x0, y0), (x1, y1) = P.MOTORS[a], P.MOTORS[b]
        assert hypot(x1 - x0, y1 - y0) == pytest.approx(P.WHEELBASE, abs=0.05)


def test_deadcat_spreads_the_front_motors_and_mirrors_left_to_right():
    (fx, fy), (rx, ry) = P.MOTORS["front_right"], P.MOTORS["rear_right"]
    assert P.LAYOUT == "deadcat"
    assert fx > rx and fy < -ry  # the front pair sits wider and shorter than the rear pair
    assert P.MOTORS["front_left"] == (-fx, fy) and P.MOTORS["rear_left"] == (-rx, ry)


def test_the_carbon_is_mirror_symmetric():
    for name, make in GEO.PLATES.items():
        face = make().face
        leftover = face - face.mirror(Plane.YZ)
        assert leftover is None or leftover.area < 0.5, name


def test_one_plate_with_the_arms_in_it():
    assert P.ARCH == "unibody" and set(GEO.PLATES) == {"main_plate", "top_deck"}
    assert 6.0 <= P.T_ARM <= 8.0  # the Armor Line's arm band
    assert P.T_ARM == P.T_PLATE


# ---- the arms


def test_arm_width_follows_the_moment():
    assert P.arm_width(P.U_CLAMP) == P.W_CLAMP
    assert P.arm_width(P.U_MOTOR) == pytest.approx(P.W_MIN)
    ws = [P.arm_width(u) for u in range(0, int(P.U_MOTOR), 4)]
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))


def test_arm_taper_is_as_strong_up_as_a_full_width_arm_and_lighter():
    rows = {r.name: r for r in AN.arm_study()}
    full = rows[f"uniform {P.W_CLAMP:g} mm, {P.T_ARM:g} mm"]
    chosen = AN.chosen()
    assert chosen.f_vertical == pytest.approx(full.f_vertical, rel=0.02)
    assert chosen.mass < full.mass
    assert chosen.f_vertical >= 780.0
    assert chosen.freq >= 130.0


# ---- the checks the CLI runs


def test_every_skeleton_check_passes(frame_rows):
    assert len(frame_rows) == 29
    assert not [r for r in frame_rows if not r[1]]


def test_every_printed_part_passes_its_seven_checks(part_rows):
    assert all(len(rows) == 7 for rows in part_rows.values())
    assert not [(n, r[0], r[2]) for n, rows in part_rows.items() for r in rows if not r[1]]


def test_no_two_printed_parts_clash():
    assert not ACC.clashes()


def test_it_stands_on_its_legs_with_the_belly_clear():
    from valkyrie.checks import skin_checks

    rows = skin_checks()
    assert rows and all(r[1] for r in rows)
    legs = [p for a in ACC.assembly() if a.name == "landing_leg" for p in (a.part, *a.instances)]
    assert len(legs) == 4
    assert all(p.bounding_box().min.Z == pytest.approx(P.Z_GROUND, abs=1e-3) for p in legs)
    assert P.Z_BELLY - P.Z_GROUND >= 10.0


# ---- key clearances


def test_props_clear_each_other_and_the_lollipop():
    assert AN.min_tip_gap() >= P.TIP_GAP_MIN
    lolly = G.lollipop()
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


def test_the_motor_screw_heads_have_room_under_every_pad():
    heads = [G.screw_heads(q) for q in P.QUADS]
    for a in ACC.assembly():
        for p in (a.part, *a.instances):
            assert all(overlap(p, h) < 1e-3 for h in heads), a.name


def test_the_shell_clears_the_camera_through_its_whole_tilt():
    sweep = G.camera_sweep(0.0)
    for a in ACC.assembly():
        if "camera" not in a.holds:
            assert overlap(a.part, sweep) < 1e-3, a.name


def test_the_shells_are_symmetric_and_split_on_the_plates_mid_plane():
    from valkyrie import shell as S

    top, belly = S.fuselage_top().bounding_box(), S.belly_tub().bounding_box()
    for bb in (top, belly):
        assert bb.min.X == pytest.approx(-bb.max.X, abs=0.05)
    assert top.min.Z >= P.Z_SPLIT - 1e-3
    assert belly.max.Z <= P.Z_SPLIT + 1e-3


def test_the_four_corner_parts_print_from_one_file():
    for a in ACC.build_all():
        for p in a.instances:
            assert p.volume == pytest.approx(a.part.volume, rel=0.01), a.name


# ---- the exports


def test_the_manifest_agrees_with_the_code(manifest):
    parts = ACC.build_all()
    assert manifest["wheelbase"] == P.WHEELBASE and manifest["layout"] == P.LAYOUT
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}
    assert [r["part"] for r in manifest["carbon"]] == list(GEO.PLATES)
    assert [r["part"] for r in manifest["printed"]] == [a.name for a in parts]
    for row, a in zip(manifest["printed"], parts, strict=True):
        assert (row["title"], row["qty"], row["material"]) == (a.title, a.qty, a.material)
        assert row["volume_cm3"] == pytest.approx(a.part.volume / 1000, abs=0.011), a.name
    assert manifest["carbon_mass_g"] == pytest.approx(sum(r["mass_g"] * r["qty"] for r in manifest["carbon"]), abs=0.11)
    assert manifest["skin_mass_g"] == pytest.approx(
        sum(r["mass_g_solid"] * r["qty"] for r in manifest["printed"]), abs=0.11
    )
    assert manifest["arm"]["name"] == AN.chosen().name
    assert manifest["prop"]["min_tip_gap"] == round(AN.min_tip_gap(), 1)
    assert manifest["printed_clashes"] == []


def test_every_export_is_in_the_manifest_and_nothing_stale_is_left(manifest):
    cnc = {f"{r['file']}{ext}" for r in manifest["carbon"] for ext in (".dxf", ".step", ".stl")}
    assert {p.name for p in (EXPORTS / "cnc").iterdir()} == cnc
    for sub in ("stl", "3mf", "step"):
        want = {f"{r['part']}.{sub}" for r in manifest["printed"]}
        assert {p.name for p in (EXPORTS / "print" / sub).iterdir()} == want, sub
    assembly = {p.name for p in (EXPORTS / "assembly").iterdir()}
    assert {"valkyrie_frame.step", "valkyrie_frame.stl", "valkyrie_complete.step", "valkyrie_complete.stl"} <= assembly
    assert "error" not in manifest["freecad"], manifest["freecad"]
    if "objects" in manifest["freecad"]:
        assert "Valkyrie-7inch.FCStd" in assembly
    assert not [n for n in assembly if n.endswith(".FCBak")]


def test_frame_json_agrees_with_the_code(meta, manifest):
    from valkyrie.gallery import CAPTIONS

    assert meta["wheelbase_mm"] == round(P.WHEELBASE, 1)
    assert meta["props_in"] == round(P.PROP_D / 25.4) == meta["size_in"]
    assert meta["specs"]["Wheelbase"] == f"{P.WHEELBASE:g} mm"
    assert meta["specs"]["Plate"].startswith(f"{P.T_PLATE:g} mm carbon")
    assert meta["specs"]["Deck"] == f"{P.T_DECK:g} mm carbon"
    assert meta["specs"]["Carbon mass"].startswith(f"{manifest['carbon_mass_g']:g} g")
    assert f"{manifest['skin_mass_g']:g} g" in meta["specs"]["Printed shell"]
    assert meta["specs"]["Belly clearance"] == f"{P.Z_BELLY - P.Z_GROUND:g} mm"
    captions = dict(CAPTIONS)
    for item in meta["gallery"]:
        assert item["caption"] == captions[Path(item["file"]).name]
    files = [meta["hero"], *(g["file"] for g in meta["gallery"]), *(f for v in meta["downloads"].values() for f in v)]
    assert all((ROOT / f).is_file() for f in files)
    assert meta["verified"]["tests"] == len([n for n in globals() if n.startswith("test_")])
