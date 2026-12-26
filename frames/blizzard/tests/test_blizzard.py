"""Blizzard 7" as a whole: its layout, its symmetry, every check, the lists a builder works from, the exports and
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
from build123d import CenterOf, Compound, Edge, Plane, Vector, export_step, export_stl, import_step
from scipy.ndimage import distance_transform_edt

from blizzard import accessories as ACC
from blizzard import aircraft as X
from blizzard import analysis as AN
from blizzard import arm_module as M
from blizzard import bay, body, carbon, checks, export, gallery, hardware, printcheck, render, service, shapes, tail
from blizzard import fastening as F
from blizzard import gear as G
from blizzard import geometry as GEO
from blizzard import layout as L
from blizzard import params as P
from blizzard.export import FCSTD, OUT, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `blizzard export` first")
SHARED = [ACC, X, AN, M, bay, carbon, checks, export, F, gallery, G, GEO, hardware, printcheck, render, service, shapes]


@pytest.fixture(scope="session")
def manifest():
    return json.loads((EXPORTS / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def meta():
    return json.loads((FRAME / "frame.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def world():
    return X.world()


def mass_of(part) -> tuple:
    """(volume, centre, matrix of inertia): two solids that share all three and their box are one shape here. The
    exact intersection of a part with itself says the same, and takes minutes."""
    return part.volume, tuple(part.center(CenterOf.MASS)), np.array(part.matrix_of_inertia)


# ---- the layout ----------------------------------------------------------------------------------------------------
def test_motors_are_symmetric_and_match_the_wheelbase():
    """A true X, on Griffin's own four points."""
    assert P.LAYOUT == "true_x" and P.WHEELBASE == 2 * L.U_MOTOR
    for q, (x, y) in P.MOTORS.items():
        assert (x > 0, y > 0) == (P.sign(q)[0] > 0, P.sign(q)[1] > 0)
        assert abs(x) == pytest.approx(abs(y)) and hypot(x, y) == pytest.approx(L.U_MOTOR)


def side_view(package, whole: bool = False) -> np.ndarray:
    """The canopy and the tail pod alone as one shape from the side, or with `whole` the aircraft with its arms, motors,
    antennas and pack, its props left out; a pixel each LOOK_PIXEL."""
    aircraft, body_, tail_, service_ = (
        import_module(f"{package}.{m}") for m in ("aircraft", "body", "tail", "service")
    )
    parts = aircraft.world().values() if whole else (body_.canopy(), tail_.pod())
    tris = np.concatenate([service_._triangles(p) for p in parts])
    return np.isfinite(service_.depth_map(tris, (1.0, 0.0, 0.0), (-150.0, -50.0, 1500, 700)))


def apart(ours: np.ndarray, theirs: np.ndarray) -> dict[str, float]:
    """The most, in mm, by which one of two side views leaves the other: at the tail and at the nose."""
    beyond = distance_transform_edt(~theirs) * ours * service.LOOK_PIXEL
    within = distance_transform_edt(~ours) * theirs * service.LOOK_PIXEL
    middle = ours.shape[1] // 2
    far = np.maximum(beyond, within)
    return {"tail": float(far[:, :middle].max()), "nose": float(far[:, middle:].max())}


@pytest.mark.parametrize("sibling", ("griffin", "eagle"))
def test_the_signature_reads_in_the_silhouette(monkeypatch, sibling):
    """The tall fin with its overhanging tip, not only the colour: the side view of Blizzard's canopy and tail pod, by
    themselves, leaves Griffin's and Eagle's by 8 mm and more at the tail."""
    monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
    found = apart(side_view(P.SLUG), side_view(sibling))
    print(f"side view of canopy and pod, mm from {sibling}'s: {found}")
    assert found["tail"] >= 8.0


def test_the_signature_is_not_hidden_by_the_arms(monkeypatch):
    """The same with arms, boots, motors, antennas and pack in the picture, against Griffin, which has the same ones in
    the same places. The snout does not reach it: from the side the front motors stand before it. Eagle's motors stand
    elsewhere, so a whole Eagle would say nothing about the body."""
    monkeypatch.syspath_prepend(str(FRAME.parent / "griffin" / "src"))
    found = apart(side_view(P.SLUG, True), side_view("griffin", True))
    print(f"side view of the whole aircraft, mm from griffin's: {found}")
    assert found["tail"] >= 8.0


# ---- the snout and the fin -----------------------------------------------------------------------------------------
def snout_walls(part) -> dict[tuple, float]:
    """The part's thickness round the snout, square to the skin of the section, behind the solid tip and ahead of the
    camera's port, by y and by the height on the right flank."""
    found = {}
    for y in (74.0, 77.0, 79.0):
        for z in (6.0, 10.0, 14.0):
            line = body.outline(y)[:-1]
            x = body._level(line, z)
            up, down = body._level(line, z + 0.3), body._level(line, z - 0.3)
            across = Vector(0.6, 0.0, down - up).normalized()  # square to the flank in the section
            skin = part & Edge.make_line(Vector(x, y, z) + across, Vector(x, y, z) - across * 5.0)
            found[y, z] = min(skin.edges(), key=lambda e: abs(e.center().X - x)).length
    return found


def test_the_snout_is_as_thick_as_the_rest_of_the_skin():
    """Its sections close in, so a lining moved in within each section alone would leave the wall thin."""
    found = snout_walls(body.canopy())
    assert min(found.values()) >= L.WALL - 0.02, found


def test_a_lining_that_ignores_how_the_snout_closes_in_bites():
    y = 79.0
    square, flat = (np.array(body.lining(body.outline, y, L.WALL, s)) for s in (True, False))
    out = np.array(body.outline(y))
    assert np.abs(out - square)[4:-1].sum() > np.abs(out - flat)[4:-1].sum() * 1.05


def test_the_fin_is_the_tallest_thing_printed_and_its_flanks_print():
    """Its level top is the pod's bed, 19 mm over the canopy's roof; from there no flank leans out by more than 45."""
    pod = tail.pod()
    assert pod.bounding_box().max.Z == pytest.approx(L.Z_POD) and L.Z_POD - L.Z_ROOF >= 19.0
    assert pod.bounding_box().min.Y == pytest.approx(L.HALF[0][0])
    for y in np.arange(tail.Y_END + 0.5, tail.Y_FRONT, 1.0):
        line = tail.flank(float(y))
        lean = [abs(b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(line, line[1:], strict=False)]
        assert max(lean) <= 1.01, (float(y), max(lean))


@pytest.fixture
def redrawn(monkeypatch):
    """For a test that draws the canopy on purpose wrong: nothing of it stays behind."""
    forget = lambda: [f.cache_clear() for f in vars(body).values() if hasattr(f, "cache_clear")]  # noqa: E731
    yield forget
    monkeypatch.undo()
    forget()


def nose_edge() -> tuple[float, list[float]]:
    """(mm3 of the plates that stand out of the skin ahead of the front arms' roots, how far the canopy's lowest edge
    lies in from the flank beside the floor plate)."""
    nose = shapes.box(-40.0, 72.0, -5.0, 40.0, 90.0, 60.0)
    plates = [p & nose for n, p in GEO.parts().items() if not n.startswith("arm_")]
    bare = [p - body.outside() for p in plates if p]
    edge = []
    for y in np.arange(76.0, body.Y_KEEL, 0.4):
        foot = body.canopy() & shapes.box(5.0, y - 0.01, -1.0, 60.0, y + 0.01, 0.1)
        edge.append(carbon.half_width(float(y)) - foot.bounding_box().max.X if foot and foot.volume else 99.0)
    return sum(b.volume for b in bare if b), edge


def test_no_carbon_breaks_through_the_snout_and_its_lower_edge_has_no_step():
    out, edge = nose_edge()
    assert out < 1e-3
    assert max(edge) - min(edge) < 0.05 and max(edge) <= body.FOOT, edge


def test_a_chin_that_starts_beside_the_floor_plate_bites(monkeypatch, redrawn):
    """Its chamfer once started 4 mm further back: the floor plate's two front corners stood out of the skin."""
    drawn, start = body.outline, body.Y_KEEL - 4.0

    def early(y):
        line = drawn(y)
        half, tall = carbon.half_width(y), body.roof(y) - body.keel(y)
        chin, n = body._smooth((y - start) / (body.Y_NOSE - start)), body.KEEL_STEPS
        a, b = (body.FOOT + chin * (c * d - body.FOOT) for c, d in zip(body.CHIN, (half, tall), strict=True))
        foot = [(half - a * (1 - i / n) ** (1 + chin), body.keel(y) + b * i / n) for i in range(n + 1)]
        return [*foot, *line[n + 1 :]]

    redrawn()
    monkeypatch.setattr(body, "outline", early)
    out, edge = nose_edge()
    assert out > 0.05
    assert max(edge) - min(edge) > 0.5


def test_the_port_is_round_and_lies_on_the_windshield():
    """Its rim ends ahead of the brow, so that the flat roof does not cut it."""
    roof = body.eye() & shapes.box(-40.0, 40.0, L.Z_ROOF - 0.02, 40.0, 100.0, L.Z_ROOF)
    assert roof.bounding_box().min.Y > body.Y_BROW + 1.0
    assert body.EYE_RISE <= 0.05 * body.EYE


def test_the_fins_tip_is_round():
    """The top sinks to it at 45 degrees and steeper, so that it prints, and the flanks close in with it."""
    ys = [tail.Y_END + d for d in tail.TIP_AT]
    fall = [(tail.crest(b) - tail.crest(a)) / (b - a) for a, b in zip(ys, ys[1:], strict=False)]
    assert min(fall) >= 0.99 and all(a >= b - 1e-6 for a, b in zip(fall, fall[1:], strict=False)), fall
    assert tail.crest(ys[0]) < L.Z_POD - 4.0 and tail.crest(ys[-1]) == pytest.approx(L.Z_POD)
    wide = [max(x for x, _z in tail.flank(y)) for y in ys]
    assert wide == sorted(wide) and wide[0] < 0.45 * wide[-1], wide


# ---- the GPS' way into the pod -------------------------------------------------------------------------------------
def gps_out(world, path, lips: bool = False, *others) -> list:
    """What stops the GPS on its way out of the bare pod. It gives way to the two lips it snaps over: the piece of it
    that must not touch anything is as wide as the room between them. With `lips` the whole GPS goes."""
    x, y, z = L.GPS_POS
    w, long, _h = G.GPS
    half = w / 2 if lips else w / 2 + tail.SHELF_FIT - tail.SHELF_LIP - 0.01
    gps = world["gps"] & shapes.box(x - half, y - long, z - 9.0, x + half, y + long, z + 20.0)
    bench = service.Bench({"gps": gps, "tail_pod": world["tail_pod"], **{n: world[n] for n in others}}, ())
    return bench.run(service.Task("gps", "GPS out", (service.Step("out", off=("gps",), path=path),))).problems


def gps_way() -> tuple:
    (x, y, z), h = L.GPS_POS, G.GPS[2]
    about = ((x, y, z + h / 2), (1.0, 0.0, 0.0))
    return tuple(service.Move((0.0, back, up), -tilt, about) for back, up, tilt in tail.GPS_WAY)


def test_the_gps_goes_in_and_out_the_way_the_readme_says(world, monkeypatch):
    monkeypatch.setattr(service, "PITCH", 0.5)
    assert gps_out(world, gps_way()) == []
    assert gps_out(world, gps_way(), True)  # the lips do hold it
    assert gps_out(world, gps_way(), False, "lollipop")  # so it goes in before the antenna's socket


def test_a_gps_pushed_straight_up_does_not_get_in(world):
    assert gps_out(world, ((0.0, 0.0, -60.0),))


def test_the_snout_is_behind_the_props_and_the_boots(world):
    """The README names what hits a wall first: the props, then the front boots, and the snout last."""
    front = lambda part: part.bounding_box().max.Y  # noqa: E731
    boots = max(front(p) for n, p in world.items() if n.startswith("boot_front"))
    discs = max(front(p) for p in G.props().values())
    assert (round(discs, 1), round(boots, 1), round(front(body.canopy()), 1)) == (197.1, 127.5, 86.4)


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


@pytest.mark.parametrize("make", (body.canopy, tail.pod), ids=("canopy", "tail_pod"))
def test_the_skins_mesh_has_no_triangle_without_an_area(tmp_path, make):
    """open_edges() leaves such triangles out; some slicers and the repository's audit do not. The grip's grooves once
    ended in a point and gave sixteen of them."""
    row = np.dtype([("normal", "<3f4"), ("corners", "<3f4", (3,)), ("spare", "<u2")])
    export_stl(make(), str(tmp_path / "skin.stl"), tolerance=0.04, angular_tolerance=0.25)
    mesh = np.frombuffer((tmp_path / "skin.stl").read_bytes(), dtype=row, offset=84)["corners"].astype(float)
    a, b, c = mesh.swapaxes(0, 1)
    assert np.linalg.norm(np.cross(b - a, c - a), axis=1).min() > 1e-7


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
