"""Tiger Beetle V2 6" HD: the engine's checks on this design, its Tiger Beetle style and its sizing."""

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import dressed, motors, structure, tiger
from stinger import frame as F
from stinger import params as P
from stinger.export import accessory_clashes

import tigerbeetle_v2 as tigerbee

ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_engine_is_configured_for_this_design():
    assert P.T_ARM == tigerbee.T_ARM and P.BAY_ON_DECK and not P.BRACES
    assert len(P.STANDOFFS) == 8 and {h for (*_xy, _z, h) in P.STANDOFFS.values()} == {tigerbee.STANDOFF_H}
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "core_nose", "core_tail"}


def test_the_makers_motors_go_on_and_not_on_the_old_square():
    """Makers print the diameter of the screws' circle. The holes once stood at the corners of a square of that side."""
    circle = {m.circle_d for m in motors.fitted()}
    assert circle == {P.MOTOR_CIRCLE_D} == {16.0}
    rows = motors.pad_rows()
    assert all(ok for _name, ok, _text in rows), rows
    square = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert not square[0][1] and not square[1][1] and not square[2][1], square


def test_front_and_rear_arms_at_the_same_angle():
    fr, rr = P.MOTORS["front_right"], P.MOTORS["rear_right"]
    assert fr[0] == pytest.approx(rr[0]) and fr[1] == pytest.approx(-rr[1])


def test_tiger_beetle_style():
    top = tiger.top_plate()
    assert len(top.windows) >= 2 * len(tiger.STYLE.chevron_rows)  # a pair of chevrons per row
    assert any("Wire" in type(w).__name__ for w in tiger.arm().windows)  # the diamond past the motor


def test_arm_sizing():
    edge = P.ARM_BOLT_U[1] + P.LEG_R
    arm = structure.Arm(
        "tigerbee",
        P.T_ARM,
        P.ARM_LEN - edge,
        lambda x: 2 * P.arm_half_width(x + edge),
        pad=P.ARM_NECK_BACK,
        tip_mass=tigerbee.TIP_MASS,
    )
    r = structure.analyse(arm)
    assert r.load_v > 1100 and r.load_h > 3300 and r.freq_v > 350


def test_every_frame_check_passes():
    failed = [r for r in C.frame_checks() if not r[1]]
    assert not failed, failed


def test_profiles_are_arcs_and_lines():
    for make in F.SHEETS.values():
        assert {e.geom_type.name for e in make().face().edges()} <= {"LINE", "CIRCLE"}


@pytest.mark.parametrize("name", sorted(ACCESSORIES))
def test_accessory_checks(name):
    failed = [r for r in A.check(ACCESSORIES[name]) if not r[1]]
    assert not failed, failed


def test_installed_accessories_do_not_overlap():
    assert accessory_clashes() == []


def test_hd_gear():
    from stinger import equipment as E

    assert E.VTX_LARGE_SIZE[2] >= 15.0  # a digital air unit with its fan
    names = {a.name: a for a in A.build_all()}
    assert names["camera_mount_hd20"].in_assembly and not names["camera_mount_19"].in_assembly
    assert "twin_antenna" in names


def test_every_check_of_the_dressed_quad_passes():
    """Joints, screws, drivers, arm removal, the front line and the power parts, with everything fitted."""
    failed = [row for row in dressed.checks() if not row[1]]
    assert not failed, failed
