"""Comet 7" as a whole: its layout, its symmetry, every check, the lists a builder works from, the exports and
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
from build123d import CenterOf, Compound, Edge, Plane, Vector, export_step, import_step
from scipy.ndimage import distance_transform_edt, label

from comet import accessories as ACC
from comet import aircraft as X
from comet import analysis as AN
from comet import arm_module as M
from comet import bay, body, carbon, checks, export, gallery, hardware, printcheck, render, service, shapes, tail
from comet import fastening as F
from comet import gear as G
from comet import geometry as GEO
from comet import layout as L
from comet import params as P
from comet.export import FCSTD, OUT, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `comet export` first")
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
    """A stretched X: a little longer than wide, all four motors as far out as on Griffin."""
    assert P.LAYOUT == "stretched_x" and P.WHEELBASE == 2 * L.U_MOTOR
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
        assert hypot(x, y) == pytest.approx(L.U_MOTOR)
        assert degrees(atan2(abs(y), abs(x))) == pytest.approx(45.8, abs=0.05)


def skin_of(package) -> dict:
    body_, tail_ = (import_module(f"{package}.{m}") for m in ("body", "tail"))
    return {"canopy": body_.canopy(), "tail_pod": tail_.pod()}


def without_antennas(package) -> dict:
    """The aircraft with its arms, motors and pack. Its props are left out, and its antennas: they stand elsewhere on
    every frame, and are no part of its shape."""
    world = import_module(f"{package}.aircraft").world()
    out = {n: p for n, p in world.items() if n != "lollipop" and not n.startswith("rx_antenna_")}
    assert len(world) - len(out) == 3  # so that a new name cannot bring them back unseen
    return out


def side_view(parts: dict) -> np.ndarray:
    """The parts as one shape from the side, a pixel each LOOK_PIXEL."""
    tris = np.concatenate([service._triangles(p) for p in parts.values()])
    return np.isfinite(service.depth_map(tris, (1.0, 0.0, 0.0), (-150.0, -50.0, 1500, 700)))


def apart(ours: np.ndarray, theirs: np.ndarray) -> dict[str, float]:
    """The most, in mm, by which one of two side views leaves the other: at the tail and at the nose."""
    beyond = distance_transform_edt(~theirs) * ours * service.LOOK_PIXEL
    within = distance_transform_edt(~ours) * theirs * service.LOOK_PIXEL
    middle = ours.shape[1] // 2
    far = np.maximum(beyond, within)
    return {"tail": float(far[:, :middle].max()), "nose": float(far[:, middle:].max())}


@pytest.mark.parametrize("sibling", ("griffin", "eagle"))
def test_the_signature_reads_in_the_silhouette(monkeypatch, sibling):
    """The nozzle and the notch before it, not only the colour: the side view of Comet's canopy and tail pod, by
    themselves, leaves Griffin's and Eagle's by 8 mm and more at the tail."""
    monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
    found = apart(side_view(skin_of(P.SLUG)), side_view(skin_of(sibling)))
    print(f"side view of canopy and pod, mm from {sibling}'s: {found}")
    assert found["tail"] >= 8.0


def test_the_signature_is_not_hidden_by_the_arms(monkeypatch):
    """The same with arms, boots, motors and pack in the picture, against Griffin. The antennas are left out: with them
    Comet's aircraft in Griffin's skin would pass as well. Here it does not."""
    monkeypatch.syspath_prepend(str(FRAME.parent / "griffin" / "src"))
    ours, theirs = without_antennas(P.SLUG), side_view(without_antennas("griffin"))
    found = apart(side_view(ours), theirs)
    print(f"side view of the whole aircraft without its antennas, mm from griffin's: {found}")
    assert found["tail"] >= 8.0
    disguised = apart(side_view(ours | skin_of("griffin")), theirs)
    print(f"the same in griffin's skin: {disguised}")
    assert disguised["tail"] < 8.0


# ---- the nozzle ----------------------------------------------------------------------------------------------------
def test_the_nozzle_is_round_and_stands_on_the_video_antennas_axis():
    """Its rings are circles round the bore on which the socket sits, raked as the antenna is; they only open."""
    rings, axis = tail._rings()[-len(tail.BELL) :], np.array(P.sma_dir()[1:])
    for (s, r), ring in zip(tail.BELL, rings, strict=True):
        off = ring[:, 1:] - np.array(L.SMA_SEAT[1:])
        assert np.allclose(off @ axis, tail.NECK_S + s), s
        across = off - np.outer(off @ axis, axis)
        assert np.allclose(np.hypot(ring[:, 0], np.hypot(*across.T)), r), s
    assert P.SMA_RAKE_DEG == 45.0  # so the tube prints
    bell = [r for _s, r in tail.BELL[:-1]]  # its rim is chamfered
    assert bell == sorted(bell) and bell[-1] > tail.NECK_R + 1.5


def test_the_nozzles_rim_ends_flat_in_the_plane_of_the_roof():
    """So that it stands on the bed beside the roof, and it is no taller than the roof."""
    pod = tail.pod()
    assert pod.bounding_box().max.Z == pytest.approx(L.Z_POD, abs=1e-3)
    on_bed = [f for f in pod.faces() if f.bounding_box().min.Z > L.Z_POD - 1e-3]
    rim = sum(f.area for f in on_bed if f.center().Y < tail.Y_FALL - 6.0)
    print(f"the nozzle's rim stands on the bed with {rim:.1f} mm2")
    assert rim > 20.0


def loose(part) -> list[tuple[float, float]]:
    """(height, mm2) of every patch in every layer that no layer up to there joins to the bed, however small it is. The
    shared check knows only patches of more than 1 mm2 in their first layer: a rim that starts in a point slips by."""
    joined, out = None, []
    for z, now in printcheck.slices(part):
        patches, n = label(now, np.ones((3, 3)))
        ids = np.arange(n + 1) if joined is None else np.unique(patches[now & joined])
        joined = np.isin(patches, ids[ids > 0])
        sizes = np.bincount(patches[now & ~joined], minlength=1) * printcheck.PIXEL**2
        out += [(round(float(z), 1), round(float(a), 2)) for a in sizes[sizes > 0]]
    return out


def test_no_patch_of_any_print_waits_in_mid_air_for_the_rest():
    """The tail pod has none of any size. On the others one or two pixels in a single layer may show, where two edges
    meet at a point."""
    for acc in ACC.build_all():
        found = loose(acc.design.part)
        print(acc.name, found)
        assert max((a for _z, a in found), default=0.0) <= 0.02, (acc.name, found)
        assert acc.name != "tail_pod" or not found


def test_a_tube_that_starts_on_a_point_of_its_rim_bites():
    """The nozzle as it was: raked at 45 degrees, its rim 4 mm over the bed, joined to a block at its upper end."""
    block = shapes.box(-15.0, 0.0, 0.0, 15.0, 10.0, 30.0)
    way, end = (0.0, -(0.5**0.5), -(0.5**0.5)), (0.0, 0.0, 26.0)
    tube = lambda reach: block + (G.along(end, way, 0.0, reach, 16.0) - G.along(end, way, 0.0, reach, 12.0))  # noqa: E731
    found = loose(tube(23.1))
    assert found[0][1] < printcheck.FLOAT_MAX and max(a for _z, a in found) > 10.0, found[:3]
    bed = shapes.box(-40.0, -60.0, 0.0, 40.0, 40.0, 60.0)
    assert loose(tube(32.0) & bed) == []  # the same tube cut flat by the bed


def nozzle_walls() -> list[float]:
    """The thickness between the bore and the bell, along the axis from the neck to the rim's chamfer."""
    s = np.linspace(0.0, tail.BELL[-2][0], 40)
    outer = np.interp(s, *zip((0.0, tail.NECK_R), *tail.BELL, strict=True))
    return list(outer - np.interp(s, *zip(*tail.BORE, strict=True)))


def test_the_nozzles_wall_is_as_thick_as_the_pods_and_its_bore_prints(monkeypatch):
    assert min(nozzle_walls()) >= tail.WALL - 0.01
    lean = [atan2(r1 - r0, s1 - s0) for (s0, r0), (s1, r1) in zip(tail.BORE, tail.BORE[1:], strict=False)]
    assert degrees(max(lean)) <= 5.01  # with the rake's 45 no steeper than the 50 degrees that print
    monkeypatch.setattr(tail, "BORE", ((-3.0, 11.6), (3.0, 13.0), (11.3, 13.4)))
    assert min(nozzle_walls()) < 1.0


def pod_walls(part) -> dict[tuple, float]:
    """The pod's thickness on its flank and its falling roof, square to the skin, by y and z of the place."""
    rings, found = tail._rings(), {}
    first = next(i for i, ring in enumerate(rings) if ring[0, 1] < tail.Y_FALL)
    for i in range(first, len(rings) - len(tail.BELL) - 1, 2):
        for j in (tail.BOTTOM + 4, len(rings[i]) - 3):
            a, b, c, d = rings[i][j], rings[i + 1][j], rings[i][j + 1], rings[i + 1][j + 1]
            n = np.cross(d - a, c - b)
            n, at = n / np.linalg.norm(n), (a + b + c + d) / 4
            n = n if n[0] + n[2] > 0 else -n
            skin = part & Edge.make_line(Vector(*(at + n)), Vector(*(at - n * 5.0)))
            edges = sorted(skin.edges(), key=lambda e: np.linalg.norm(np.array(tuple(e.center())) - at))
            found[round(at[1], 1), round(at[2], 1)] = edges[0].length
    return found


def test_the_tail_keeps_its_wall_where_it_closes_in():
    """Its sections turn and shrink towards the neck; a lining moved in within each section alone leaves it thin."""
    found = pod_walls(tail._solid(tail._rings()) - tail._lining(tail.WALL))
    print("the tail's wall, mm:", {k: round(v, 2) for k, v in found.items()})
    assert min(found.values()) >= tail.WALL - 0.05, found
    rings, back = tail._rings(), np.array([0.0, 1.0, 0.0])
    alone = [tail._inset(np.array([r + back, r, r - back]), tail.WALL)[1] for r in rings[: -len(tail.BELL)]]
    lining = tail._solid([alone[0] + back, *alone])
    assert min(pod_walls(tail._solid(rings) - lining).values()) < 0.85 * tail.WALL


# ---- the nose ------------------------------------------------------------------------------------------------------
def lower_edge() -> np.ndarray:
    """The canopy's lowest edge in plan, (x, y) of its right half from beside the floor plate to near the middle."""
    skin, out = body.canopy(), []
    for y in np.arange(66.0, body.KEEL[1] - 0.6, 0.4):
        foot = skin & shapes.box(0.0, y - 0.01, -1.0, 60.0, y + 0.01, 0.05)
        out.append((foot.bounding_box().max.X, y))
    return np.array(out)


def sharpest(edge: np.ndarray) -> float:
    """The most, in degrees, by which a line of points turns within one millimetre of its length."""
    run = np.diff(edge, axis=0)
    way = np.cumsum(np.hypot(*run.T))
    heading = np.unwrap(np.arctan2(run[:, 1], run[:, 0]))
    return max(degrees(np.ptp(heading[(way >= s) & (way <= s + 1.0)])) for s in way)


def test_the_noses_lower_edge_is_an_arc_without_a_step_or_a_corner():
    """Beside the floor plate it follows the flank, and ahead of it it bends to the middle in one sweep."""
    edge = lower_edge()
    beside = edge[edge[:, 1] < L.FLOOR_Y[1]]
    inset = [carbon.half_width(float(y)) - x for x, y in beside]
    assert max(inset) - min(inset) < 0.05 and max(inset) <= body.FOOT, inset
    assert (np.diff(edge[:, 0]) < 0.0).all() and edge[-1, 0] < 10.0
    print(f"the nose's lower edge turns by {sharpest(edge):.0f} degrees within a millimetre at the most")
    assert sharpest(edge) < 30.0
    # the chin as it was: level up to one straight line across, with a corner at each end
    ys = np.linspace(66.0, 75.6, 25)
    straight = [(carbon.half_width(float(y)) - body.FOOT, y) for y in ys] + [(x, 75.6) for x in (18.3, 17.9, 17.5)]
    assert sharpest(np.array(straight)) > 45.0


def foot_turn(y: float) -> float:
    """The most, in degrees, by which the section at y turns at one point from its middle below up to the flank."""
    foot = np.array(body.outline(y)[: body.KEEL_STEPS + 1])
    run = np.diff(np.vstack([foot[0] * (-1.0, 1.0), foot]), axis=0)
    return float(np.degrees(np.diff(np.unwrap(np.arctan2(run[:, 1], run[:, 0]))).max()))


def test_the_nose_rolls_from_its_underside_into_the_flanks():
    """No section ahead of the arc has a corner between the two, and the underside rises at 45 degrees or steeper."""
    turns = [foot_turn(float(y)) for y in np.arange(body.KEEL[1], body.Y_LINING, 0.8)]
    assert max(turns) < 35.0, turns
    assert foot_turn(66.0) == pytest.approx(45.0, abs=0.1)  # the chamfer beside the floor plate, which the chin had too
    ys = np.linspace(body.KEEL[1], body.Y_NOSE, 60)
    rise = np.diff([body.outline(float(y))[0][1] for y in ys]) / np.diff(ys)
    assert rise.min() >= 1.0


def test_no_carbon_breaks_through_the_nose():
    nose = shapes.box(-40.0, 66.0, -5.0, 40.0, 90.0, 60.0)
    plates = [p & nose for n, p in GEO.parts().items() if not n.startswith("arm_")]
    bare = [p - body.outside() for p in plates if p]
    assert bare and sum(b.volume for b in bare if b) < 1e-3


def test_the_visor_and_its_halo_lie_below_the_level_roof():
    """The roof is the first layer: neither the opening nor the raised band round it reaches the bed."""
    top = shapes.box(-40.0, 40.0, L.Z_ROOF - 0.02, 40.0, 100.0, L.Z_ROOF)
    assert (body.eye() & top).bounding_box().min.Y > body.Y_BROW + 1.0
    assert body._halo().bounding_box().max.Z < L.Z_ROOF
    assert body.canopy().bounding_box().max.Z == pytest.approx(L.Z_ROOF)


def test_the_nose_is_one_even_curve():
    """The roof falls at 45 degrees or steeper, so that it prints, and faster and faster down to the tip."""
    ys = np.linspace(body.SLOPE[0][0], body.Y_NOSE, 80)
    fall = -np.diff([body.roof(y) for y in ys]) / np.diff(ys)
    assert fall.min() >= 0.999 and (np.diff(fall) >= -1e-3).all()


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
