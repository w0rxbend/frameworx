"""The arm model: it agrees with the 3D study it was fitted to, its gate fails on the frame before this one (v1.2,
whose arm and study figures are kept here and in the study), and each of its parts is shown to matter."""

import json
import runpy
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import linprog

from griffin import aircraft as X
from griffin import analysis as AN
from griffin import fastening as F
from griffin import gear as G
from griffin import hardware as HW
from griffin import layout as L
from griffin.hardware import GRADES

STUDIES = Path(__file__).resolve().parents[1] / "studies"
STUDY = json.loads((STUDIES / "arm_fea.json").read_text(encoding="utf-8"))
V2, V12 = STUDY["cases"]["v2.0"], STUDY["cases"]["v1.2"]
KEYS = [(m, h) for m in AN.MOTIONS for h in AN.HOLDS]


README = STUDIES.parent / "README.md"
OPTIONS = runpy.run_path(str(STUDIES / "joint_options.py"))


def of(case: dict, key) -> dict:
    return case["results"]["/".join(key)]


def v12_shape() -> AN.Shape:
    """The arm of v1.2: 28 mm to the ears' tips at 73, a straight taper to 17 mm at the pad, bolts at 36 and 67."""
    u_motor, u_pad = 153.018, 16.0
    taper = u_motor - u_pad - 73.0
    width = lambda u: 28.0 - 11.0 * min(1.0, max(0.0, (u - 73.0) / taper))  # noqa: E731
    return AN.Shape(width, 8.0, 5.0, 67.0, 3.2, u_motor, u_pad, 9.84)


def v12_roots() -> dict:
    """Fitted to that frame's stiffness: its modes are then a prediction."""
    return {k: AN.fit_root(of(V12, k)["k_up_n_mm"], v12_shape()) for k in KEYS}


# ---- the model and the study ----------------------------------------------------------------------------
@pytest.mark.parametrize("key", KEYS, ids="/".join)
def test_the_model_is_within_three_percent_of_the_study(key):
    found = of(V2, key)
    assert AN.k_up(AN.ROOT[key]) == pytest.approx(found["k_up_n_mm"], rel=0.03)
    assert AN.mode(AN.ROOT[key], V2["tip_g"], V2["line_g"]) == pytest.approx(found["modes_hz"][0], rel=0.03)


def test_the_root_springs_are_the_studys():
    assert list(AN.ROOT) == KEYS
    for key in KEYS:
        fitted = AN.fit_mode(of(V2, key)["modes_hz"][0], V2["tip_g"], V2["line_g"])
        assert AN.ROOT[key] == pytest.approx(fitted, rel=0.005), key
        assert AN.mode(AN.ROOT[key], V2["tip_g"], V2["line_g"]) == pytest.approx(of(V2, key)["modes_hz"][0], abs=0.2)
    extra = V2["tip_g"] - AN.BARE_TIP
    assert AN.TWIST_ROOT == pytest.approx(min(AN.fit_twist(of(V2, k)["twist_hz"], extra) for k in KEYS), rel=0.005)
    assert AN.PULL == pytest.approx(max(of(V2, k)["pull"] for k in KEYS), rel=0.01)


@pytest.mark.parametrize("key", KEYS, ids="/".join)
def test_the_same_model_describes_another_frame(key):
    """v1.2 has its own springs, but the beam, the masses and the quotient are the same: they give its modes too. That
    study left the motor's height out, so the model does as well."""
    found = of(V12, key)["modes_hz"][0]
    flat = AN.mode(v12_roots()[key], V12["tip_g"], V12["line_g"], v12_shape(), turn=0.0)
    assert flat == pytest.approx(found, rel=0.03)


@pytest.mark.parametrize("key", KEYS, ids="/".join)
def test_a_motor_that_stands_high_lowers_the_mode_as_the_study_says(key):
    found = of(V2, key)
    flat = AN.mode(AN.ROOT[key], V2["tip_g"], V2["line_g"], turn=0.0)
    assert flat == pytest.approx(found["flat_hz"], rel=0.01)
    assert found["modes_hz"][0] < 0.98 * found["flat_hz"]
    assert V2["turn_g_mm2"] == round(AN.tip_turn(AN.TIP_EXTRA_MAX))


def test_the_study_used_this_frame():
    """Same plates, bolts and loads as today: whoever changes one of them has to run the study again."""
    assert V2["u_motor"] == L.U_MOTOR
    assert STUDY["frame"] == json.loads(json.dumps(AN.study_inputs()))
    assert (V2["tip_g"], V2["line_g"]) == (AN.BARE_TIP + AN.TIP_EXTRA_MAX, AN.LINE_MAX)
    heaviest = max((X.body_turn(pack) for pack in G.PACKS), key=lambda b: b[1])
    assert V2["body"]["mass_g"] == pytest.approx(heaviest[0], rel=0.03)
    assert V2["body"]["turn_g_mm2"] == pytest.approx(heaviest[1], rel=0.05)


def test_the_studys_inputs_notice_a_changed_plate(monkeypatch):
    kept = (AN.C.arm_outline, AN.C.arm)
    monkeypatch.setattr(AN.C, "WEIGHT_SLOT", (47.5, 65.5, 9.0))
    try:
        for f in kept:
            f.cache_clear()
        changed = AN.study_inputs()
    finally:
        monkeypatch.undo()
        for f in kept:
            f.cache_clear()
    assert changed["arm"] != STUDY["frame"]["arm"] and changed["floor"] == STUDY["frame"]["floor"]


def test_the_opposed_mode_is_the_lowest_of_every_way_the_arms_of_a_free_aircraft_can_move():
    """rocking_held is not among them: there the body may not turn at all, as on a bench vice. A real body turns with
    the arms. That case is the lower bound, and the README publishes it."""
    lowest = {hold: of(V2, ("opposed", hold))["modes_hz"][0] for hold in AN.HOLDS}
    for hold, hz in lowest.items():
        for motion in ("in_phase", "in_phase_free", "rocking_free"):
            assert of(V2, (motion, hold))["modes_hz"][0] > hz, (motion, hold)
        assert of(V2, ("rocking_held", hold))["modes_hz"][0] < hz


def test_a_coarser_mesh_changes_little():
    assert V2["size_mm"] < STUDY["mesh_check"]["v2.0"]["size_mm"]
    for key in KEYS:
        fine, coarse = of(V2, key), of(STUDY["mesh_check"]["v2.0"], key)
        assert fine["modes_hz"][0] == pytest.approx(coarse["modes_hz"][0], rel=0.02), key


# ---- the gate -------------------------------------------------------------------------------------------
def test_the_arm_passes_with_every_load_at_its_limit():
    assert all(ok for _name, ok, _detail in AN.checks()), AN.checks()
    found = AN.modes()
    assert min(found, key=found.get) == ("opposed", "slip")
    assert min(found.values()) >= AN.MODE_MIN
    assert AN.modes(9.0, 8.0)["opposed", "slip"] > found["opposed", "slip"]


def test_the_gate_fails_v12():
    shape, extra = v12_shape(), V12["tip_g"] - AN.BARE_TIP
    rows = AN.checks(extra, V12["line_g"], 567.8, shape, v12_roots())
    assert not rows[0][1] and rows[0][2].startswith("opposed slip")
    assert not rows[4][1]  # and its leg and collar are too heavy
    assert not AN.mode_ok(of(V12, ("opposed", "slip"))["modes_hz"][0], 567.8)[0]  # by the study's own figure as well
    waved = AN.mode(1e9, V12["tip_g"], V12["line_g"], shape, turn=0.0)
    assert waved > 250.0  # while a rigid root, and a motor without height, would have waved it through


def test_the_gate_wants_the_band_clear_and_the_floor_kept():
    lo, hi = AN.hover_band()
    assert AN.THRUST_COEFFICIENT[0] < AN.THRUST_COEFFICIENT[1] and lo < hi
    assert not AN.mode_ok((lo + hi) / 2)[0]
    assert not AN.mode_ok(lo * 0.5)[0]  # under the band is no way out: the floor holds
    assert not AN.mode_ok(AN.MODE_MIN - 1.0)[0] and AN.mode_ok(AN.MODE_MIN + 1.0)[0]
    heavy = AN.hover_band(1500.0)[1]
    assert not AN.mode_ok(max(AN.MODE_MIN, heavy * 1.05), 1500.0)[0]  # above the floor, too close to the band


def test_the_hover_follows_from_the_mass():
    frame = X.masses()["frame"]
    for pack in G.PACKS:  # the band and the balance speak of one aircraft
        assert AN.all_up(frame, pack) == pytest.approx(X.balance(pack)[0], rel=0.005), pack
    assert AN.hover(4 * 1264.0, 0.12) == pytest.approx(2 * AN.hover(1264.0, 0.12))
    assert AN.hover(1264.0, 0.12) == pytest.approx(145, abs=1) and AN.hover(1264.0, 0.15) == pytest.approx(130, abs=1)


def test_the_root_matters_as_much_as_the_arm():
    """More than half of the flex once the layers slip, and about half of it as long as they hold together."""
    share = {key: 1 - AN.k_up(root) / AN.k_beam() for key, root in AN.ROOT.items()}
    for motion in AN.MOTIONS:
        assert share[motion, "slip"] > 0.55 > share[motion, "bonded"] > 0.45, share
    assert AN.fit_root(AN.k_up(2000.0)) == pytest.approx(2000.0)


# ---- strength -------------------------------------------------------------------------------------------
def by_equilibrium(size: str, side: bool, clamped: bool, bearing: float, plates: tuple, arm: float = L.T_ARM) -> float:
    """What analysis.bolt() gives in closed form, found in another way: the bolt is cut into slices, the pressure on
    each may be anything up to the bearing strength, and a linear programme looks for the largest load that still
    balances without more bending or shear than the bolt takes. For a load sideways that is what both plates take
    together, each as much as it can; for one upwards they take the same, opposite ways."""
    d, area = AN.BOLTS[size]
    stretch, breaks = GRADES[AN.ARM_GRADE]
    (below, above), cells = plates, 224
    h = (below + arm + above) / cells
    z = (np.arange(cells) + 0.5) * h
    low, high = z < below, z > below + arm
    # the unknowns: the force on every slice, the moment at the bolt's lower end, the load
    shear = np.tril(np.ones((cells, cells)))
    bend = np.maximum(np.arange(1, cells + 1)[:, None] * h - z[None, :], 0.0) * shear
    zero, one = np.zeros((cells, 1)), np.ones((cells, 1))
    moment, slide = np.hstack([bend, one, zero]), np.hstack([shear, zero, zero])
    bends, shears = stretch * np.sqrt(4 * area / np.pi) ** 3 / 6, AN.BOLT_SHEAR * breaks * area
    pulled, balance = [*np.ones(cells), 0.0, 0.0], [*(low | high).astype(float), 0.0, -1.0]
    even = [balance, pulled] if side else [[*low.astype(float), 0.0, -1.0], [*high.astype(float), 0.0, 1.0], pulled]
    end = bends if clamped else 0.0
    found = linprog(
        [0.0] * (cells + 1) + [-1.0],
        A_ub=np.vstack([moment[:-1], -moment[:-1], moment[-1:], -moment[-1:], slide, -slide]),
        b_ub=[bends] * (2 * cells - 2) + [end] * 2 + [shears] * (2 * cells),
        A_eq=even,
        b_eq=[0.0] * len(even),
        bounds=[(-d * bearing * h, d * bearing * h)] * cells + [(-end, end), (0.0, None)],
    )
    assert found.success, found.message
    return -found.fun


@pytest.mark.parametrize("clamped", (False, True), ids=("free", "clamped"))
@pytest.mark.parametrize("side", (False, True), ids=("up", "side"))
@pytest.mark.parametrize("size", ("M3", "M4"))
def test_a_bolts_limit_is_the_largest_load_that_balances(size, side, clamped):
    for bearing in AN.BEARING:
        for t in (2.0, 2.5, 3.0, 4.0, 5.0):
            load, first = AN.bolt(size, side, clamped, bearing, t)
            found = by_equilibrium(size, side, clamped, bearing, (t, t))
            assert (2 if side else 1) * load == pytest.approx(found, rel=0.02), (bearing, t, first)


@pytest.mark.parametrize("clamped", (False, True), ids=("free", "clamped"))
@pytest.mark.parametrize("size", ("M3", "M4"))
def test_plates_of_two_thicknesses_take_what_the_model_says_or_more(size, clamped):
    """Sideways each plate gives its own share. Upwards both take the same, and the model counts the thinner one."""
    plates = (L.T_BOTTOM, L.T_CLAMP)
    assert plates[0] != plates[1]
    for bearing in AN.BEARING:
        side = sum(AN.bolt(size, True, clamped, bearing, t)[0] for t in plates)
        assert side == pytest.approx(by_equilibrium(size, True, clamped, bearing, plates), rel=0.02)
        up = AN.bolt(size, False, clamped, bearing)[0]
        assert up == AN.bolt(size, False, clamped, bearing, min(plates))[0]
        assert up <= 1.02 * by_equilibrium(size, False, clamped, bearing, plates)


def test_a_row_of_bolts_turns_about_the_worst_of_them():
    """Three bolts by the model's own rule and by force and moment balance."""
    held = OPTIONS["V12"]
    takes = [sum(AN.bolt(size, True, False, 300.0, t, held.arm)[0] for t in held.plates) for _u, size in held.bolts]
    us = [u for u, _size in held.bolts]
    found = linprog(  # the force on every bolt and the load
        [0.0] * len(us) + [-1.0],
        A_eq=[[1.0] * len(us) + [1.0], [*us, held.u_motor]],
        b_eq=[0.0, 0.0],
        bounds=[*((-n, n) for n in takes), (0.0, None)],
    )
    assert AN.f_side_joint(held=held)[0] == pytest.approx(-found.fun, rel=1e-6)


def test_the_joints_figures_are_the_ones_we_publish():
    outer = "outer bolt, the hole's wall below, the bolt bends"
    assert AN.f_side_joint() == (pytest.approx(2082, abs=2), f"{outer} once above")
    assert AN.f_side_joint(clamped=True) == (pytest.approx(2438, abs=2), f"{outer} twice above")
    assert AN.f_up_joint() == (pytest.approx(612, abs=2), "plates at the stack bolts")
    assert AN.f_up_joint(clamped=True) == (pytest.approx(666, abs=2), "plates at the stack bolts")
    assert AN.f_up() == pytest.approx(1993, abs=2) == AN.up_joint()["bare arm at the outer bolt"]
    assert min(v for k, v in AN.up_joint(clamped=True).items() if k.startswith("bare arm")) > 1.4 * AN.f_up_joint()[0]
    assert AN.f_up_give() < AN.f_up_joint()[0] < AN.f_up_joint(AN.BEARING[1])[0]
    assert AN.checks()[2][1] and AN.checks()[3][1]


def test_the_limits_are_the_ones_the_frame_was_asked_for():
    assert (AN.SIDE_MIN, AN.UP_MIN) == (2000.0, 600.0)


def test_the_joints_before_this_one_fail_both_limits():
    """v1.2's three bolts, and v2.0's first joint: 2.5 mm plates, bolts at 36 and 76 mm. The README gives these."""
    for name, side, up in (("V12", 1183, 571), ("FIRST", 1583, 477)):
        held = OPTIONS[name]
        assert AN.f_side_joint(held=held)[0] == pytest.approx(side, abs=2), name
        assert AN.f_up_joint(held=held)[0] == pytest.approx(up, abs=2), name
        rows = AN.checks(held=held)
        assert not rows[2][1] and not rows[3][1], name


def test_the_options_that_the_readme_compares():
    rows = {r["name"]: r for r in OPTIONS["table"]()}
    assert OPTIONS["OPTIONS"]["2 / 4 mm, outer bolt out"] == AN.joint()
    passing = {n: r["grams"] for n, r in rows.items() if r["ok"]}
    assert min(passing, key=passing.get) == "2 / 4 mm, outer bolt out" and len(passing) == 4
    text = README.read_text(encoding="utf-8")
    for name, r in rows.items():
        for a, b in (r["side"], r["up"]):
            assert f"{a:.0f} to {b:.0f}" in text, name


def test_washers_and_bushings_do_not_save_the_first_joint():
    """Only sleeves through all three layers would, and they leave the nut, the post and the heads no carbon to stand
    on. The README gives these figures. The model is as it was afterwards."""
    before = AN.f_side_joint(), AN.f_up_joint()
    found, text = OPTIONS["helped"](), " ".join(README.read_text(encoding="utf-8").split())
    washers, bushings, sleeves = found.values()
    assert max(washers[1], bushings[1]) < AN.UP_MIN < sleeves[1] and AN.SIDE_MIN < sleeves[0]
    assert all(f"{side:.0f} N sideways and {up:.0f} N up" in text for side, up in found.values()), found
    size = HW.SIZES
    assert size["M3"].post[0] - OPTIONS["SLEEVES"]["M3"] < 1.0 > size["M4"].nut[0] - OPTIONS["SLEEVES"]["M4"]
    assert (AN.f_side_joint(), AN.f_up_joint()) == before


def test_a_shorter_joint_bites():
    near = replace(AN.joint(), bolts=((L.U_BOLT, "M3"), (76.0, "M4")))
    assert AN.f_side_joint(held=near)[0] < AN.SIDE_MIN and not AN.checks(held=near)[2][1]


def test_thinner_plates_bite():
    thin = replace(AN.joint(), plates=(2.0, 3.0))
    assert AN.f_up_joint(held=thin)[0] < AN.UP_MIN and not AN.checks(held=thin)[3][1]


def test_softer_arm_bolts_bite(monkeypatch):
    """Stainless ones of the same size bend at half the load: neither way does the joint reach its limit."""
    monkeypatch.setattr(AN, "ARM_GRADE", "A2-70")
    assert not AN.checks()[2][1] and not AN.checks()[3][1]


def test_thinner_arm_bolts_bite(monkeypatch):
    monkeypatch.setitem(AN.BOLTS, "M4", AN.BOLTS["M3"])
    assert not AN.checks()[2][1] and not AN.checks()[3][1]


def test_the_arm_bolts_are_ordered_in_the_class_that_was_counted():
    arm = [s for s in F.screws() if s.grade]
    assert {s.size for s in arm} == {"M3", "M4"} and len(arm) == 8
    assert {s.grade for s in arm} == {AN.ARM_GRADE}
    rows = F.hardware()
    assert {r["class"] for r in rows if "class" in r} == {AN.ARM_GRADE} and F.hardware_row(rows)[1]
    assert not F.hardware_row([{k: v for k, v in r.items() if k != "class"} for r in rows])[1]


def test_a_landing_is_counted_with_the_heaviest_pack():
    drop = AN.landing(AN.f_up_give())
    assert AN.landing(2 * AN.f_up_give()) == pytest.approx(4 * drop)
    assert AN.landing(AN.f_up_give(), 900.0) < drop


def test_the_load_and_twist_checks_bite():
    assert not AN.checks(extra=AN.TIP_EXTRA_MAX + 0.1)[4][1]
    assert not AN.checks(line=AN.LINE_MAX + 0.1)[4][1]
    thin = AN.Shape(t=5.0)
    assert not AN.checks(shape=thin)[1][1]


def test_the_tables_and_the_data_carry_the_gate():
    text, data = AN.tables(), AN.data()
    assert "NOT reached" not in text and text.count("reached: ") == 5
    assert data["modes_hz"]["opposed/slip"] == pytest.approx(AN.modes()["opposed", "slip"], abs=0.1)
    assert json.loads(json.dumps(data)) == data
