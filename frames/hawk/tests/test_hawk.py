"""Hawk 7" as a whole: its layout, its symmetry, every check, the lists a builder works from, the exports and
frame.json. What each module promises, and that its checks bite, is in that module's own test file."""

import inspect
import json
import warnings
import zipfile
from dataclasses import replace
from importlib import import_module
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
import pytest
from build123d import CenterOf, Compound, Plane, Vector, export_step, import_step
from scipy.ndimage import distance_transform_edt

from hawk import accessories as ACC
from hawk import aircraft as X
from hawk import analysis as AN
from hawk import arm_module as M
from hawk import bay, body, carbon, checks, export, gallery, hardware, printcheck, render, service, shapes, tail
from hawk import fastening as F
from hawk import gear as G
from hawk import geometry as GEO
from hawk import layout as L
from hawk import params as P
from hawk.export import FCSTD, OUT, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `hawk export` first")
SHARED = [ACC, X, AN, M, bay, carbon, checks, export, F, gallery, G, GEO, hardware, printcheck, render, service, shapes]


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((FRAME / "frame.json").read_text(encoding="utf-8"))


def mass_of(part) -> tuple:
    """(volume, centre, matrix of inertia): two solids that share all three and their box are one shape here. The
    exact intersection of a part with itself says the same, and takes minutes."""
    return part.volume, tuple(part.center(CenterOf.MASS)), np.array(part.matrix_of_inertia)


# ---- the layout ----------------------------------------------------------------------------------------------------
def test_motors_are_symmetric_and_match_the_wheelbase():
    """A deadcat: every motor as far out as on Griffin, the front arms swept back out of the camera's picture."""
    assert P.LAYOUT == "deadcat"
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
        assert P.MOTORS[q.replace("right", "left")][0] == pytest.approx(-abs(x))
        assert hypot(x, y) == pytest.approx(L.U_MOTOR)
    assert P.WHEELBASE == pytest.approx(2 * L.U_MOTOR)  # the circle all four stand on; no two are square across it
    (x0, y0), (x1, y1) = P.MOTORS["front_right"], P.MOTORS["rear_left"]
    assert hypot(x1 - x0, y1 - y0) == pytest.approx(305.5, abs=0.05)
    angle = {q: degrees(atan2(abs(y), abs(x))) for q, (x, y) in P.MOTORS.items()}
    assert angle["front_right"] == angle["front_left"] == pytest.approx(39.4, abs=0.05)
    assert angle["rear_right"] == angle["rear_left"] == pytest.approx(46.2, abs=0.05)


SIDE = (-150.0, -50.0, 1500, 700)  # y, z of the side view's lower corner; its columns and rows
SIBLINGS = ("griffin", "eagle")


def side_view(package: str, whole: bool = False) -> np.ndarray:
    """The canopy and the tail pod as one shape from the side, or the whole aircraft, a pixel each LOOK_PIXEL."""
    body_, tail_, craft, service_ = (import_module(f"{package}.{m}") for m in ("body", "tail", "aircraft", "service"))
    parts = list(craft.world().values()) if whole else [body_.canopy(), tail_.pod()]
    triangles = np.concatenate([service_._triangles(p) for p in parts])
    return np.isfinite(service_.depth_map(triangles, (1.0, 0.0, 0.0), SIDE))


@pytest.mark.parametrize("sibling", SIBLINGS)
def test_the_signature_reads_in_the_silhouette(monkeypatch, sibling):
    """The level plate and both ends leaning out under it, not only the colour: the side view of Hawk's canopy and tail
    pod leaves Griffin's and Eagle's by 8 mm and more at both ends. On the whole aircraft the motors and the boots
    stand in front of much of it: that figure is printed for the README, and nothing is asked of it but that there is
    one."""
    monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
    apart = {}
    for whole in (False, True):
        ours, theirs = side_view(P.SLUG, whole), side_view(sibling, whole)
        far = np.maximum(distance_transform_edt(~theirs) * ours, distance_transform_edt(~ours) * theirs)
        middle = ours.shape[1] // 2
        apart[whole] = [float(half.max()) * service.LOOK_PIXEL for half in (far[:, :middle], far[:, middle:])]
        print(f"side view, mm from {sibling}'s, whole aircraft {whole}: tail, nose", np.round(apart[whole], 1))
    assert min(apart[False]) >= 8.0 and max(apart[True]) > 0.0


def test_both_ends_lean_out_at_one_angle_and_the_plates_are_level():
    """From the side the prow and the tail are straight lines, mirrored; the canopy's roof and the pod's are level."""
    seen = side_view(P.SLUG)
    ys = lambda z: np.nonzero(seen[round((z + 50.0) / service.LOOK_PIXEL)])[0] * service.LOOK_PIXEL - 150.0  # noqa: E731
    nose = {z: ys(z).max() for z in (4.0, 12.0, 20.0, 28.0, 36.0, 42.0)}
    aft = {z: ys(z).min() for z in (4.0, 14.0, 44.0, 51.0)}  # not at the video antenna's seat, which stands proud
    y0, lean = body.PROW
    assert lean == -tail.RAKE[1] and lean > 0.2
    assert all(y == pytest.approx(y0 + lean * z, abs=0.3) for z, y in nose.items()), nose
    assert all(y == pytest.approx(tail.tail_y(z), abs=0.3) for z, y in aft.items()), aft
    for part, top in ((body.canopy(), L.Z_ROOF), (tail.pod(), L.Z_POD)):
        assert part.bounding_box().max.Z == pytest.approx(top, abs=1e-3)


# ---- the action camera's base --------------------------------------------------------------------------------------
@pytest.mark.parametrize("pack", ("standard", "short"))
def test_the_action_camera_has_its_room(pack):
    """An envelope of the largest camera the base is drawn for, with its strap, on the whole aircraft: they run into
    nothing, reach into no prop's disc and stay out of the FPV picture at every tilt that is checked."""
    camera, strap = body.action_camera(), body.action_strap()
    world = X.world(pack)
    for name, part in world.items():
        assert hardware.overlap(camera, part) < 1e-3 and hardware.overlap(strap, part) < 1e-3, name
    for q, xy in L.MOTORS.items():
        assert hardware.overlap(G.keepout(xy), camera) == hardware.overlap(G.keepout(xy), strap) == 0.0, q
    gap = camera.bounding_box().min.Y - world["battery"].bounding_box().max.Y
    print(f"from the {pack} pack to the action camera: {gap:.1f} mm")
    assert gap >= 8.0
    seen = {n: p for n, p in world.items() if n != "camera"} | {"on top": camera, "its strap": strap}
    assert {t: v["blocked"] for t, v in service.check_fov(seen, L.CAM_PIVOT, X.FOV_REACH).items()} == dict.fromkeys(
        service.FOV_TILTS, 0.0
    )


def test_the_action_cameras_strap_keeps_off_the_blades():
    """Drawn tight round the bar, where it comes closest to the front props: further off than any part must be."""
    strap = body.action_strap()
    x, y0, y1, _wide = body.STRAP_SLOT
    y, half = (y0 + y1) / 2, body.STRAP[0] / 2
    outside = shapes.box(body.top(y - half), y - half, L.Z_ROOF - body.PLATE, 60.0, y + half, L.Z_ROOF)
    assert hardware.overlap(strap, outside) > 10.0  # it is there: round the bar, and not only down through the slot
    assert strap.bounding_box().min.Z < L.Z_ROOF - body.PLATE - (body.top(y) - x) + 1.0
    gap = min(strap.distance_to(p) for p in G.props().values())
    print(f"from the action camera's strap to a blade's disc: {gap:.2f} mm")
    assert gap >= P.PROP_MARGIN


def test_the_action_cameras_study_is_of_this_frame():
    """What the README quotes from it: the props in its picture, the strap's gap, the flags and the roof's edge."""
    found = json.loads((FRAME / "studies" / "action_camera.json").read_text(encoding="utf-8"))
    world, skin = X.world("standard"), body.canopy()
    for view in body.ACTION_VIEWS:
        look = lambda s, v=view: service.check_fov(s, body.action_view(), 0.0, (0.0,), v)[0.0]["blocked"]  # noqa: E731
        said = found["crosses_its_own_picture_percent"]["{:g} x {:g} deg".format(*view)]
        assert said == {"props": look(G.props()), "aircraft": look(world)}
        assert said["aircraft"] == 0.0 and said["props"] > 0.0
    gap = min(body.action_strap().distance_to(p) for p in G.props().values())
    edge = (skin & shapes.box(-10.0, 55.0, L.Z_ROOF - 0.01, 10.0, 95.0, L.Z_ROOF)).bounding_box().max.Y
    assert found["strap_to_the_blades_mm"] == round(gap, 1)
    assert found["flags_ahead_of_the_roof_mm"] == round(skin.bounding_box().max.Y - edge, 1)
    assert found["envelope_over_the_edge_mm"] == round(body.ACTION_Y + body.ACTION[1] - edge, 1)


def test_a_long_packs_stop_stands_where_the_action_camera_would():
    """The README says it: with the 103 mm pack the base stays empty."""
    assert hardware.overlap(body.action_camera(), X.world("long")["front_stop"]) > 1.0


def test_an_action_camera_further_ahead_bites():
    """5 mm further ahead it stands in the picture: the base's place is not a matter of taste."""
    ahead = body.action_camera().translate((0.0, 5.0, 0.0))
    seen = service.check_fov({"canopy": body.canopy(), "camera on top": ahead}, L.CAM_PIVOT, X.FOV_REACH)
    assert max(v["blocked"] for v in seen.values()) > 0.0


def test_the_action_camera_lies_flat_and_its_strap_holds():
    """Most of its footprint bears on the plate, and the strap goes round a bar as wide as the walls are thick."""
    w, d, _h = body.ACTION
    foot = shapes.box(-w / 2, body.ACTION_Y, L.Z_ROOF - 0.05, w / 2, body.ACTION_Y + d, L.Z_ROOF)
    # the plate's own upper edge is that high; the grooves, the slots and the camera's window are not
    assert hardware.overlap(foot, body.canopy()) / foot.volume >= 0.75
    x, y0, y1, wide = body.STRAP_SLOT
    bar = min(body.top(y) - x - wide / 2 for y in np.linspace(y0, y1, 9))
    assert bar >= L.WALL
    outside = shapes.box(x - 0.5, (y0 + y1) / 2 - 7.5, L.Z_ROOF - 14.0, x + 0.5, (y0 + y1) / 2 + 7.5, L.Z_ROOF)
    assert hardware.overlap(outside, body.canopy()) == 0.0  # it comes out into the open, not into the bay
    assert carbon.half_width((y0 + y1) / 2) < x


def test_the_frame_balances_with_the_action_camera():
    """The aircraft's own checks fly without it. Its mass is assumed, as the pack's and the motors' are."""
    middle = sum(y for _x, y in L.MOTORS.values()) / len(L.MOTORS)
    at = body.action_camera().center()
    for pack in ("standard", "short"):
        total, (_x, y, z) = X.balance(pack)
        y, z = ((total * a + body.ACTION_G * b) / (total + body.ACTION_G) for a, b in ((y, at.Y), (z, at.Z)))
        print(f"{pack} pack and {body.ACTION_G:g} g on the base: {y - middle:+.1f} mm, {z - G.prop_plane():+.1f} up")
        assert abs(y - middle) <= X.BALANCE and abs(z - G.prop_plane()) <= X.BALANCE


def test_the_outlets_stay_inside_the_flat_of_the_tail(monkeypatch):
    """A wall's width of tail stands beside the outer two, over their whole height: the cut corners begin past it."""

    def room() -> float:
        xs, w, z0, z1 = tail.OUTLETS
        flat = min(carbon.half_width(max(tail.tail_y(z), tail.Y_END)) - tail.CORNER for z in np.linspace(z0, z1, 19))
        return flat - max(xs) - w / 2

    assert room() >= tail.TAIL_WALL
    xs, w, z0, z1 = tail.OUTLETS
    for z in (z0 + 1.0, (z0 + z1) / 2, z1 - 1.0):  # and on the solid
        y, x = tail.tail_y(z), max(xs) + w / 2
        beside = shapes.box(x + 0.1, y + 0.3, z - 0.2, x + tail.TAIL_WALL - 0.1, y + tail.TAIL_WALL - 0.3, z + 0.2)
        assert hardware.overlap(tail.pod(), beside) == pytest.approx(beside.volume, rel=1e-3), z
    monkeypatch.setattr(tail, "OUTLETS", ((-9.9, -3.3, 3.3, 9.9), 4.8, 6.0, 24.0))  # they once cut into the corners
    assert room() < 0.0


def test_props_keep_their_tip_gap():
    assert carbon.tip_gap() >= P.TIP_GAP_MIN
    assert P.PROP_D == pytest.approx(7 * 25.4)


def test_the_sandwich_stacks_without_gaps():
    plates = {k: make() for k, make in GEO.PLATES.items()}
    top = lambda n: plates[n].z + plates[n].thickness  # noqa: E731
    assert plates["floor"].z == 0.0 and top("floor") == plates["arm"].z == plates["core"].z
    assert plates["arm"].thickness == plates["core"].thickness  # both plates lie flat on the core and the arms
    assert top("arm") == plates["clamp"].z and plates["deck"].z == top("clamp") + L.BAY_H
    assert plates["arm"].count == 4 and all(p.count == 1 for n, p in plates.items() if n != "arm")
    assert 6.0 <= L.T_ARM <= 8.0  # the Armor Line's thick, replaceable arms


def test_the_skeleton_is_mirror_symmetric():
    for name in ("floor", "core", "clamp", "deck"):
        face = GEO.PLATES[name]().face
        assert (face & face.mirror(Plane.YZ)).area == pytest.approx(face.area, rel=1e-6), name
    parts = GEO.parts()
    for right, left in (("front_right", "front_left"), ("rear_right", "rear_left")):
        a, b = parts[f"arm_{right}"], parts[f"arm_{left}"]
        assert a.volume == pytest.approx(b.volume, rel=1e-6)
        assert a.bounding_box().max.X == pytest.approx(-b.bounding_box().min.X, abs=1e-6)


def test_the_skin_is_mirror_symmetric():
    _volume, centre, turning = mass_of(body.canopy())
    assert abs(centre[0]) < 0.01
    assert max(abs(turning[0][1]), abs(turning[0][2])) < 1e-3 * turning[0][0]  # nothing sits on one side only
    for make in (body.canopy, tail.pod):
        bb = make().bounding_box()
        assert bb.min.X == pytest.approx(-bb.max.X, abs=1e-3), make.__name__


def test_every_hollow_between_a_flank_and_a_root_is_there():
    """The kernel once lost the one at the nose without a word: a sharp corner, a valid solid, and every check green."""
    hollows = body._fairings()
    whole = body.outside()
    assert len(hollows) == 3
    missing = lambda part, hollow: hollow.volume - hardware.overlap(hollow, part)  # noqa: E731
    for hollow in hollows:
        assert missing(whole, hollow) < 0.5
        x, y, z = hollow.center()
        assert missing(whole - shapes.box(x - 9.0, y - 9.0, 0.0, x + 9.0, y + 9.0, z), hollow) > 10.0


# ---- the mouth, the flags and the grip -----------------------------------------------------------------------------
def behind(part, at, into) -> float:
    """mm of `part` from a point on its surface along `into`, up to the first air."""
    n = np.linalg.norm(into)
    rod = G.along(at, tuple(v / n for v in into), 0.0, 12.0, 0.1) & part
    first = min(rod.solids(), key=lambda s: s.distance_to(Vector(*at)))
    return first.volume / (np.pi * 0.05**2)


def test_the_mouths_walls_are_as_thick_as_the_skin_square_to_themselves():
    """They once were 2.3 mm upright everywhere, which left 0.94 on the two slopes beside the floor."""
    skin, (start, edge, height), (narrow, grow) = body.canopy(), body.MOUTH, body.MOUTH_FLOOR
    slopes, floor = [], []
    for y in (73.2, 74.0, 75.0, 76.0):
        half, z = narrow + grow * (y - edge), height - (y - edge)
        floor += [behind(skin, (x, y, z), (0.0, -1.0, -1.0)) for x in (0.0, half - 1.5) if y < 75.5]
        side = carbon.half_width(y) - body.belt(y) - body.FLAG
        for x in np.linspace(half + 1.5, side - 1.0, 4):
            for s in (1, -1):
                slopes.append(behind(skin, (s * x, y, z + x - half), (s, -1.0 - grow, -1.0)))
    print("the mouth's walls, mm: floor", np.round(floor, 2), "slopes", np.round(slopes, 2))
    assert len(slopes) == 32 and min(slopes) >= 1.5 and min(floor) >= 1.5
    # and its upper edge, round the lens, is blunt
    rim = [behind(skin, (x, edge, height + max(0.0, x - narrow) - 0.1), (0.0, -1.0, 0.0)) for x in (0.0, 8.0, 12.0)]
    assert min(rim) >= printcheck.THIN and edge > start


def bitten() -> float:
    """mm3 that the lens' view cuts out of the nose ahead of the mouth's start: of its floor, its slopes, the flags."""
    nose = body._loft(body._nose_stations()) - [body.mouth(), body._ahead()]
    return hardware.overlap(nose & shapes.box(-40.0, body.MOUTH[0], -1.0, 40.0, 95.0, 60.0), body.eye())


def test_the_view_passes_over_the_mouth_and_between_the_flags(monkeypatch):
    """What the picture needs is drawn open. The view is cut free on top of it, and where that took something away it
    left notches in the floor and creases in the flags."""
    assert bitten() == pytest.approx(0.0, abs=1e-3)
    ahead = body.outside() & shapes.box(-40.0, body.MOUTH[0], -1.0, 40.0, 95.0, 60.0)
    assert hardware.overlap(ahead, body.eye()) == pytest.approx(0.0, abs=1e-3)
    monkeypatch.setattr(body, "MOUTH", (*body.MOUTH[:2], body.MOUTH[2] + 2.0))
    assert bitten() > 0.1
    monkeypatch.undo()
    monkeypatch.setattr(body, "NOTCH", (14.5, 0.58))
    assert bitten() > 0.1


def test_the_flags_end_blunt():
    """The canopy is printed on its roof: the tips are first layer, and the first point to touch a wall."""
    z = L.Z_ROOF - 0.1
    y = body.PROW[0] + body.PROW[1] * z - 0.06
    tip = body.canopy() & shapes.box(10.0, y - 0.02, z - 0.02, 40.0, y + 0.02, z + 0.02)
    wide = tip.volume / 0.04**2
    print(f"a flag's tip: {wide:.2f} mm wide")
    assert len(tip.solids()) == 1 and wide >= 2.0


def test_the_grip_ends_before_the_hollows():
    """Where a groove runs on over the hollow beside an arm's root it opens like a trumpet."""
    lowest, pitch, n, deep = body.GROOVES
    heights = [lowest + pitch * i + d for i in range(n) for d in (-deep, 0.0, deep)]
    starts = {sy: min(sy * y for z in heights for _x, y in body._hollow(z, sy, -1, body.FAIRING)) for sy in (1, -1)}
    print("the hollows start at y", {sy: round(sy * y, 1) for sy, y in starts.items()})
    assert min(starts.values()) > body.GRIP_Y
    assert min(starts.values()) < 12.0  # where the grip once ended


def test_cut_file_names_keep_the_decimal_thickness():
    stem = replace(GEO.PLATES["floor"](), thickness=2.5).stem
    assert _with(Path("cnc") / stem, ".dxf").name == "floor_2.5mm_x1_weave0.dxf"


def test_only_the_frames_own_modules_know_its_name():
    """Everything else is one file for the whole Armor Line: see test_shared.py."""
    assert not {m.__name__ for m in SHARED if P.SLUG in inspect.getsource(m).lower()}
    absolute = [m.__name__ for m in SHARED if f"from {P.SLUG}" in inspect.getsource(m)]
    assert not absolute


# ---- every check ---------------------------------------------------------------------------------------------------
def test_every_check_passes_and_every_section_is_there(report):
    assert list(report) == list(checks.SECTIONS)
    failed = [(section, *row) for section, rows in report.items() for row in rows if not row[1]]
    assert not failed, failed
    text = " ".join(name for rows in report.values() for name, _ok, _detail in rows)
    for promise in (  # one of each kind: a section cannot lose a whole group of checks unseen
        "screw hole is open",
        "one cut file",
        "prop disc",
        "no bought part runs into another",
        "the camera swings",
        "FPV view at 20 deg",
        "lowest arm mode",
        "sideways",
        "N up at the motor",
        "props' discs cross",
        "opening that is not declared",
        "video antenna's nut",
        "Arm swapped",
        "Capacitor swapped",
        "trapped in all six directions",
        "every item reaches the carbon",
        "without supports",
        "layer lies on the one below",
        "whole frame under",
        "hardware list adds up",
    ):
        assert promise in text, promise


def test_report_says_no_when_one_line_fails(capsys):
    assert checks.report([("good", True, "1")])
    assert not checks.report([("good", True, "1"), ("bad", False, "2")])
    assert "FAIL  bad" in capsys.readouterr().out


def test_nothing_warns_of_a_deprecated_call():
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        M.boot_part.__wrapped__()
        bay.tray.__wrapped__()
        bay.vtx_tray.__wrapped__()
        tail.pod.__wrapped__()


# ---- the prints ----------------------------------------------------------------------------------------------------
def test_every_printed_piece_is_the_design_that_was_checked():
    """What is exported is the solid that the print checks judged, and turned back it is the part on the aircraft."""
    for acc in ACC.build_all():
        bed, checked = ACC.base.lay_on_bed(acc.part, acc.bed), acc.design.part
        for a, b in zip(mass_of(bed), mass_of(checked), strict=True):
            assert np.allclose(a, b, rtol=1e-3, atol=1e-2 * np.abs(b).max()), acc.name
        for corner in ("min", "max"):
            a, b = getattr(bed.bounding_box(), corner), getattr(checked.bounding_box(), corner)
            assert tuple(a) == pytest.approx(tuple(b), abs=0.02), acc.name
        assert len(acc.placed()) == acc.qty, acc.name


def test_every_print_says_what_holds_it():
    for acc in ACC.assembly():
        assert acc.hardware and not acc.hardware.startswith("nothing"), acc.name
    said = {a.name: a.hardware for a in ACC.build_all()}
    assert said["canopy"].startswith("2x M3 x 8 button head; 2x M3 heat-set insert")
    assert "screw" not in said["boot"] and "head" not in said["shroud"]  # no screw holds an arm's clothes


def test_the_lists_bite(monkeypatch):
    assert not [r for r in checks.list_rows() if not r[1]]
    rows = F.hardware()
    short = [{**r, "qty": r["qty"] - 1} if r["item"] == "M4 nyloc nut" else r for r in rows]
    assert not F.hardware_row(short)[1]
    light = [{**r, "mass_g": 0.0} if r["item"].startswith("M3 x 35") else r for r in rows]
    assert not F.hardware_row(light)[1]
    items = ACC.build_all()
    monkeypatch.setattr(ACC, "build_all", lambda: [a for a in items if a.name != "tray"])
    assert [r[0] for r in checks.list_rows() if not r[1]] == ["every print on the aircraft is on the print list"]
    over = [replace(a, part=a.part.translate((0, 0, 4.0))) if a.name == "tray" else a for a in items]
    over += [replace(a, name="tray_again") for a in items if a.name == "tray"]
    monkeypatch.setattr(ACC, "build_all", lambda: over)
    assert "no two prints on the list run into each other" in [r[0] for r in checks.list_rows() if not r[1]]


# ---- the hardware --------------------------------------------------------------------------------------------------
def test_every_declared_screw_is_a_known_size_and_names_real_parts():
    world = X.world()
    names = [s.name for s in F.screws()]
    assert len(names) == len(set(names))
    for s in F.screws():
        assert s.head in hardware.SIZES[s.size].heads, s.name
        assert all(n in world for n in s.clamps), s.name
        assert s.into == "nut" or s.into in world, s.name
    # both motor patterns are checked, one set is bought
    motor = [s for s in F.screws() if s.name.startswith("motor/")]
    assert len(motor) == 4 * 4 * len(carbon.MOTOR_SLOT) and sum(1 for s in motor if not s.alt) == 16
    assert all(s.length == L.T_ARM + 4.0 for s in motor)


def test_the_hardware_list_counts_every_fitted_screw():
    by_item = {r["item"]: r["qty"] for r in F.hardware()}
    fitted = [s for s in F.screws() if not s.alt]
    assert len(fitted) == 38 and F.count("head screw") == 36  # the camera brings its own two
    assert by_item["M3 x 12 button head screw"] == 16
    assert by_item["M4 x 20 button head screw"] == by_item["M4 nyloc nut"] == 4
    assert by_item["M3 nyloc nut"] == 8  # two on every stack bolt
    assert F.count("heat-set insert") == 4 and F.count("hex post") == 4 and F.count("cable tie") == 3
    assert 40.0 < F.hardware_mass() < 72.0


# ---- exports and frame.json ----------------------------------------------------------------------------------------
@needs_exports
def test_manifest_agrees_with_the_code(manifest):
    assert OUT == EXPORTS
    assert manifest["wheelbase"] == P.WHEELBASE and manifest["layout"] == P.LAYOUT
    assert manifest["motors"] == {q: [round(v, 3) for v in xy] for q, xy in P.MOTORS.items()}
    assert manifest["prop"]["min_tip_gap"] == round(carbon.tip_gap(), 1)
    assert manifest["printed_clashes"] == []
    cut = {r["part"]: r for r in manifest["carbon"]}
    assert set(cut) == set(GEO.PLATES)
    for key, make in GEO.PLATES.items():
        assert (cut[key]["thickness"], cut[key]["qty"], cut[key]["file"]) == (
            make().thickness,
            make().count,
            make().stem,
        )
    assert manifest["carbon_mass_g"] == round(carbon.masses()["carbon"], 1) == round(X.masses()["carbon"], 1)
    printed = {r["part"]: r for r in manifest["printed"]}
    assert list(printed) == [a.name for a in ACC.build_all()]
    for a in ACC.build_all():
        row = printed[a.name]
        assert (row["qty"], row["material"], row["title"]) == (a.qty, a.material, a.title)
        assert row["held_by"] == a.hardware and row["print_face"]
    assert set(manifest["weave"]["on_the_aircraft_deg"]) == set(GEO.PLATES)
    assert max(manifest["weave"]["off_an_arm_deg"].values()) <= carbon.WEAVE_MAX


@needs_exports
def test_manifest_carries_the_arm_study_the_mass_and_every_job(manifest, report):
    study = json.loads((EXPORTS / "analysis" / "studies.json").read_text(encoding="utf-8"))
    assert study == X.study()
    for key in export.STUDY_KEYS:
        assert manifest[key] == study[key]
    assert min(manifest["modes_hz"].values()) >= AN.MODE_MIN
    assert "NOT reached" not in (EXPORTS / "analysis" / "studies.txt").read_text(encoding="utf-8")
    assert manifest["frame_mass_g"] == {k: round(v, 1) for k, v in X.masses().items()}
    assert manifest["frame_mass_g"]["frame"] <= L.FRAME_LIMIT
    limits = {**X.LIMITS, **{f"{n}_{q}": v for n, v in M.LIMITS.items() for q in ("front_right", "rear_right")}}
    jobs = {r["task"]: r for r in manifest["service"]}
    assert set(jobs) == set(limits)
    lines = {name: text for rows in report.values() for name, _ok, text in rows}
    for name, job in jobs.items():
        assert job["screws"] <= limits[name], name
        assert lines[job["title"]].startswith(f"{job['screws']} screws"), name  # the figure that check prints
    assert set(manifest["view_blocked_percent"].values()) == {0.0}
    assert manifest["props_in_view_percent"] == {f"{t:g} deg": v for t, v in X.props_seen().items()}


@needs_exports
def test_manifest_lists_the_hardware_and_every_joint(manifest):
    assert manifest["hardware"] == F.hardware()
    assert manifest["hardware_mass_g"] == F.hardware_mass()
    joints = manifest["fastening"]
    assert [s["name"] for s in joints["screws"]] == [s.name for s in F.screws()]
    assert {s["access"].split(" ")[0] for s in joints["screws"]} <= {"open", "behind"}
    assert all(s["lock"] for s in joints["screws"])
    assert [c["name"] for c in joints["trapped"]] == [c.name for c in F.captures()]
    assert [b["name"] for b in joints["glued"]] == [b.name for b in F.bonds()]


@needs_exports
def test_every_export_is_there_and_nothing_stale(manifest):
    cnc = {f"{r['file']}{ext}" for r in manifest["carbon"] for ext in (".dxf", ".step", ".stl")}
    assert {p.name for p in (EXPORTS / "cnc").iterdir()} == cnc
    names = [r["part"] for r in manifest["printed"]]
    for sub, ext in (("stl", ".stl"), ("3mf", ".3mf"), ("step", ".step")):
        assert {p.name for p in (EXPORTS / "print" / sub).iterdir()} == {n + ext for n in names}, sub
    assembly = {f"{P.SLUG}_{k}{ext}" for k in ("frame", "complete") for ext in (".step", ".stl")}
    if "objects" in manifest["freecad"]:
        assembly.add(FCSTD)
    assert {p.name for p in (EXPORTS / "assembly").iterdir()} == assembly
    parts = {p.stem for p in (EXPORTS / "renders" / "parts").iterdir()}
    assert parts == set(names)


def corners(part) -> tuple:
    bb = part.bounding_box()
    return (*bb.min, *bb.max)


def misplaced(step, want: dict) -> list[str]:
    """The solids of a STEP file that do not lie where the code has them, by name and by the corners of their box."""
    found = import_step(step)
    got = {child.label: corners(child) for child in found.children}
    assert len(got) == len(found.children) == len(found.solids())
    return sorted(n for n in got.keys() | want.keys() if got.get(n) != pytest.approx(want.get(n), abs=0.01))


@needs_exports
def test_every_part_of_the_assemblies_lies_where_the_code_has_it():
    frame = {n: corners(p) for n, p in GEO.parts().items()}
    fitted = frame | {n: corners(p) for n, p in (ACC.placed() | export.screw_solids()).items()}
    assert misplaced(EXPORTS / "assembly" / f"{P.SLUG}_frame.step", frame) == []
    assert misplaced(EXPORTS / "assembly" / f"{P.SLUG}_complete.step", fitted) == []


def test_an_assembly_that_moves_its_parts_twice_bites(tmp_path):
    parts = GEO.parts()
    want = {n: corners(p) for n, p in parts.items()}
    export_step(export.assembled(parts), str(tmp_path / "good.step"))
    assert misplaced(tmp_path / "good.step", want) == []
    twice = Compound(children=[named(p.moved(p.location), n) for n, p in parts.items()])
    export_step(twice, str(tmp_path / "twice.step"))
    assert set(misplaced(tmp_path / "twice.step", want)) >= {n for n in parts if n.startswith("arm_")}
    assert {n: corners(p) for n, p in parts.items()} == want  # and the code's own parts have not moved


def named(part, name: str):
    part.label = name
    return part


def open_edges(triangles) -> int:
    """Edges that do not lie between exactly two triangles; a triangle without any area counts for nothing."""
    a, b, c = (triangles[:, i] for i in range(3))
    real = triangles[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10]
    _points, at = np.unique(np.rint(real.reshape(-1, 3) * 1e4).astype(np.int64), axis=0, return_inverse=True)
    at = at.reshape(-1, 3)
    edges = np.sort(np.vstack([at[:, [0, 1]], at[:, [1, 2]], at[:, [2, 0]]]), axis=1)
    return int((np.unique(edges, axis=0, return_counts=True)[1] != 2).sum())


@needs_exports
def test_every_exported_mesh_is_closed():
    row = np.dtype([("normal", "<3f4"), ("corners", "<3f4", (3,)), ("spare", "<u2")])
    files = sorted([*(EXPORTS / "cnc").glob("*.stl"), *(EXPORTS / "print" / "stl").glob("*.stl")])
    assert len(files) == len(GEO.PLATES) + len(ACC.build_all())
    for f in files:
        mesh = np.frombuffer(f.read_bytes(), dtype=row, offset=84)["corners"].astype(float)
        assert open_edges(mesh) == 0, f.name
    assert open_edges(mesh[1:]) == 3  # one triangle gone


@needs_exports
def test_the_freecad_document_carries_the_new_name(manifest):
    fc = manifest["freecad"]
    if "skipped" in fc:
        pytest.skip(fc["skipped"])
    assert "error" not in fc, fc
    with zipfile.ZipFile(EXPORTS / "assembly" / FCSTD) as z:
        doc = z.read("Document.xml").decode("utf-8")
    assert f'<String value="{FCSTD.removesuffix(".FCStd")}"/>' in doc  # FreeCAD labels it by file name
    assert P.LABEL in FCSTD
    fitted = sum(1 for s in F.screws() if not s.alt)
    assert fc["objects"] > len(GEO.parts()) + len(ACC.placed()) + fitted  # the screws are in it too


@needs_exports
def test_the_gallery_points_at_real_renders():
    md = (EXPORTS / "GALLERY.md").read_text(encoding="utf-8")
    refs = [line.split("](renders/")[1].rstrip(")") for line in md.splitlines() if "](renders/" in line]
    assert len(refs) >= 17 and "fastening.png" in refs
    assert all((EXPORTS / "renders" / r).is_file() for r in refs)
    on_disk = {p.relative_to(EXPORTS / "renders").as_posix() for p in (EXPORTS / "renders").rglob("*.png")}
    assert on_disk == set(refs)


def test_frame_json_agrees_with_the_code(meta, report):
    assert meta["slug"] == P.SLUG and meta["package"] == P.SLUG and meta["cli"] == P.SLUG
    assert meta["name"] == P.LABEL and meta["display_name"] == f'{P.LABEL} 7"'
    assert meta["collection"] == "armor" and meta["engine"] == "standalone"
    assert meta["size_in"] == 7 and meta["props_in"] == 7
    assert meta["wheelbase_mm"] == P.WHEELBASE
    specs, m = meta["specs"], X.masses()
    assert specs["Wheelbase"].startswith(f"{P.WHEELBASE:g} mm")
    assert f"{L.T_ARM:g} mm" in specs["Arms"]
    lowest, mode = min(X.study()["modes_hz"].values()), specs["Arm first mode"]
    assert mode.startswith(f"{lowest:.0f} Hz") and f"{AN.MODE_MIN:g} Hz" in mode
    assert specs["Carbon mass"].startswith(f"{m['carbon']:.1f} g")
    assert (
        specs["Hardware"].endswith(f"{F.hardware_mass():g} g")
        and f"{F.count('head screw')} screws" in specs["Hardware"]
    )
    assert f"{m['frame']:.0f} g" in specs["Frame mass"]
    total = sum(len(rows) for rows in report.values())
    assert meta["verified"]["checks"].startswith(f"{total}/{total} checks")
    for item in meta["gallery"]:
        assert (FRAME / item["file"]).is_file(), item
    for files in meta["downloads"].values():
        for f in files:
            assert (FRAME / f).is_file(), f
    assert (FRAME / meta["hero"]).is_file()
