"""What every arm wears: the shroud, the boot and the screws of arm and motor. Everything the module promises holds,
and every check fails on the fault it is there for."""

import inspect
import json
from dataclasses import replace
from pathlib import Path

import pytest
from build123d import Axis, Kind, Plane, Rot, mirror, offset

from blizzard import analysis as A
from blizzard import arm_module as M
from blizzard import carbon as C
from blizzard import layout as L
from blizzard import params as P
from blizzard import printcheck as PC
from blizzard import shapes as SH
from blizzard.hardware import Capture, check_capture, check_joint, check_rattle, check_screw, hexagon, overlap

FR = "front_right"
UP = (0.0, 0.0, 1.0)
STUDY = json.loads((Path(__file__).parents[1] / "studies" / "shroud_clip.json").read_text())


def bad(rows) -> set[str]:
    return {name for name, ok, _detail in rows if not ok}


def screw(name):
    return next(s for s in M.screws() if s.name == name)


def capture(name):
    return next(c for c in M.captures() if c.name == name)


@pytest.fixture(scope="module")
def world():
    return M.world()


@pytest.fixture(scope="module")
def near(world):
    """Only what touches one arm: enough for a fault on that arm, and quick."""
    keep = ("floor", "clamp", "core", "deck", f"post_{FR}", f"motor_{FR}", f"arm_{FR}", f"shroud_{FR}", f"boot_{FR}")
    return {n: p for n, p in world.items() if n in keep or n.startswith((f"motor_plug_{FR}", f"motor_wire_{FR}"))}


def test_every_check_of_the_arm_module_passes(report):
    rows = report["the arms: shroud, boot, bolts, stiffness"]  # on the whole aircraft
    assert bad(rows) == set(), [r for r in rows if not r[1]]
    assert len({r[0] for r in rows}) == len(rows)


# ---- the design ---------------------------------------------------------------------------------------------------
def test_an_arm_has_six_screws_and_its_clothes_have_none():
    fitted = [s for s in M.screws() if not s.alt]
    assert len(fitted) == 4 * (2 + 4) and len(M.screws()) == 4 * (2 + 8)
    assert not [s.name for s in fitted if any(m.startswith(("shroud_", "boot_")) for m in s.members)]
    assert {(s.size, s.head, s.length) for s in fitted} == {
        ("M4", "button", 20.0),
        ("M3", "button", 20.0),
        ("M3", "button", 12.0),
    }


def test_the_masses_stay_inside_what_the_arms_study_allows():
    m = M.masses()
    assert m["shroud"] == pytest.approx(8.0, abs=0.2) and m["boot"] == pytest.approx(6.4, abs=0.2)
    assert m["pad"] == pytest.approx(m["boot"] + m["motor screws"]) and m["pad"] <= A.TIP_EXTRA_MAX
    assert m["shroud"] < m["line"] <= A.LINE_MAX


def test_shroud_and_boot_are_symmetric_and_every_copy_is_the_same_print():
    for part in (M.shroud_part(), M.boot_part()):
        assert overlap(part, mirror(part, Plane.XZ)) == pytest.approx(part.volume, rel=1e-3)
    for q in P.QUADS[1:]:
        for name, part in (("shroud", M.shroud_part()), ("boot", M.boot_part())):
            back = Rot(0, 0, -C.axis(q)) * M.placed()[f"{name}_{q}"]
            assert overlap(back, part) == pytest.approx(part.volume, rel=1e-3)


def test_the_shroud_starts_flush_with_the_canopys_roots():
    assert M.skin(M.U_SEAM) == pytest.approx(C.W_CLAMP / 2 + L.GAP + M.ROOT_SKIN)
    bb = M.shroud_part().bounding_box()
    assert bb.min.X == pytest.approx(M.U_SEAM + M.SEAM)
    assert bb.max.Y == pytest.approx(M.skin(bb.min.X), abs=0.02)
    assert bb.max.Z == pytest.approx(M.roof(bb.min.X)[0], abs=0.02)
    for u in (36.0, 60.0, 68.0, 100.0, 136.0):  # the canopy takes its roots from the same section
        assert M.section(u, M.skin(u)).is_closed
    with pytest.raises(ValueError):
        M.roof(140.0)


def test_nothing_but_carbon_steel_and_the_post_is_in_an_arms_grip(near):
    for name in (f"arm/out_{FR}", f"arm/in_{FR}", f"motor/{FR}_19_0"):
        assert check_joint(screw(name), near, M.MATERIALS) == []
    nut = SH.cyl(*P.on_arm(FR, L.U_BOLT2), L.Z_FLOOR, L.Z_FLOOR + 0.05, 7.0)
    assert overlap(M.placed()[f"shroud_{FR}"], nut) == 0.0


def test_the_shroud_cannot_rock_either(near):
    """Captures only shift a part. Turned a degree nose up or down about the outer bolt it must meet the carbon."""
    x, y = P.arm_dir(FR)
    pivot = Axis((*P.on_arm(FR, L.U_BOLT2), L.Z_FLOOR), (-y, x, 0.0))
    for turn in (1.0, -1.0):
        moved = near[f"shroud_{FR}"].rotate(pivot, turn)
        assert sum(overlap(moved, near[n]) for n in (f"arm_{FR}", "clamp", "floor")) > 0.05, turn


def test_the_shrouds_flank_formula_is_on_the_safe_side_of_the_study():
    assert STUDY["input"] == {"wall_mm": L.SHROUD_WALL, "lip_mm": M.LIP, "e_mpa": M.PETG_E, "poisson": 0.36}
    fine = list(STUDY["mesh"].values())[-1]
    hand = {f"{a:g}-{b:g}": M.clip((a, b)) for a, b in M.LIPS}
    assert STUDY["hand"] == {n: {k: round(v, 2) for k, v in h.items()} for n, h in hand.items()}  # not out of date
    assert fine["strain_pct"] < max(h["strain"] for h in hand.values()) <= M.STRAIN_MAX
    for name, force in fine["force_n"].items():
        assert 0.6 * hand[name]["force"] < force < hand[name]["force"]


def test_the_module_knows_no_frame():
    assert "blizzard" not in inspect.getsource(M).lower()


def test_measuring_an_overlap_does_not_spoil_the_parts():
    """A boot raised by 0.15 mm slides on the pad's rim face to face: there the kernel rewrites what it is given."""
    arm, boot = C.arm(FR).placed(), M.placed()[f"boot_{FR}"].translate((0.0, 0.0, 0.15))
    assert overlap(boot, arm) == pytest.approx(25.5, abs=0.3)
    assert arm.is_valid and boot.is_valid
    assert (boot & arm).volume == pytest.approx(25.5, abs=0.3)
    assert not arm.is_valid  # the fault it is protected from


# ---- the checks bite -------------------------------------------------------------------------------------------------
def test_a_shroud_without_lips_comes_off_by_itself(near):
    loose = {**near, f"shroud_{FR}": M.turned(M.shroud_part(lips=False), FR)}
    free = check_capture(capture(f"shroud {FR}"), M.fitted(loose), [])
    assert len(free) == 1 and free[0].startswith("+third")


def test_a_shroud_without_the_boots_nubs_rattles_outward(near):
    held = M.fitted(near)
    assert check_rattle(capture(f"shroud {FR}"), held, [], M.MATERIALS) == []
    tip = M.box(M.U_FOOT - 2.0, -40.0, -10.0, M.U_FOOT + 0.5, 40.0, 20.0)
    held[f"boot_{FR}"] = M.turned(M.boot_part() - tip, FR)
    free = check_rattle(capture(f"shroud {FR}"), held, [], M.MATERIALS)
    assert len(free) == 1 and free[0].startswith("+first")


def test_a_loose_boot_rattles(near):
    wide = M.prism(offset(C.arm_outline(), 0.6, kind=Kind.ARC), L.Z_ARM - 0.6, L.Z_CLAMP + 0.6)
    loose = {**near, f"boot_{FR}": M.turned(M.boot_part() - wide, FR)}
    assert len(check_rattle(capture(f"boot {FR}"), loose, [], M.MATERIALS)) == 6


def test_a_squeeze_is_not_counted_as_a_stop():
    """A rubber plug pressed into a bore is held sideways, not along it, however hard it is pressed."""
    block = SH.box(-20, -20, 0, 20, 20, 20) - SH.cyl(0, 0, -1, 21, 10.0)
    plug = Capture("plug", ("plug",), ("block",))
    free = check_capture(plug, {"block": block, "plug": SH.cyl(0, 0, -5, 25, 10.4)}, [])
    assert [f[:6] for f in free] == ["+third", "-third"]


def test_a_closed_foot_blocks_the_motor_screws(near):
    s = screw(f"motor/{FR}_16_0")
    assert check_screw(s, near) == []
    x, y = L.MOTORS[FR]
    sole = near[f"boot_{FR}"] + SH.cyl(x, y, L.Z_GROUND, L.Z_GROUND + 2.0, 34.0)
    assert {k for k, _ in check_screw(s, {**near, f"boot_{FR}": sole})} == {"driver"}


def test_a_worn_nut_pocket_bites(near):
    at = (L.U_BOLT2, 0.0, L.Z_FLOOR)
    worn = M.shroud_part() - hexagon(at, UP, -1.0, M.NUT_DEPTH, 8.3, M.NUT_TURN)
    s = screw(f"arm/out_{FR}")
    assert {k for k, _ in check_joint(s, {**near, f"shroud_{FR}": M.turned(worn, FR)}, M.MATERIALS)} == {"nut"}


def test_a_strap_under_the_arm_keeps_the_shroud_on(near, monkeypatch):
    names = {name for name, _ok, _d in M.clip_rows(near)}
    assert bad(M.clip_rows(near)) == set()
    strapped = M.shroud_part(False) + SH.box(107.0, -14.0, 0.5, 111.0, 14.0, 1.8)
    monkeypatch.setattr(M, "shroud_part", lambda lips=True: strapped)
    assert bad(M.clip_rows(near)) == {n for n in names if "rubs on nothing" in n}


def test_lips_that_reach_too_far_bite(monkeypatch):
    assert max(M.clip(e)["strain"] for e in M.LIPS) <= M.STRAIN_MAX < M.clip(M.LIPS[0], reach=1.2)["strain"]


def test_the_jobs_bite(near):
    bench = M.Bench(near, [s for s in M.screws() if FR in s.name])
    jobs = {t.name.removesuffix(f"_{FR}"): t for t in M.tasks(FR)}
    kinds = lambda task: {k for _s, k, _t in bench.run(task).problems}  # noqa: E731
    arm = jobs["arm"]
    assert bench.run(arm).ok and bench.run(arm).tools == {"2.0 mm hex key", "2.5 mm hex key"}
    assert "held" in kinds(replace(arm, steps=arm.steps[1:]))  # the outer bolt is still in
    assert "path" in kinds(replace(arm, steps=(arm.steps[0], arm.steps[2])))  # the shroud is still on
    assert not bench.run(replace(jobs["motor"], limit=3)).ok
    stiff = replace(M.boot_off(FR), snaps=())
    assert "path" in kinds(replace(jobs["boot"], steps=(stiff,)))
    assert set(M.LIMITS) == set(jobs)


def test_the_fit_rows_bite(near, monkeypatch):
    monkeypatch.setattr(P, "QUADS", (FR,))
    clean = bad(M.fit_rows(near))
    assert clean == set()
    x, y = P.arm_dir(FR)
    z = L.Z_CLAMP + M.G.PLUG_Z
    plug = M.G.arm_box(FR, M.G.PLUG_U[0], -6.0, z, M.G.PLUG_U[1], 6.0, z + 10.3)  # a plug twice as high
    tall = bad(M.fit_rows({**near, f"motor_plug_{FR}": plug}))
    assert len(tall) == 1 and "cut into nothing" in tall.pop()
    high = near[f"shroud_{FR}"].translate((20.0 * x, 20.0 * y, 12.0))
    assert any("prop disc" in n for n in bad(M.fit_rows({**near, f"shroud_{FR}": high})))
    apart = {**near, f"shroud_{FR}": near[f"shroud_{FR}"].translate((-0.3 * x, -0.3 * y, 0.0))}
    assert any("presses on its shroud" in n for n in bad(M.fit_rows(apart)))
    short = {**near, f"boot_{FR}": near[f"boot_{FR}"].translate((0.0, 0.0, 7.0))}
    assert any("level on its boots" in n for n in bad(M.fit_rows(short)))


def test_a_boot_that_cannot_be_swung_off_bites():
    """A bar over the arm's neck, as the sleeve would have if it ran all the way round."""
    assert M.boot_give(FR) <= M.BOOT_GIVE
    whole = M.placed()[f"boot_{FR}"]
    bar = M.turned(SH.box(131.0, -9.0, L.Z_CLAMP + 0.1, 138.0, 9.0, M.Z_RIM), FR)
    arm, toe = C.parts()[f"arm_{FR}"], Axis(*M.boot_off(FR).path[0].about)
    assert max(overlap((whole + bar).rotate(toe, -a), arm) for a in (8, 12, 16)) > M.BOOT_GIVE


def test_the_print_check_bites_on_a_boot_printed_upside_down():
    boot = next(p for p in M.prints() if p.name == "boot")
    assert bad(PC.rows([boot])) == set()
    assert len(bad(PC.rows([replace(boot, turn=Rot(180, 0, 0))]))) == 2  # by its areas and by its layers
