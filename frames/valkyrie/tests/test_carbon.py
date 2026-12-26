"""The carbon: the specified plates and masses, one arm file, the weave along the arms, no hole without a
screw, and proof that each check fails on the fault it is there for."""

from dataclasses import replace
from math import cos, hypot, radians, sin

import ezdxf
import pytest
from build123d import ExportDXF, Plane, Rot, Unit, mirror

from valkyrie import carbon as C
from valkyrie import gear as G
from valkyrie import layout as L
from valkyrie import params as P
from valkyrie import shapes as SH
from valkyrie.hardware import Screw, check_joint, check_screw, overlap

UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)


def area_apart(a, b) -> float:
    return (a - b).area + (b - a).area


def bad(rows) -> list[str]:
    return [name for name, ok, _detail in rows if not ok]


def test_every_check_of_the_skeleton_passes(report):
    rows = report["the carbon skeleton"]
    assert bad(rows) == [], rows
    assert len(rows) == len(C.parts()) + 1 + 1 + len(C.PLATES) + 6


def test_the_plates_weigh_what_the_specification_says():
    m = C.masses()
    for name, grams in {"arm": 36.1, "core": 14.7, "floor": 41.2, "clamp": 52.2, "deck": 10.5}.items():
        assert m[name] == pytest.approx(grams, abs=0.1), name
    assert m["carbon"] == pytest.approx(263.0, abs=0.5)
    assert m["carbon"] == pytest.approx(sum(p.volume for n, p in C.parts().items() if "post" not in n) * C.RHO)
    assert L.SKELETON_LIMIT == 270.0  # the line's


def test_the_plan_curve_goes_through_its_points_and_never_bulges_between_them():
    for y, b in L.HALF:
        assert C.half_width(y) == pytest.approx(b)
    for (y0, b0), (y1, b1) in zip(L.HALF, L.HALF[1:], strict=False):
        for i in range(1, 8):
            assert min(b0, b1) - 1e-9 <= C.half_width(y0 + (y1 - y0) * i / 8) <= max(b0, b1) + 1e-9


def test_the_floor_lies_inside_the_canopys_wall():
    body = C.floor().face
    half = C.W_CLAMP / 2 + 2 * C.FLOOR_ROUND  # an ear and the fillets beside it
    for q in P.QUADS:
        body -= Rot(0, 0, C.axis(q)) * SH.rect(0.0, -half, C.U_CLAMP + 1.0, half)
    assert body.area > 1000.0
    for v in body.vertices():
        assert abs(v.X) <= C.half_width(v.Y) - L.WALL - L.GAP + 0.02, (v.X, v.Y)


def test_the_plates_are_symmetric_left_to_right():
    for name in ("core", "floor", "clamp", "deck"):
        face = C.PLATES[name]().face
        assert area_apart(face, mirror(face, Plane.YZ)) < 0.01, name


def test_floor_and_clamp_have_no_window_between_the_stack_bolts():
    middle = SH.rect(-L.STACK / 2 + 3, -L.STACK / 2 + 3, L.STACK / 2 - 3, L.STACK / 2 - 3)
    for plate in (C.floor(), C.clamp()):
        assert (plate.face & middle).area == pytest.approx(middle.area), plate.name


def test_no_hole_without_a_screw():
    """Every inner edge of a plate is a screw's hole or one of the openings listed here."""
    openings = {"arm": 1 + 4 + 4 + 1, "core": 1, "floor": len(L.FLOOR_SLOTS), "clamp": 0, "deck": 4 + 2 + 1}
    # arm: motor bore, slots, windows, weight slot; deck: strap slots, two nut holes, the window with the other two
    for name, make in C.PLATES.items():
        holes = C.holes()["arm_front_right" if name == "arm" else name]
        assert len(make().face.faces()[0].inner_wires()) == len(holes) + openings[name], name


# ---- the cut files -----------------------------------------------------------------------------------------------
def test_the_arms_lie_close_to_the_fibres_of_every_cut_file():
    """A deadcat's arms cannot all lie along fibres that are square to each other. The plates' stay at 45 degrees, 5.9
    off the front arms and 0.8 off the rear ones."""
    off = [C.off_weave(C.PLATE_WEAVE, [C.axis(q)]) for q in ("front_right", "rear_right")]
    assert off == [pytest.approx(5.9, abs=0.05), pytest.approx(0.8, abs=0.05)] and max(off) <= C.WEAVE_MAX
    for plate in (C.floor(), C.clamp()):
        for u, d, _s in C.ARM_BOLTS:
            for q in P.QUADS:  # where the arms' bolts are in the sheet
                a = radians(C.axis(q) - plate.weave)
                xy = (u * cos(a), u * sin(a))
                assert (plate.cut_face & SH.disc(xy, d - 0.02)).area < 1e-6, (plate.name, xy)
                assert (plate.cut_face & SH.disc(xy, d + 2)).area > 1.0
    assert len({make().thickness for make in C.PLATES.values()}) == 3  # stocks to buy
    assert C.arm().cut_face.bounding_box().size.Y == pytest.approx(C.PAD_D)
    assert C.deck().cut_face.bounding_box().size.X == pytest.approx(65.6)
    assert [make().stem for make in C.PLATES.values()] == [
        "arm_8mm_x4_weave0",
        "core_8mm_x1_weave0",
        "floor_2mm_x1_weave0",
        "clamp_4mm_x1_weave0",
        "deck_2mm_x1_weave0",
    ]


def test_the_cut_files_hold_lines_and_arcs_only(tmp_path):
    for name, make in C.PLATES.items():
        dxf = ExportDXF(unit=Unit.MM)
        dxf.add_shape(make().cut_face)
        dxf.write(str(tmp_path / f"{name}.dxf"))
        kinds = {e.dxftype() for e in ezdxf.readfile(tmp_path / f"{name}.dxf").modelspace()}
        assert kinds <= {"LINE", "ARC", "CIRCLE"}, name


def test_the_cut_files_have_no_arc_too_short_to_cut():
    dusty = {n for n, make in C.PLATES.items() if min(e.length for e in make().face.edges()) < SH.DUST}
    assert dusty == {"floor"}  # its rim is a finely drawn curve
    for name, make in C.PLATES.items():
        plate = make()
        assert min(e.length for e in plate.cut_face.edges()) >= SH.DUST, name
        assert plate.cut_face.area == pytest.approx(plate.face.area, abs=0.01), name
    turned = Rot(0, 0, -C.PLATE_WEAVE) * C.floor().face
    assert area_apart(turned, C.floor().cut_face) < 0.01


def test_an_arm_slides_out_between_the_plates():
    built = C.parts()
    for q in ("front_right", "rear_left"):
        x, y = P.arm_dir(q)
        rest = {n: p for n, p in built.items() if n not in (f"arm_{q}", f"post_{q}")}
        for out in (0.5, 6.0, 25.0, 55.0):
            moved = built[f"arm_{q}"].translate((out * x, out * y, 0.0))
            assert not {n for n, p in rest.items() if overlap(moved, p) > 1e-3}, (q, out)


# ---- the joints that need nothing but the carbon -------------------------------------------------------------------
def boss(x, y):
    """What a printed part brings to the nose or the tail: a boss on the floor with an M3 x 5.7 insert's bore."""
    return SH.cyl(x, y, L.Z_ARM, L.Z_ARM + 10.5, 8.0) - SH.cyl(x, y, L.Z_ARM - 1, L.Z_ARM + 9.0, 4.0)


def test_the_arm_deck_nose_and_pod_screws_fit():
    world = C.parts() | {n: p for n, (p, _c, _o) in G.build().items()}
    screws = []
    for q in P.QUADS:
        stack = ("floor", f"arm_{q}", "clamp")
        inner, outer = P.on_arm(q, L.U_BOLT), P.on_arm(q, L.U_BOLT2)
        post = f"post_{q}"
        screws += [
            Screw(f"in_{q}", "M3", "button", 20, (*inner, 0.0), UP, L.Z_FLOOR, stack, post, "tapped", lock="patch"),
            Screw(f"out_{q}", "M4", "button", 20, (*outer, 0.0), UP, L.Z_FLOOR, stack, "nut", "nut", lock="nyloc"),
            Screw(f"deck_{q}", "M3", "button", 8, (*inner, L.Z_TOP), DOWN, L.T_DECK, ("deck",), post, "tapped"),
        ]
        screws[-1] = replace(screws[-1], covered_by=("battery",), lock="patch")
    for i, xy in enumerate(L.NOSE_SCREWS + L.POD_SCREWS):
        world[f"boss_{i}"] = boss(*xy)
        joint = ("M3", "button", 8, (*xy, 0.0), UP, L.T_BOTTOM, ("floor",), f"boss_{i}", "insert")
        screws.append(Screw(f"body_{i}", *joint, insert="5.7", lock="patch"))
    materials = {"boss": "PETG", "post": "aluminium"} | dict.fromkeys(("floor", "arm", "clamp", "deck"), "carbon")
    assert {s.name: r for s in screws if (r := check_screw(s, world) + check_joint(s, world, materials))} == {}


def test_the_nose_has_room_for_the_canopys_bosses():
    gear = {n: p for n, (p, _c, _o) in G.build().items()} | {"camera": G.camera_sweep()}
    for x, y in L.NOSE_SCREWS:
        column = SH.cyl(x, y, L.Z_ARM, 20.0, 8.0)
        assert not {n for n, p in (gear | C.parts()).items() if overlap(column, p) > 1e-3}
        assert abs(x) + 4.0 <= C.half_width(y)  # and it stays under the canopy's skin


# ---- the checks bite ------------------------------------------------------------------------------------------------
def test_the_weave_check_bites_on_plates_cut_square_to_the_nose():
    square = {n: replace(C.PLATES[n](), weave=0.0) for n in ("floor", "core", "clamp")}
    off = C.weaves(square)
    assert min(off["floor"], off["core"], off["clamp"]) == pytest.approx(44.2, abs=0.05)
    assert C.WEAVE_MAX < 45.0
    assert max(C.weaves().values()) == pytest.approx(5.9, abs=0.05)
    assert C.off_weave(45.0, [39.1, 140.9, -45.8, -134.2]) == pytest.approx(5.9)  # a deadcat's arms still pass


def test_the_hole_check_bites_on_a_missing_hole_and_on_a_thin_wall():
    floor, clean = C.parts()["floor"], C.holes()["floor"][0]
    assert C.ring_missing(floor, clean, 0.0, L.T_BOTTOM) == pytest.approx((0.0, 0.0), abs=1e-6)
    never_cut = replace(clean, at=(0.0, 30.0))
    assert C.ring_missing(floor, never_cut, 0.0, L.T_BOTTOM)[0] > 1.0
    x, y = next(xy for xy in L.NOSE_SCREWS if xy[0] > 0)
    at_rim = replace(clean, at=(C.half_width(y) - L.WALL - L.GAP - 2.0, y))
    assert C.ring_missing(floor, at_rim, 0.0, L.T_BOTTOM)[1] > 0.02


def test_the_web_check_bites():
    face = C.deck().face - SH.slot((L.STRAP_X - 4.0, 5.0), (L.STRAP_X - 4.0, 12.0), 2.0)
    assert C.web(face) < C.MIN_WEB <= C.web(C.deck().face) + 1e-6


def test_the_one_arm_check_bites_on_a_handed_arm(monkeypatch):
    assert C.one_arm_file()[0]
    whole = C.arm()
    notched = C.arm_outline() - SH.disc((100.0, 11.0), 6.0)
    monkeypatch.setitem(C.PLATES, "arm", lambda: replace(whole, drawn=notched))
    ok, detail = C.one_arm_file()
    assert not ok and "left and a right" in detail


def test_the_mass_and_gear_checks_bite(monkeypatch):
    monkeypatch.setattr(L, "SKELETON_LIMIT", 260.0)
    monkeypatch.setattr(L, "CAM_PIVOT", (0.0, 52.5, 15.0))  # the camera down on the floor
    failed = bad(C.checks())
    assert failed == ["the skeleton is clear of all the gear", "skeleton under 260 g"]


def test_all_four_motors_stand_at_the_arms_end():
    for q, (x, y) in L.MOTORS.items():
        assert hypot(x, y) == pytest.approx(L.U_MOTOR)
        bore = C.parts()[f"arm_{q}"] & SH.cyl(x, y, L.Z_ARM, L.Z_CLAMP, C.MOTOR_BORE - 0.02)
        assert not bore or bore.volume < 1e-6
