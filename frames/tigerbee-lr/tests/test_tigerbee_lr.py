"""Tigerbee 7" LR: the engine's checks on this design, its Tiger Beetle style and its sizing."""

from pathlib import Path

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import dressed, motors, structure, tiger
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.accessories import gps_mast
from stinger.export import accessory_clashes

import tigerbee_lr as tigerbee

ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_engine_is_configured_for_this_design():
    assert P.T_ARM == tigerbee.T_ARM and P.BAY_ON_DECK and not P.BRACES
    assert len(P.STANDOFFS) == 8 and {h for (*_xy, _z, h) in P.STANDOFFS.values()} == {tigerbee.STANDOFF_H}
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "core_nose", "core_tail"}


def test_the_makers_motors_go_on_and_not_on_the_old_square():
    """Makers print the diameter of the screws' circle. The holes once stood at the corners of a square of that side."""
    circle = {m.circle_d for m in motors.fitted()}
    assert circle == {P.MOTOR_CIRCLE_D} == {19.0}
    rows = motors.pad_rows()
    assert all(ok for _name, ok, _text in rows), rows
    square = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert not square[0][1] and not square[1][1] and not square[2][1], square


def test_the_battery_named_is_one_that_fits():
    """The pages once promised a 6S1P of 21700 cells and up to 4000 mAh of LiPo in this box."""
    size = w, length, h = E.BATTERY_SIZE
    d, cell = 21.5, 70.5  # a 21700 in its sleeve
    assert max(size[k] // cell * (size[k - 1] // d) * (size[k - 2] // d) for k in range(3)) == 4
    mah = w * length * h * 1e-6 * 250.0 / (6 * 3.7) * 1000  # 250 Wh/l is assumed: a usual 6S pack, wrap included
    assert 2600 <= mah < 2700
    root = Path(__file__).resolve().parents[1]
    said = [(root / p).read_text(encoding="utf-8") for p in ("README.md", "frame.json")]
    assert all("about 2600 mAh" in text and "6S1P" not in text for text in said)


def test_true_x():
    fr, rr = P.MOTORS["front_right"], P.MOTORS["rear_right"]
    assert fr[0] == pytest.approx(rr[0]) and fr[1] == pytest.approx(-rr[1]) and fr[0] == pytest.approx(fr[1])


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
    assert r.load_v > 1700 and r.load_h > 4000 and r.freq_v > 420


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


def test_long_range_gear():
    names = {a.name for a in A.build_all()}
    assert {"gps_mast", "antenna_clip", "tail_mount"} <= names


def test_every_check_of_the_dressed_quad_passes():
    """Joints, screws, drivers, arm removal, the front line and the power parts, with everything fitted."""
    failed = [row for row in dressed.checks() if not row[1]]
    assert not failed, failed


def test_the_gps_mast_is_as_tall_as_it_has_to_be():
    """The mast this one replaced ended 40 mm above the top plate, below the top of the pack."""
    assert dressed.sky_mask(dressed.gps()) <= 15.0
    y, z = dressed.gps()
    assert dressed.sky_mask((y, z - 20.0)) > 15.0


def test_the_mast_checks_can_fail():
    acc = next(a for a in A.build_all() if a.name == "gps_mast")
    y, z = acc.gps
    assert gps_mast.module_row(acc.part, y, z, gps_mast.GPS)[1]
    assert not gps_mast.module_row(acc.part, y, z, (28.0, 28.0, 8.0))[1]
    rear = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2
    rows = {r[0]: r for r in gps_mast.mast_checks(acc.part, rear - 2.0)}
    assert not rows["a pack strapped 5 mm aft still clears it"][1]
