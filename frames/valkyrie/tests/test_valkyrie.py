"""Valkyrie 7" as a whole: its layout, its symmetry, every check, the lists a builder works from, the exports and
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
from build123d import CenterOf, Compound, Kind, Plane, export_step, import_step, offset
from scipy.ndimage import distance_transform_edt

from valkyrie import accessories as ACC
from valkyrie import aircraft as X
from valkyrie import analysis as AN
from valkyrie import arm_module as M
from valkyrie import bay, body, carbon, checks, export, gallery, hardware, printcheck, render, service, shapes, tail
from valkyrie import fastening as F
from valkyrie import gear as G
from valkyrie import geometry as GEO
from valkyrie import layout as L
from valkyrie import params as P
from valkyrie.export import FCSTD, OUT, _with

FRAME = Path(__file__).resolve().parents[1]
EXPORTS = FRAME / "exports"
needs_exports = pytest.mark.skipif(not (EXPORTS / "manifest.json").exists(), reason="run `valkyrie export` first")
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
    assert angle["front_right"] == angle["front_left"] == pytest.approx(39.1, abs=0.05)
    assert angle["rear_right"] == angle["rear_left"] == pytest.approx(45.8, abs=0.05)


SIDE = (-150.0, -50.0, 1500, 700)  # y, z of the side view's lower corner; its columns and rows


def side_view(package) -> tuple[np.ndarray, np.ndarray]:
    """(the canopy and the tail pod as one shape from the side, what one sees of it past the arms with their motors,
    boots and shrouds), a pixel each LOOK_PIXEL."""
    body_, tail_, craft, service_ = (import_module(f"{package}.{m}") for m in ("body", "tail", "aircraft", "service"))
    solids = craft.world()
    arms = [solids[f"{kind}_{q}"] for kind in ("arm", "motor", "boot", "shroud") for q in P.QUADS]
    whole, before = (
        np.isfinite(service_.depth_map(np.concatenate([service_._triangles(p) for p in parts]), (1.0, 0.0, 0.0), SIDE))
        for parts in ([body_.canopy(), tail_.pod()], arms)
    )
    return whole, whole & ~before


def test_the_signature_reads_in_the_silhouette(monkeypatch):
    """The swept fins, not only the colour: what one sees of Valkyrie's body from the side, past its own arms and
    motors, reaches 8 mm and more beyond the tails of both its closest relatives."""
    ours, seen = side_view(P.SLUG)
    middle = ours.shape[1] // 2
    for sibling in ("griffin", "eagle"):
        monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
        beyond = distance_transform_edt(~side_view(sibling)[0]) * seen * service.LOOK_PIXEL
        print(f"side view past the arms, mm beyond {sibling}'s: tail", beyond[:, :middle].max(), "nose",
              beyond[:, middle:].max())  # fmt: skip
        assert beyond[:, :middle].max() >= 8.0, sibling
    # and what reaches out is a blade: under its tip the edge runs back to the tail
    y0, z0 = SIDE[:2]
    rear = lambda z: y0 + np.nonzero(ours[round((z - z0) / service.LOOK_PIXEL)])[0].min() * service.LOOK_PIXEL  # noqa: E731
    edge = [rear(z) for z in (56.0, 50.0, 44.0, 38.0, 32.0)]
    print("the fins' trailing edge from the side", edge)
    assert edge[0] == pytest.approx(tail.SWEEP[2][0], abs=0.5) and edge[-1] - edge[0] >= 20.0
    assert (np.diff(edge) > 0.5).all()


def fork(package) -> tuple[float, float]:
    """Seen from above: how far the middle of the body stays behind its tips, (at the nose, at the tail)."""
    body_, tail_, service_ = (import_module(f"{package}.{m}") for m in ("body", "tail", "service"))
    tris = np.concatenate([service_._triangles(p) for p in (body_.canopy(), tail_.pod())])
    seen = np.isfinite(service_.depth_map(tris, (0.0, 0.0, 1.0), (-75.0, -150.0, 750, 1500)))
    whole, middle = (np.nonzero(m.any(axis=1))[0] for m in (seen, seen[:, 372:378]))
    return (whole.max() - middle.max()) * service.LOOK_PIXEL, (middle.min() - whole.min()) * service.LOOK_PIXEL


def test_the_body_is_forked_at_both_ends(monkeypatch):
    """Seen from above the nose ends in two prongs and the tail in two fins. No relative has either."""
    ours = fork(P.SLUG)
    print("notch at the nose and at the tail, mm:", ours)
    assert min(ours) >= 15.0
    for sibling in ("griffin", "eagle"):
        monkeypatch.syspath_prepend(str(FRAME.parent / sibling / "src"))
        assert max(fork(sibling)) < 1.0, sibling


def test_the_ridges_run_straight_and_print():
    """From the roof to the prongs' tips one straight line at 45 degrees, and beside it a flank without a kink."""
    ys = np.linspace(body.Y_FALL, body.Y_NOSE, 60)
    x, z, half = (np.array([f(y) for y in ys]) for f in (body._ridge, body.crest, carbon.half_width))
    assert np.allclose(np.diff(x, 2), 0.0, atol=1e-9) and np.allclose(np.diff(z), -np.diff(ys))
    assert (np.diff(half) < 0).all() and (half - x > 1.5).all()  # the facet leans out all the way to the tip


def nose_leaks(canopy) -> dict:
    """Where one can look into the nose from below and from ahead of the floor plate's slot, {direction: (mm2, at)}."""
    plates = [p for n, p in GEO.parts().items() if n in ("floor", "clamp", "core") or n.startswith("arm_")]
    block = body.outside() & shapes.box(-60.0, 69.0, -5.0, 60.0, 110.0, 60.0)
    looks = [(0, 0, -1), (0, 1, -1), (0, 1, -0.5), (0, 1, -0.2), (1, 1, -1)]
    edge = carbon.floor_outline()
    seam = shapes.prism(offset(edge, L.GAP, kind=Kind.ARC) - edge, -1.0, L.Z_ARM + 1.0)
    return service.leaks([canopy, *plates], [block], [body.eye(), seam], looks)


def test_the_nose_is_closed_from_below(monkeypatch):
    """Grass and spray from ahead and below meet a floor: what is left is the seam round the floor plate, GAP wide."""
    assert nose_leaks(body.canopy()) == {}
    under = body.canopy() & shapes.box(-30.0, L.FLOOR_Y[1] + L.GAP + 0.01, 0.0, 30.0, 96.0, 0.01)
    whole = body.outside() & shapes.box(-30.0, L.FLOOR_Y[1] + L.GAP + 0.01, 0.0, 30.0, 96.0, 0.01)
    assert under.volume == pytest.approx(whole.volume, rel=0.01)  # flush with the plate, right up to its edge
    monkeypatch.setattr(body, "_belly", lambda: shapes.box(0.0, 200.0, 0.0, 1.0, 201.0, 1.0))
    with np.errstate(invalid="ignore"):  # the middle of so large a hole may lie beside the nose, at no height
        found = nose_leaks(body._canopy.__wrapped__())
    print("an open nose:", found)
    assert len(found) == 5 and found[(0, 0, -1)][0] > 500.0


def key_room() -> float:
    """From the rim of the camera key's port to the hollow beside the front arm's root, on the flank's face."""
    (x, y, z), _axis = body.camera_screw(1)
    out = []
    for i in range(41):
        h = 24.0 + 0.25 * i
        ring = body._hollow(h, 1, 1, body._nose_radius(h))
        ends = [p for p in ring[:6] if p[1] == max(q[1] for q in ring[:6])]  # where it meets the flank
        a = np.array([np.cos(np.radians(L.CAM_KEY_TILT)), 0.0, np.sin(np.radians(L.CAM_KEY_TILT))])
        off = np.array([*ends[0], h]) - np.array([x, y, z])
        out.append(np.linalg.norm(off - (off @ a) * a) - body.PORT_D / 2)
    return float(min(out))


def test_the_hollow_at_the_nose_keeps_its_width_past_the_keys_port(monkeypatch):
    """It ends on the edge of the root's own roof and not on the open flank, where it folded into a spike."""
    zs = np.linspace(0.0, body.FAIRING_NOSE[-1][0], 200)
    widths = np.array([body._nose_radius(z) for z in zs])
    corner = max(z for z in np.arange(36.0, L.Z_ROOF, 0.1) if body._hollow(float(z), 1, 1, 0.05))
    assert body.FAIRING_NOSE[-1][0] >= corner - 0.5  # as high as there is a corner to round
    full = lambda: np.ptp([body._nose_radius(z) for z in zs[zs <= 37.0]]) < 1e-9  # noqa: E731
    assert full() and widths[0] >= 1.5
    assert key_room() >= 2.0
    monkeypatch.setattr(body, "FAIRING_NOSE", ((0.0, 4.8), (13.0, 4.8), (27.5, 0.7), (40.6, 0.3)))
    assert not full()
    monkeypatch.setattr(body, "FAIRING_NOSE", ((0.0, 7.0), (34.0, 7.0), (40.6, 0.1)))
    assert key_room() < 1.0


def antenna_air(stem: float, d: float, t: float) -> float:
    """Between the tail pod and another lollipop on the same socket: its stem's length, its head's width and height."""
    at, way, s = L.SMA_SEAT, P.sma_dir(), L.SMA_OUT
    pole, head = G.along(at, way, s, s + stem, 8.0), G.along(at, way, s + stem, s + stem + t, d)
    return min(hardware.distance(tail.pod(), p) for p in (pole, head))


def test_the_shortest_video_antennas_that_the_readme_allows():
    """The fins stand beside the antenna's head, so a short stem brings it down between them."""
    text = (FRAME / "README.md").read_text(encoding="utf-8")
    for d, t, stem, short in ((26.0, 12.0, 20.0, 12.0), (28.0, 13.0, 25.0, 20.0)):
        air = antenna_air(stem, d, t)
        print(f"head {d:g} x {t:g} on a stem of {stem:g}: {air:.2f} mm beside the fins")
        assert air >= 0.8 and antenna_air(short, d, t) < 0.05
        assert f"{stem:g} mm with a {d:g} mm head" in text


def test_the_fins_stay_out_of_the_props_and_beside_the_antenna(monkeypatch):
    """The fins lean out over the prop discs' plane, not over the discs; the video antenna's stem stands free."""
    fins = tail.pod() & shapes.box(-60.0, -130.0, 0.0, 60.0, -99.0, 60.0)
    assert len(fins.solids()) == 2 and fins.bounding_box().min.Z > L.Z_CLAMP + G.PROP_ROOM[0]
    column = [shapes.cyl(*xy, 0.0, 90.0, P.PROP_D) for q, xy in P.MOTORS.items() if q.startswith("rear")]
    assert max(hardware.overlap(fins, c) for c in column) < 1e-3  # nor do blades that flap up reach them
    assert hardware.distance(fins, G.build()["lollipop"][0]) >= 1.0


def test_the_outlets_stay_inside_the_flanks(monkeypatch):
    """A wall's width of tail stands beside the outer two, over their whole height."""

    def room() -> float:
        xs, w, z0, z1 = tail.OUTLETS
        flat = min(carbon.half_width(tail.tail_y(z)) - tail.WALL for z in np.linspace(z0, z1, 19))
        return flat - max(xs) - w / 2

    assert room() >= tail.TAIL_WALL
    xs, w, z0, z1 = tail.OUTLETS
    for z in (z0 + 1.0, (z0 + z1) / 2, z1 - 1.0):  # and on the solid
        y, x = tail.tail_y(z), max(xs) + w / 2
        beside = shapes.box(x + 0.1, y + 0.3, z - 0.2, x + tail.TAIL_WALL - 0.1, y + tail.TAIL_WALL - 0.3, z + 0.2)
        assert hardware.overlap(tail.pod(), beside) == pytest.approx(beside.volume, rel=1e-3), z
    monkeypatch.setattr(tail, "OUTLETS", ((-9.9, -3.3, 3.3, 9.9), 4.8, 6.0, 24.0))  # Griffin's tail is wider
    assert room() < tail.TAIL_WALL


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
