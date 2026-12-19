"""Hawk's invariants: the skeleton, the printed shell, the studies and the files a builder downloads.

The geometry is cached per session, so the whole suite builds the quad once (well under a minute on CI).
"""

import json
import re
from pathlib import Path

import pytest

from hawk import analysis as AN
from hawk import params as P

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"


def non_english(text: str) -> bool:
    """True if the text holds a Cyrillic letter (the guard in tools/guard does the full job repo-wide)."""
    return any(0x0400 <= ord(c) <= 0x052F for c in text)


@pytest.fixture(scope="session")
def frame_rows():
    from hawk.checks import frame_checks

    return frame_checks()


@pytest.fixture(scope="session")
def print_rows():
    from hawk import accessories as ACC

    return {a.name: ACC.check(a) for a in ACC.build_all()}


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((FRAME / "frame.json").read_text(encoding="utf-8"))


# ---- the studies ------------------------------------------------------------------------------------------------


def test_the_props_clear_each_other_and_the_fuselage(manifest):
    from math import hypot

    fr, rl = P.MOTORS["front_right"], P.MOTORS["rear_left"]
    assert hypot(fr[0] - rl[0], fr[1] - rl[1]) == pytest.approx(P.WHEELBASE, abs=0.05)
    assert AN.min_tip_gap() >= P.TIP_GAP_MIN
    assert AN.body_clearance() >= P.PROP_MARGIN
    assert manifest["body_clearance"] == pytest.approx(AN.body_clearance(), abs=0.05)


def test_deadcat_front_props_sit_wider_and_both_arm_pairs_match_in_length():
    (fx, fy), (rx, ry) = P.MOTORS["front_right"], P.MOTORS["rear_right"]
    assert P.LAYOUT == "deadcat"
    assert fx - rx >= 10.0  # the front props are pushed out sideways, away from the camera's view
    assert -ry > fy  # and the rear ones back
    assert P.arm_len("front_right") == pytest.approx(P.arm_len("rear_right"), abs=0.5)


def test_taper_is_as_strong_up_as_a_full_width_arm_and_lighter():
    rows = {r.name: r for r in AN.arm_study()}
    full = rows[f"uniform {P.W_CLAMP:g} mm, 6 mm"]
    chosen = AN.chosen()
    assert chosen.f_vertical == pytest.approx(full.f_vertical, rel=0.02)
    assert chosen.mass < full.mass
    assert chosen.f_vertical >= 850.0
    assert chosen.freq >= 140.0


def test_arm_width_follows_the_moment():
    assert P.arm_width(P.U_CLAMP) == P.W_CLAMP
    assert P.arm_width(P.U_MOTOR) == P.W_MIN
    ws = [P.arm_width(u) for u in range(0, int(P.U_MOTOR), 4)]
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))


# ---- the skeleton -----------------------------------------------------------------------------------------------


def test_every_skeleton_check_passes(frame_rows):
    assert not [r for r in frame_rows if not r[1]]


def test_the_quad_is_mirror_symmetric_left_to_right():
    from hawk import geometry as GEO

    for q in ("front", "rear"):
        rx, ry = P.MOTORS[f"{q}_right"]
        lx, ly = P.MOTORS[f"{q}_left"]
        assert (lx, ly) == pytest.approx((-rx, ry))
    parts = GEO.parts()
    for q in ("front", "rear"):
        r, left = parts[f"arm_{q}_right"].bounding_box(), parts[f"arm_{q}_left"].bounding_box()
        assert left.min.X == pytest.approx(-r.max.X, abs=1e-3)
        assert left.min.Y == pytest.approx(r.min.Y, abs=1e-3)
        assert parts[f"arm_{q}_left"].volume == pytest.approx(parts[f"arm_{q}_right"].volume, rel=1e-6)
    for name in ("bottom_plate", "clamp_plate", "top_deck"):
        bb = parts[name].bounding_box()
        assert bb.min.X == pytest.approx(-bb.max.X, abs=1e-3)


def test_each_arm_is_one_of_the_cut_files_and_front_and_rear_differ():
    from hawk import geometry as GEO
    from hawk.checks import arm_cut_files

    ok, detail = arm_cut_files()
    assert ok, detail
    plates = GEO.PLATES
    assert sum(plates[k]().count for k in plates if k.startswith("arm")) == 4
    front, rear = plates["arm_front"]().face, plates["arm_rear"]().face
    assert abs(front.area - rear.area) > 10.0  # the clamp plate is longer in front: two different arms


def test_props_clear_each_other_and_the_lollipop_clears_every_disc():
    from hawk import gear as G
    from hawk.checks import overlap

    assert AN.min_tip_gap() >= P.TIP_GAP_MIN
    lolly = G.lollipop()
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


# ---- the printed parts ------------------------------------------------------------------------------------------


def test_every_printed_part_passes_its_seven_print_checks(print_rows):
    assert len(print_rows) == 13
    for name, rows in print_rows.items():
        assert len(rows) == 7, name
        assert not [r for r in rows if not r[1]], name


def test_no_two_printed_parts_clash_and_it_stands_on_its_ski_legs():
    from hawk import accessories as ACC
    from hawk.checks import skin_checks

    assert not ACC.clashes()
    assert not [r for r in skin_checks() if not r[1]]
    legs = next(a for a in ACC.build_all() if a.name == "landing_leg")
    assert all(p.bounding_box().min.Z == pytest.approx(P.Z_GROUND, abs=1e-3) for p in (legs.part, *legs.instances))
    belly = next(a for a in ACC.build_all() if a.name == "belly_tub")
    assert belly.part.bounding_box().min.Z - P.Z_GROUND == pytest.approx(16.0, abs=0.05)


def test_the_case_is_symmetric_and_seals_on_the_waist_seam():
    from hawk import shell as S

    top, belly = S.fuselage_top().bounding_box(), S.belly_tub().bounding_box()
    for bb in (top, belly):
        assert bb.min.X == pytest.approx(-bb.max.X, abs=0.05)
    assert top.min.Z == pytest.approx(P.Z_SPLIT, abs=1e-3)
    assert belly.max.Z == pytest.approx(P.Z_SPLIT - P.GAP, abs=1e-3)
    right, left = S.side_accent(True).bounding_box(), S.side_accent(False).bounding_box()
    assert left.min.X == pytest.approx(-right.max.X, abs=1e-3)


def test_the_tail_pod_holds_the_gps_and_the_shoe_holds_the_action_camera():
    from hawk import gear as G
    from hawk import shell as S
    from hawk.checks import overlap

    assert P.HAS_GPS and P.HAS_ACTION_CAM
    tail, shoe, cam = S.tail_unit(), S.action_shoe(), G.action_cam()
    assert overlap(tail, G.gps()) < 1e-3
    assert overlap(shoe, cam) < 1e-3
    assert overlap(cam, G.battery()) < 1e-3
    assert all(overlap(cam, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())
    assert tail.bounding_box().min.Z > P.Z_TOP and shoe.bounding_box().min.Z > P.Z_TOP
    dx, dy, dz = P.sma_dir()
    assert dx == 0.0 and dy < 0 and dz == pytest.approx(0.5736, abs=1e-4)  # sin 35 deg


# ---- the files a builder downloads -------------------------------------------------------------------------------


def test_the_manifest_lists_every_cut_file_with_its_real_name(manifest):
    from hawk import geometry as GEO

    assert [r["part"] for r in manifest["carbon"]] == list(GEO.PLATES)
    for row in manifest["carbon"]:
        plate = GEO.PLATES[row["part"]]()
        assert row["thickness"] == plate.thickness and row["qty"] == plate.count
        assert row["file"] == f"{row['part']}_{plate.thickness:g}mm_x{plate.count}"
        for ext in ("dxf", "step", "stl"):
            assert (EXPORTS / "cnc" / f"{row['file']}.{ext}").is_file(), row["file"]
    total = sum(r["mass_g"] * r["qty"] for r in manifest["carbon"])
    assert manifest["carbon_mass_g"] == pytest.approx(total, abs=0.05)
    assert manifest["wheelbase"] == P.WHEELBASE
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}


def test_the_manifest_lists_every_printed_part_and_its_files(manifest):
    from hawk import accessories as ACC

    accs = {a.name: a for a in ACC.build_all()}
    assert [r["part"] for r in manifest["printed"]] == list(accs)
    for row in manifest["printed"]:
        assert row["qty"] == accs[row["part"]].qty
        for sub in ("stl", "3mf", "step"):
            assert (EXPORTS / "print" / sub / f"{row['part']}.{sub}").is_file()
    assert manifest["printed_clashes"] == []
    assert "error" not in manifest["freecad"]
    if "objects" in manifest["freecad"]:
        assert (EXPORTS / "assembly" / "Hawk-7inch.FCStd").is_file()


def test_frame_json_agrees_with_the_code(meta, manifest, frame_rows, print_rows):
    assert meta["slug"] == meta["package"] == meta["cli"] == "hawk"
    assert meta["collection"] == "armor"
    assert meta["wheelbase_mm"] == P.WHEELBASE
    assert meta["props_in"] * 25.4 == pytest.approx(P.PROP_D)
    specs = meta["specs"]
    assert specs["Wheelbase"] == f"{P.WHEELBASE:g} mm"
    assert specs["Arms"].startswith(f"{P.T_ARM:g} mm carbon")
    assert specs["Carbon mass"].startswith(f"{manifest['carbon_mass_g']:g} g")
    assert f"{manifest['skin_mass_g']:g} g" in specs["Printed shell"]
    checks = meta["verified"]["checks"]
    assert f"{len(frame_rows)}/{len(frame_rows)}" in checks
    assert f"{len(print_rows)}/{len(print_rows)}" in checks
    for item in meta["gallery"]:
        assert (FRAME / item["file"]).is_file(), item["file"]
    for files in meta["downloads"].values():
        assert all((FRAME / f).is_file() for f in files), files


def test_the_gallery_resolves_and_every_text_file_is_english(manifest):
    gallery = (EXPORTS / "GALLERY.md").read_text(encoding="utf-8")
    for rel in re.findall(r"\]\((renders/[^)]+)\)", gallery):
        assert (EXPORTS / rel).is_file(), rel
    texts = [FRAME / "README.md", FRAME / "frame.json", EXPORTS / "GALLERY.md", FRAME / "pyproject.toml"]
    texts += sorted((FRAME / "src").rglob("*.py")) + sorted((FRAME / "tests").rglob("*.py"))
    for path in texts:
        assert not non_english(path.read_text(encoding="utf-8")), path.name
    assert not non_english(json.dumps(manifest, ensure_ascii=False))  # escapes decoded
