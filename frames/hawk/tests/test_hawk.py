"""Hawk 7" invariants: the arm study, the sandwich, deadcat symmetry, clearances (including the action camera),
every check, the fastening (and that its checks bite when a joint is wrong), the exports and frame.json. The
whole frame builds in seconds, so the heavy checks run once per session and are shared."""

import json
import warnings
import zipfile
from dataclasses import replace
from math import hypot
from pathlib import Path

import pytest
from build123d import Plane

from hawk import accessories as ACC
from hawk import analysis as AN
from hawk import fastening as F
from hawk import gear as G
from hawk import geometry as GEO
from hawk import params as P
from hawk import shell as S
from hawk.accessories.base import N_CHECKS
from hawk.checks import arm_cut_files, carbon_mass, frame_checks, overlap, skin_checks
from hawk.export import FCSTD, LABEL, OUT, SLUG, _with
from hawk.hardware import SIZES, Capture, check_capture, check_screw

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `hawk export` first")


@pytest.fixture(scope="session")
def frame_rows():
    return frame_checks()


@pytest.fixture(scope="session")
def fastening_rows():
    return F.fastening_checks()


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((FRAME / "frame.json").read_text(encoding="utf-8"))


# ---- the arm study -------------------------------------------------------------------------------------------


def test_the_arm_reaches_its_target_with_everything_the_pad_carries():
    arm = AN.chosen()
    assert arm.name.endswith(f"({LABEL})")
    assert arm.tip_mass == pytest.approx(sum(AN.tip_mass().values()))
    assert arm.tip_mass > AN.BARE_TIP + 15.0  # the ski, the collar, their bolts and the pad's carbon are counted
    assert arm.freq >= AN.TARGET_HZ > AN.BAND_HZ[1]
    assert arm.freq_bare > arm.freq and arm.torsion >= AN.TARGET_HZ
    assert AN.verdict()[0]


def test_each_change_to_the_arm_raises_its_first_mode():
    rows = AN.arm_study()
    published, carried, *steps = rows
    assert published.tip_mass == AN.V11_TIP and published.freq == pytest.approx(144, abs=3)
    assert carried.freq < published.freq  # counting what the pad carried shows where v1.1 really was
    freqs = [carried.freq, *(r.freq for r in steps)]
    assert all(b > a for a, b in zip(freqs, freqs[1:], strict=False)), freqs
    assert steps[-1].k_vertical > 4.0 * published.k_vertical


def test_arm_width_follows_the_moment():
    assert P.arm_width(P.U_CLAMP) == P.W_CLAMP
    assert P.arm_width(P.U_MOTOR) == P.W_MIN
    ws = [P.arm_width(u) for u in range(0, int(P.U_MOTOR) + 1, 4)]
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))
    assert P.U_BOLT < P.U_HULL < P.U_BOLT2 < P.U_CLAMP  # the outer bolt sits in the ears, outside the hull line


def test_the_ears_carry_the_outer_clamp_bolt_in_both_plates():
    for q in P.QUADS:
        xy = P.on_arm(q, P.U_BOLT2)
        for plate in (GEO.bottom_plate(), GEO.clamp_plate(), GEO.arm(q)):
            ring = GEO.disc(xy, P.D_M3 + 5.0) - GEO.disc(xy, P.D_M3 + 0.2)
            assert (plate.face & ring).area == pytest.approx(ring.area, rel=1e-3), (q, plate.name)


# ---- layout and the carbon sandwich --------------------------------------------------------------------------


def test_deadcat_motors_are_left_right_symmetric_and_match_the_wheelbase():
    assert P.LAYOUT == "deadcat"
    for pair in ("front", "rear"):
        rx, ry = P.MOTORS[f"{pair}_right"]
        lx, ly = P.MOTORS[f"{pair}_left"]
        assert (lx, ly) == pytest.approx((-rx, ry))
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
    (fx, fy), (rx, ry) = P.MOTORS["front_right"], P.MOTORS["rear_right"]
    assert fx - rx >= 10.0  # front props sit wider, away from the camera's view
    assert -ry > fy  # and rear ones further back
    fr, rl = P.MOTORS["front_right"], P.MOTORS["rear_left"]
    assert hypot(fr[0] - rl[0], fr[1] - rl[1]) == pytest.approx(P.WHEELBASE, abs=0.06)
    assert P.arm_len("front_right") == pytest.approx(P.arm_len("rear_right"), abs=0.5)


def test_props_keep_their_tip_gap_and_body_clearance():
    assert AN.min_tip_gap() >= P.TIP_GAP_MIN
    assert AN.body_clearance() >= P.PROP_MARGIN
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


def test_the_shell_is_mirror_symmetric():
    for make in (S.fuselage_top, S.belly_tub, S.action_shoe):
        bb = make().bounding_box()
        assert bb.min.X == pytest.approx(-bb.max.X, abs=1e-3), make.__name__
    for pair in (("front_right", "front_left"), ("rear_right", "rear_left")):
        for make in (S.arm_fairing, S.motor_pod, S.landing_leg):
            right, left = make(pair[0]), make(pair[1])
            assert right.volume == pytest.approx(left.volume, rel=1e-4), (make.__name__, pair)
    side = next(a for a in ACC.build_all() if a.name == "side_accent")
    assert side.part.volume == pytest.approx(side.instances[0].volume, rel=1e-4)


def test_front_and_rear_arms_are_cut_separately():
    # on a deadcat the front and rear arms differ in angle and length, the clamp plate reaches further forward
    # than back, and only the front roots carry the capacitor cradle's screw holes
    front, rear = GEO.arm("front_right").face, GEO.arm("rear_right").face
    flipped = front.mirror(Plane.XZ)
    assert (flipped - rear).area + (rear - flipped).area > 100.0
    assert sum(GEO.PLATES[k]().count for k in ("arm_front", "arm_rear")) == 4
    ok, detail = arm_cut_files()
    assert ok and detail == "arm_front x2, arm_rear x2"


def test_cut_file_names_keep_the_decimal_thickness():
    assert _with(Path("cnc/bottom_plate_2.5mm_x1"), ".dxf").name == "bottom_plate_2.5mm_x1.dxf"


# ---- clearances ----------------------------------------------------------------------------------------------


def test_the_one_lollipop_clears_every_prop_disc():
    lolly = G.lollipop()
    assert len(lolly.solids()) == 1
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


def test_the_action_camera_clears_the_battery_shell_and_props():
    assert P.HAS_GPS and P.HAS_ACTION_CAM
    cam, shoe, tail = G.action_cam(), S.action_shoe(), S.tail_unit()
    assert overlap(tail, G.gps()) < 1e-3
    assert overlap(shoe, cam) < 1e-3
    assert overlap(cam, G.battery()) < 1e-3
    assert overlap(cam, S.fuselage_top()) < 1e-3
    assert all(overlap(cam, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())
    assert shoe.bounding_box().min.Z == pytest.approx(P.Z_TOP, abs=1e-3)
    assert tail.bounding_box().min.Z == pytest.approx(P.Z_TOP, abs=1e-3)


def test_no_printed_part_reaches_into_a_prop_disc():
    for a in ACC.assembly():
        for p in (a.part, *a.instances):
            assert all(overlap(p, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values()), a.name


def test_it_stands_on_its_arched_skis_with_the_belly_16mm_clear():
    rows = skin_checks()
    assert len(rows) == 2 and all(r[1] for r in rows), rows
    legs = [a for a in ACC.assembly() if a.name == "landing_leg"][0]
    lows = [p.bounding_box().min.Z for p in (legs.part, *legs.instances)]
    assert lows == pytest.approx([P.Z_GROUND] * 4, abs=1e-3)
    belly = S.belly_tub().bounding_box().min.Z
    assert belly - P.Z_GROUND == pytest.approx(16.0, abs=0.05)


# ---- every check ---------------------------------------------------------------------------------------------


def test_every_skeleton_check_passes(frame_rows):
    bad = [r for r in frame_rows if not r[1]]
    assert not bad, bad
    names = [r[0] for r in frame_rows]
    assert "action camera fits the skeleton" in names
    assert "electronics, battery and motors clear each other" in names
    assert "each arm is one of the cut files (left arms turned over)" in names


@pytest.mark.parametrize("name", [a.name for a in ACC.build_all()])
def test_every_printed_part_passes_its_checks(name):
    acc = next(a for a in ACC.build_all() if a.name == name)
    rows = ACC.check(acc)
    assert len(rows) == N_CHECKS == 10
    bad = [(r[0], r[2]) for r in rows if not r[1]]
    assert not bad, bad


def test_no_two_printed_parts_clash():
    assert not ACC.clashes()


def test_nothing_warns_of_a_deprecated_call():
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        S.fuselage_top.__wrapped__()
        S.belly_tub.__wrapped__()
        S.tail_unit.__wrapped__()
        S.arm_fairing.__wrapped__("front_right")
        S.arm_fairing.__wrapped__("rear_right")
        S.landing_leg.__wrapped__("front_right")
        S.action_shoe.__wrapped__()
        S.side_accent.__wrapped__(True)


# ---- the fastening -------------------------------------------------------------------------------------------


def test_every_fastening_check_passes(fastening_rows):
    bad = [r for r in fastening_rows if not r[1]]
    assert not bad, bad
    assert len(fastening_rows) == len(F.KINDS) + 5


def test_every_printed_part_is_held_and_reaches_the_carbon():
    roots = set(F.roots())
    for acc in ACC.build_all():
        ok, chain = F.held(acc)
        assert ok, (acc.name, chain)
        assert acc.hardware, acc.name  # the manifest says what holds each part
        for name in acc.placed():
            path = F.paths()[name]
            assert path and path[0][1] in roots, name  # the chain starts on carbon or a standoff


def test_every_declared_screw_is_a_known_size_and_names_real_parts():
    world = F.world()
    names = [s.name for s in F.screws()]
    assert len(names) == len(set(names))
    for s in F.screws():
        assert s.head in SIZES[s.size].heads, s.name
        assert all(n in world for n in s.clamps), s.name
        assert s.into == "nut" or s.into in world, s.name
    # both motor patterns are checked, one set is bought
    motor = [s for s in F.screws() if s.name.startswith("motor/")]
    assert len(motor) == 4 * 4 * len(P.MOTOR_HOLES) and sum(1 for s in motor if not s.alt) == 16
    assert all(s.length == P.T_ARM + 4.0 and s.head == "socket" for s in motor)


def test_the_screw_checks_bite():
    """Move a good screw, change its length, take its counterbore or its cover away: each must be caught."""
    world = F.world()
    screws = {s.name: s for s in F.screws()}

    def kinds(s) -> set:
        return {k for k, _ in check_screw(s, world)}

    lug = screws["hull/lug_0"]
    assert kinds(lug) == set()
    x, y, z = lug.at
    assert {"hole", "thread", "seat", "head"} <= kinds(replace(lug, at=(x + 2.0, y, z)))
    assert kinds(replace(lug, length=13.0)) == {"thread", "length"}  # bottoms out in the blind bore
    assert kinds(replace(lug, length=8.0)) == {"length"}
    assert "seat" in kinds(replace(lug, at=(x, y, z - 2.0), grip=lug.grip + 2.0))  # no counterbore down there
    assert "driver" in kinds(replace(screws["frame/arm_in_front_right"], covered_by=()))  # the belly hides it
    assert "driver" in kinds(replace(screws["motor/front_right_19_0"], covered_by=()))  # the ski hides it
    assert "driver" in kinds(replace(screws["side/right_0"], bench=False))  # the frame is in the way
    assert "driver" in kinds(replace(screws["shoe/0"], bench=False))  # the frame is in the way
    assert "driver" in kinds(replace(screws["deck/stack_0"], covered_by=()))  # the battery sits on it
    assert "length" in kinds(replace(screws["pod/front_right_0"], length=12.0))  # does not clear its nut
    assert "hole" in kinds(replace(screws["cap/0"], length=20.0))  # runs into the capacitor


def test_the_capture_checks_bite():
    world, screws = F.world(), list(F.screws())
    caps = {c.name: c for c in F.captures()}
    assert all(check_capture(c, world, screws) == [] for c in caps.values())
    hull = caps["hull clamshell"]
    assert check_capture(replace(hull, parts=("fuselage_top",)), world, screws)  # alone it lifts straight off
    fairing = caps["fairing seat front_right"]
    assert check_capture(fairing, world, [])  # without its pin it lifts off the arm
    assert check_capture(replace(fairing, by=("arm_front_right",)), world, screws)  # no stops along the arm
    loose = Capture("nothing", ("battery_pad",), ("standoff_",))
    assert len(check_capture(loose, world, screws)) == 6


def test_the_hardware_list_counts_every_fitted_screw():
    rows = F.hardware()
    fitted = [s for s in F.screws() if not s.alt]
    assert sum(r["qty"] for r in rows if "screw" in r["item"]) == len(fitted)
    by_item = {r["item"]: r["qty"] for r in rows}
    assert by_item[f"M3 x {P.T_ARM + 4:g} socket head screw"] == 16
    assert by_item["M3 nyloc nut"] == sum(1 for s in fitted if s.thread == "nut")
    inserts = next(q for item, q in by_item.items() if item.startswith("M3 heat-set insert"))
    assert inserts == sum(1 for s in fitted if s.thread == "insert" and s.size == "M3")
    assert 40.0 < F.hardware_mass() < 110.0


def test_multiples_are_one_print_never_a_mirror_image():
    for acc in ACC.build_all():
        ok, detail = ACC.base.same_print(acc)
        assert ok, (acc.name, detail)
    # and the check tells a mirror image from a turned copy
    fairing = next(a for a in ACC.build_all() if a.name == "arm_fairing_front")
    mirrored = replace(fairing, instances=(fairing.part.mirror(Plane.YZ),), tags=("a", "b"))
    assert not ACC.base.same_print(mirrored)[0]


# ---- exports and frame.json ----------------------------------------------------------------------------------


@needs_exports
def test_manifest_agrees_with_the_code(manifest):
    assert OUT == EXPORTS
    assert manifest["wheelbase"] == P.WHEELBASE
    assert manifest["layout"] == P.LAYOUT
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}
    assert manifest["prop"]["min_tip_gap"] == round(AN.min_tip_gap(), 1)
    assert manifest["body_clearance"] == pytest.approx(AN.body_clearance(), abs=0.05)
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
        assert printed[a.name]["hardware"] == a.hardware and printed[a.name]["hardware"]
        assert printed[a.name]["held_by"] and printed[a.name]["print_face"].endswith("down")
    assert manifest["arm"]["f_vertical"] == round(AN.chosen().f_vertical, 1)
    assert manifest["arm"]["freq"] == round(AN.chosen().freq, 1) >= manifest["arm_target_hz"]
    measured, _standoffs = carbon_mass()
    assert manifest["carbon_mass_g"] == pytest.approx(measured, abs=0.5)  # the cut list builds the model


@needs_exports
def test_manifest_lists_the_hardware_and_every_joint(manifest):
    assert manifest["hardware"] == F.hardware()
    assert manifest["hardware_mass_g"] == F.hardware_mass()
    joints = manifest["fastening"]
    assert [s["name"] for s in joints["screws"]] == [s.name for s in F.screws()]
    assert {s["access"].split(" ")[0] for s in joints["screws"]} <= {"open", "behind", "on"}
    assert [c["name"] for c in joints["trapped"]] == [c.name for c in F.captures()]
    assert [b["part"] for b in joints["glued"]] == ["battery_pad"]
    legs = next(r for r in manifest["printed"] if r["part"] == "landing_leg")
    assert "pockets" in legs["notes"] and "16 x 16" in legs["notes"]  # the screw-head pockets are documented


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
    fitted = sum(1 for s in F.screws() if not s.alt)
    assert fc["objects"] > len(GEO.parts()) + len(ACC.placed()) + fitted  # the screws are in it too


@needs_exports
def test_the_gallery_points_at_real_renders():
    md = (EXPORTS / "GALLERY.md").read_text(encoding="utf-8")
    refs = [line.split("](renders/")[1].rstrip(")") for line in md.splitlines() if "](renders/" in line]
    assert len(refs) >= 17 and "fastening.png" in refs
    assert all((EXPORTS / "renders" / r).is_file() for r in refs)


def test_frame_json_agrees_with_the_code(meta, frame_rows, fastening_rows):
    assert meta["slug"] == SLUG and meta["package"] == SLUG and meta["cli"] == SLUG
    assert meta["name"] == LABEL and meta["display_name"] == f'{LABEL} 7"'
    assert meta["collection"] == "armor" and meta["engine"] == "standalone"
    assert meta["size_in"] == 7 and meta["props_in"] == 7
    assert meta["wheelbase_mm"] == P.WHEELBASE
    assert meta["specs"]["Wheelbase"].startswith(f"{P.WHEELBASE:g} mm")
    assert f"{P.T_ARM:g} mm" in meta["specs"]["Arms"]
    assert f"{AN.chosen().freq:.0f} Hz" in meta["specs"]["Arm first mode"]
    n, accs, joints = len(frame_rows), len(ACC.build_all()), len(fastening_rows)
    assert f"{n}/{n} frame checks" in meta["verified"]["checks"]
    assert f"{accs}/{accs} printed parts at {N_CHECKS}/{N_CHECKS}" in meta["verified"]["checks"]
    assert f"{joints}/{joints} fastening checks" in meta["verified"]["checks"]
    for item in meta["gallery"]:
        assert (FRAME / item["file"]).is_file(), item
    for files in meta["downloads"].values():
        for f in files:
            assert (FRAME / f).is_file(), f
    assert (FRAME / meta["hero"]).is_file()
