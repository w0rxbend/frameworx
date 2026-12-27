"""Tiger Beetle 7": the model follows the owner's tracings, and the parts go together."""

from math import hypot

import ezdxf
import numpy as np
import pytest
from build123d import Face, extrude, import_step, offset
from ezdxf import path as dxf_path
from stinger import checks as engine_checks
from stinger import fastening as T
from stinger import hardware as engine_hardware
from stinger.accessories import held_row
from stinger.export import file_faults, write_step

from tigerbeetle import accessories as A
from tigerbeetle import checks as C
from tigerbeetle import equipment as E
from tigerbeetle import export as X
from tigerbeetle import fastening, measure, overlay
from tigerbeetle import frame as F
from tigerbeetle import model as M

ACCESSORIES = {a.name: a for a in A.build_all()}


def test_every_frame_check_passes():
    failed = [r for r in C.frame_checks() if not r[1]]
    assert not failed, failed


def test_model_lies_on_the_ink():
    """Every outline, drawn back onto its scan, runs within the pen line of the tracing."""
    from tigerbeetle import trace as T

    plates = M.plates()
    for scan, name in ((1, "camera_plate"), (2, "bottom_plate"), (2, "top_plate")):
        p = plates[name]
        dev = overlay.deviation([p.outline], M.data()["plates"][name]["to_page"], p.shift, T._ink(scan))
        assert dev.mean() < 0.15 and np.percentile(dev, 95) < 0.4, (name, dev.mean())
    arm = M.arms()["front_right"][1]
    for tracing in ("arm_a", "arm_b"):
        dev = overlay.deviation([arm.outline], M.data()["arm"]["to_page"][tracing], arm.shift, T._ink(1))
        assert dev.mean() < 0.25 and np.percentile(dev, 95) < 1.0, (tracing, dev.mean())


def test_plates_are_mirror_symmetric():
    for p in M.plates().values():
        pts = M.resample(p.outline, 2.0)
        mirrored = pts * [-1, 1]
        d = np.min(np.hypot(*(mirrored[:, None, :] - p.outline[None, :, :]).transpose(2, 0, 1)), axis=1)
        assert d.max() < 0.2, p.name


def test_stack_is_the_datum():
    for name in ("camera_plate", "bottom_plate"):
        xy = {(h.x, h.y) for h in M.plates()[name].holes}
        assert {(sx * 15.25, sy * 15.25) for sx in (1, -1) for sy in (1, -1)} <= xy


def test_one_arm_four_places():
    motors = F.motors()
    assert len(motors) == 4
    for q in ("front", "rear"):
        r, l_ = motors[f"{q}_right"], motors[f"{q}_left"]
        assert r[0] == pytest.approx(-l_[0]) and r[1] == pytest.approx(l_[1])
    diag = hypot(motors["front_right"][0] - motors["rear_left"][0], motors["front_right"][1] - motors["rear_left"][1])
    assert 295 < diag < 315  # a 7 inch frame; the earlier reconstructions said 303-305


def test_standoffs():
    s = F.standoffs()
    assert len(s) == 8
    assert sorted({v[3] for v in s.values()}) == [M.TOP_GAP, M.TOP_GAP + M.T_ARM + M.T_PLATE]


def test_profiles_are_closed_smooth_curves():
    for part in (*M.plates().values(), M.arms()["front_right"][1]):
        f = F.face(part)
        assert f.is_valid and f.area > 0
        assert {e.geom_type.name for e in f.outer_wire().edges()} <= {"BSPLINE", "CIRCLE", "LINE"}


@pytest.mark.parametrize("name", sorted(ACCESSORIES))
def test_accessory_checks(name):
    failed = [r for r in A.check(ACCESSORIES[name]) if not r[1]]
    assert not failed, failed


def test_installed_accessories_do_not_overlap():
    assert A.clashes() == []


def _cut_area(path) -> float:
    """mm2 inside a cut file: its loops as fine polygons, the largest minus the rest. No CAD kernel in it."""
    lines = [list(dxf_path.make_path(e).flattening(0.002)) for e in ezdxf.readfile(path).modelspace()]
    areas = []
    while lines:
        loop = lines.pop()
        while not loop[0].isclose(loop[-1], abs_tol=1e-3):
            i, turned = next(
                (i, end)
                for i, other in enumerate(lines)
                for end in (0, -1)
                if other[end].isclose(loop[-1], abs_tol=1e-3)
            )
            other = lines.pop(i)
            loop += other if turned == 0 else other[::-1]
        areas.append(abs(M.area(np.array([(v.x, v.y) for v in loop]))))
    return 2 * max(areas) - sum(areas)


def test_the_stated_carbon_mass_is_the_mass_of_the_cut_files(tmp_path):
    """The kernel's default volume called this frame 165.1 g; the outlines it is cut from hold 141.1 g."""
    total = 0.0
    for name, make in F.SHEETS.items():
        X.write_dxf(name, tmp_path / f"{name}.dxf")
        sheet = make()
        cut = _cut_area(tmp_path / f"{name}.dxf") * sheet.thickness
        assert measure.volume(sheet.solid()) == pytest.approx(cut, rel=1e-4), name
        assert measure.area(sheet.face()) * sheet.thickness == pytest.approx(cut, rel=1e-4), name
        total += cut * sheet.count * C.CARBON_DENSITY
    assert C.masses()["carbon"] == pytest.approx(total, abs=0.05)
    assert total == pytest.approx(141.1, abs=0.05)


def test_the_engines_checks_measure_with_the_same_volume():
    assert engine_checks.overlap is measure.overlap and engine_hardware.overlap is measure.overlap
    plate, disc = F.parts()["plate_top"], E.cylinder(0, 0, M.Z_TOP - 1, M.Z_TOP + M.T_PLATE + 1, 400.0)
    assert engine_hardware.overlap(plate, disc) == pytest.approx(measure.volume(plate), rel=1e-4)
    assert measure.overlap(plate, plate.translate((0, 0, 50))) == 0.0


@pytest.mark.parametrize("stem", ["tigerbeetle_frame", "tigerbeetle_complete"])
def test_an_assembly_file_holds_every_part_in_its_place(stem, tmp_path):
    """tigerbeetle_frame.step used to open with one of its 15 solids: the complete quad had taken the others."""
    live = {**F.parts(), **(X.placed() if stem.endswith("complete") else {})}
    shape = X.assemblies()[stem]  # made together with the other one, as the export does
    write_step(shape, tmp_path / "a.step")
    back = {p.label: p for p in import_step(tmp_path / "a.step").children}
    assert len(F.parts()) == 15 and set(back) == set(live)
    for name, part in live.items():
        assert len(back[name].solids()) == 1, name
        assert measure.volume(back[name]) == pytest.approx(measure.volume(part), rel=1e-4), name
        a, b = back[name].bounding_box(), part.bounding_box()
        assert np.allclose([*a.min, *a.max], [*b.min, *b.max], atol=0.01), name


def test_the_kits_screws_are_right():
    failed = [r for r in fastening.checks() if not r[1]]
    assert not failed, failed


def test_a_foot_must_not_be_in_the_clamp_of_an_arm_bolt():
    """The foot this one replaced had 2 mm of TPU under the head: without its sleeve this one is the same."""
    joint = next(j for j in fastening.joints() if j.arm)
    joint = joint.under(joint.at[0])
    world, plastic = fastening.world([joint]), T.polymers(A.assembly())
    _j, screw = T.fit([joint], world)[0]
    assert not T.arm_clamp_faults(joint, screw, world, plastic)
    bare = {n: p for n, p in world.items() if not n.startswith("foot_sleeve")}
    assert T.arm_clamp_faults(joint, screw, bare, plastic)


def test_the_kits_other_screws_are_joints_too():
    """The crown's, the action-camera mount's and the camera's screws used to be typed text that nothing measured."""
    names = {j.name for j in fastening.joints()}
    assert {"crown", "gopro_mount", "camera_mount_right", "camera_mount_left"} <= names
    joint = next(j for j in fastening.joints() if j.name == "crown")
    joint = joint.under(joint.at[0])
    world, plastic = fastening.world([joint]), T.polymers(A.assembly())
    assert T.joint_rows([joint], world, plastic)[0][1]
    gone = {n: p for n, p in world.items() if not n.startswith("standoff_rear")}
    assert not T.joint_rows([joint], gone, plastic)[0][1]  # no thread under it


def test_a_camera_that_does_not_fit_its_mount_is_a_fault():
    acc = ACCESSORIES["camera_mount"]
    gear = {n: p for n, (p, _c, _o) in E.build().items()}
    assert held_row(acc, gear)[1]
    assert not held_row(acc, {**gear, "camera": gear["camera"].translate((2.0, 0, 0))})[1]


@pytest.mark.parametrize("name", list(ACCESSORIES))
def test_the_print_files_hold_the_whole_part(name, tmp_path):
    """The STEP opens as the same solid and the STL is closed."""
    assert not file_faults(ACCESSORIES[name].part, tmp_path)


def test_an_offset_spline_does_not_survive_the_step_file(tmp_path):
    """Why the printed parts follow the plates with short straight edges: the smooth way loses the solid."""
    windows = M.plates()["top_plate"].windows
    pad = Face.make_rect(40.0, 110.0).translate((0, A.E.BATTERY_Y, 0))
    smooth = pad - [offset(Face(F.spline(w)), 0.5) for w in windows]
    straight = pad - [F.grown(w, 0.5) for w in windows]
    assert file_faults(extrude(smooth, amount=1.6), tmp_path)
    assert not file_faults(extrude(straight, amount=1.6), tmp_path)


def test_the_battery_named_is_one_that_fits():
    """A comment once put a 6S1P of 21700 cells and up to 2200 mAh of LiPo into this box."""
    size = w, length, h = E.BATTERY
    d, cell = 21.5, 70.5  # a 21700 in its sleeve; in a box this narrow two of them lie corner to corner
    two_lie_askew = hypot(w - d, h - d) >= d
    assert max(size[k] // cell * (size[k - 1] // d) * (size[k - 2] // d) for k in range(3)) == 1 and two_lie_askew
    mah = w * length * h * 1e-6 * 250.0 / (6 * 3.7) * 1000  # 250 Wh/l is assumed: a usual 6S pack, wrap included
    assert 2000 <= mah < 2100


@pytest.mark.parametrize("name", sorted(A.SETS))
def test_protection_set_fits_together(name):
    kit = A.fitted(name)
    assert set(A.SETS[name]) <= {a.name for a in kit}
    assert not [a.name for a in kit if a.name.startswith(A.STOCK)]
    assert A.clashes(kit) == []
    failed = [r for r in fastening.set_checks(name) if not r[1]]
    assert not failed, failed


@pytest.mark.parametrize("guard", ["camera_guard", "camera_guard_studio"])
def test_the_short_camera_guards_fit_the_stock_kit(guard):
    kit = [*A.assembly(), *(ACCESSORIES[f"{guard}_{side}"] for side in ("right", "left"))]
    assert A.clashes(kit) == []
    failed = [r for r in fastening.kit_checks(kit) if not r[1]]
    assert not failed, failed


def test_the_nose_checks_bite():
    """A cheek that reaches past the lens, or stands in the way of a nut, is caught."""
    from tigerbeetle.accessories import nose_panel as N

    part = ACCESSORIES["nose_panel_right"].part
    assert all(r[1] for r in N.nose_checks(part, "nose_panel"))
    assert not N.nose_checks(part.translate((0, 12, 0)), "nose_panel")[0][1]
    assert not N.nose_checks(part.translate((5, 0, 0)), "nose_panel")[2][1]


def test_the_arm_cover_check_bites():
    from tigerbeetle.accessories import arm_armor as R

    mid, half, _slack = R.half_widths()
    cover = R._armor(half)
    assert R.one_print(cover, mid)[1]
    assert not R.one_print(cover.translate((0, 1.0, 0)), mid)[1]
