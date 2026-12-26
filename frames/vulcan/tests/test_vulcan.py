"""Vulcan 7" as a whole: its layout, its symmetry, every check, the lists a builder works from, the exports and
frame.json. What each module promises, and that its checks bite, is in that module's own test file."""

import inspect
import json
import warnings
import zipfile
from dataclasses import replace
from importlib import import_module
from math import hypot
from pathlib import Path

import numpy as np
import pytest
from build123d import CenterOf, Compound, Plane, Rot, export_step, extrude, import_step
from scipy.ndimage import distance_transform_edt

from vulcan import accessories as ACC
from vulcan import aircraft as X
from vulcan import analysis as AN
from vulcan import arm_module as M
from vulcan import bay, body, carbon, checks, export, gallery, hardware, printcheck, render, service, shapes, tail
from vulcan import fastening as F
from vulcan import gear as G
from vulcan import geometry as GEO
from vulcan import layout as L
from vulcan import params as P
from vulcan.export import FCSTD, OUT, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `vulcan export` first")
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
    xs = {round(abs(x), 6) for x, _ in P.MOTORS.values()}
    ys = {round(abs(y), 6) for _, y in P.MOTORS.values()}
    assert len(xs) == 1 and len(ys) == 1
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
    x, y = next(iter(xs)), next(iter(ys))
    assert 2 * hypot(x, y) == pytest.approx(P.WHEELBASE, abs=1e-3)
    if P.LAYOUT == "true_x":
        assert x == pytest.approx(y)
    elif P.LAYOUT == "wide_x":
        assert x > y


def side_view(package, whole: bool = False) -> np.ndarray:
    """The canopy and the tail pod as one shape from the side, a pixel each LOOK_PIXEL; or the whole aircraft."""
    body_, tail_, service_, aircraft_ = (
        import_module(f"{package}.{m}") for m in ("body", "tail", "service", "aircraft")
    )
    parts = aircraft_.world().values() if whole else (body_.canopy(), tail_.pod())
    tris = np.concatenate([service_._triangles(p) for p in parts])
    return np.isfinite(service_.depth_map(tris, (1.0, 0.0, 0.0), (-150.0, -50.0, 1500, 700)))


@pytest.mark.parametrize("sibling", ("griffin", "eagle", "badger"))
def test_the_signature_reads_in_the_silhouette(monkeypatch, sibling):
    """The pylons behind the tail, not only the colour: Vulcan's side view reaches 8 mm and more past its siblings'.
    That is the skin's own shape. On the whole aircraft the video antenna, the motors and the boots stand in front of
    much of it: that figure is printed for the README, and nothing is asked of it but that there is one."""
    monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
    past = {}
    for whole in (False, True):
        ours, theirs = side_view(P.SLUG, whole), side_view(sibling, whole)
        tail_end = np.arange(ours.shape[1]) < ours.shape[1] // 2
        past[whole] = float((distance_transform_edt(~theirs) * (ours & tail_end)).max() * service.LOOK_PIXEL)
    print(f"side view, mm past {sibling}'s tail: {past[False]:.1f}, on the whole aircraft {past[True]:.1f}")
    assert past[False] >= 8.0 and past[True] > 0.0


def test_the_pylons_stand_clear_of_each_other_and_of_the_antenna():
    """Two of them, with the video antenna between, and nothing else joins them behind it."""
    y = (tail.tail_y(L.Z_POD) + tail.REACH) / 2
    ends = tail.pod() & shapes.box(-60.0, tail.REACH - 5.0, 0.0, 60.0, y, 60.0)
    left, right = sorted(ends.solids(), key=lambda s: s.center().X)
    assert left.volume == pytest.approx(right.volume, rel=1e-3)
    gap = right.bounding_box().min.X - left.bounding_box().max.X
    assert gap == pytest.approx(2 * tail.PYLON_IN) and gap >= SPANNER[0] + 2.0
    aft = {n: p.bounding_box().min.Y for n, p in M.placed().items() if n.startswith("boot_rear")}
    assert tail.pod().bounding_box().min.Y > max(aft.values())  # the boots still reach further back


SPANNER = (18.0, 10.0, 100.0)  # an open 8 mm spanner: across its head, across its handle, length from the nut
SPANNER_AT = (8.0, 12.0)  # where it grips the video antenna's own nut, from the seat outward along the bore
SPANNER_STEP = 60  # degrees from one pair of a hexagon's flats to the next


def spanner_meets(solids: dict) -> dict:
    """{part: mm3} that an open spanner on the video antenna's own nut runs into while it swings from one pair of the
    nut's flats to the next, its handle down and aft."""
    d, (s0, s1), (head, handle, length) = P.sma_dir(), SPANNER_AT, SPANNER
    at = Plane(origin=tuple(a + s0 * b for a, b in zip(L.SMA_SEAT, d, strict=True)), x_dir=(1, 0, 0), z_dir=d)
    outline = shapes.disc((0.0, 0.0), head) + shapes.rect(0.0, -handle / 2, length, handle / 2)
    hits = {}
    for turn in range(-90 - SPANNER_STEP // 2, -90 + SPANNER_STEP // 2 + 1, 10):
        tool = extrude(at * Rot(0, 0, turn) * outline, amount=s1 - s0)
        for n, p in solids.items():
            if (v := hardware.overlap(tool, p)) > 1e-3:
                hits[n] = round(max(v, hits.get(n, 0.0)), 1)
    return hits


def test_a_spanner_turns_the_video_antennas_own_nut(monkeypatch):
    """On the finished aircraft, everything else in its place. Pylons as close as they first stood are in its way."""
    around = {n: p for n, p in X.fitted(X.world()).items() if n != "lollipop"}
    assert spanner_meets(around) == {}
    monkeypatch.setattr(tail, "PYLON_IN", 7.8)
    assert "tail_pod" in spanner_meets({"tail_pod": tail.pod.__wrapped__()})


def open_from_above(solids: list) -> float:
    """mm2 of the canopy's nose through which one sees straight down past `solids`."""
    px = service.LOOK_PIXEL
    here = (-45.0, 50.0, round(90.0 / px), round(35.0 / px))
    seen = lambda p: np.isfinite(service.depth_map(service._triangles(p), (0.0, 0.0, 1.0), here))  # noqa: E731
    return float((seen(body.outside()) & ~np.logical_or.reduce([seen(p) for p in solids])).sum() * px * px)


def test_the_floor_closes_the_nose():
    """The floor runs up to the front wall with the usual gap, so only its drain is open under the camera. When it
    ended 3.9 mm short of that wall, there was a slot across the whole nose."""
    canopy, floor = body.canopy(), GEO.parts()["floor"]
    (_x, a), (_x, b), w = L.FLOOR_SLOTS[1]
    drain = (b - a) * w + np.pi * w * w / 4
    through = open_from_above([canopy, floor])
    print(f"seen through the nose from above: {through:.0f} mm2, the drain is {drain:.0f} mm2")
    assert through <= drain
    assert 0.3 <= body.Y_LINING - floor.bounding_box().max.Y <= 0.5
    short = floor - shapes.box(-40.0, 76.0, -1.0, 40.0, 90.0, 5.0)
    assert open_from_above([canopy, short]) > through + 60.0


def test_the_nose_has_some_room_below_the_cameras_picture(monkeypatch):
    """How much steeper the nose could fall before it shows in the picture. The README quotes these two."""
    hidden = {}
    rest = {n: p for n, p in X.world().items() if n not in ("camera", "canopy")}
    monkeypatch.setattr(body, "outside", body._outside)
    for brow, fall in ((65.0, 1.3), (66.5, 1.4)):
        monkeypatch.setattr(body, "Y_BROW", brow)
        monkeypatch.setattr(body, "FALL", fall)
        seen = service.check_fov({**rest, "canopy": body._canopy.__wrapped__()}, L.CAM_PIVOT, X.FOV_REACH)
        hidden[brow, fall] = max(r["blocked"] for r in seen.values())
        print(f"a nose that falls at {np.degrees(np.arctan(fall)):.0f} degrees from y {brow:g}: {hidden[brow, fall]} %")
    assert hidden[65.0, 1.3] == 0.0 < hidden[66.5, 1.4]


def test_the_gussets_at_the_arms_roots_are_flat_and_match_fore_and_aft():
    """Each of their facets lies in one plane, leans no more than 45 degrees, and the ones before the USB window are the
    mirror of those behind it."""
    for corner, (turn, points) in body.GUSSETS.items():
        n = np.array([np.cos(np.radians(turn)), np.sin(np.radians(turn))])
        for (z0, d0), (z1, d1) in zip(points, points[1:], strict=False):
            assert abs(d1 - d0) <= (z1 - z0) + 1e-9, corner
            for z in (z0 + 0.02, (z0 + z1) / 2, z1 - 0.06):
                p, q, _deep = body._gusset(corner, z)
                d = d0 + (d1 - d0) * (z - z0) / (z1 - z0)
                assert n @ p == pytest.approx(d, abs=1e-6) and n @ q == pytest.approx(d, abs=1e-6), (corner, z)
    block = body.outside() & shapes.box(34.0, -20.0, 0.5, 60.0, 20.0, L.Z_ROOF - 0.5)
    ahead, behind = (block & shapes.box(0.0, a, 0.0, 60.0, b, 60.0) for a, b in ((0.0, 20.0), (-20.0, 0.0)))
    assert ahead.volume == pytest.approx(behind.volume, rel=1e-4)
    assert ahead.center().X == pytest.approx(behind.center().X, abs=1e-3)


def test_every_facet_of_the_skin_prints_without_support():
    """45 degrees or steeper once the roof lies on the bed: the bevel, the nose's fall, and nothing on the pod's rear
    edge reaches further back than what lies nearer to the roof."""
    assert body.EDGE[1] >= body.EDGE[0] and body.FALL >= 1.0
    edge = tail._rear()
    assert all(z1 >= z0 for (_y, z0), (_y, z1) in zip(edge, edge[1:], strict=False))
    assert all(y1 <= y0 for (y0, _z), (y1, _z) in zip(edge, edge[1:], strict=False))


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
