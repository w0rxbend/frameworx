"""The motor's mounting: makers print the DIAMETER of the screws' circle, and the pad has to be drilled for that."""

from math import hypot
from types import SimpleNamespace

import pytest

from stinger import design, fastening, motor_data, motors
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P


def passed(rows) -> list[bool]:
    return [row[1] for row in rows]


def test_the_holes_stand_on_the_makers_circle():
    assert {m.circle_d for m in motors.fitted()} == {P.MOTOR_CIRCLE_D}
    holes = F.motor_bolts((0.0, 0.0))
    assert [hypot(*xy) for xy in holes] == pytest.approx([8.0] * 4)
    (ax, ay), _b, (cx, cy), _d = holes
    assert hypot(ax - cx, ay - cy) == pytest.approx(16.0)  # opposite holes, not neighbours


def test_every_motor_named_goes_on_the_pad():
    rows = motors.pad_rows()
    assert all(passed(rows)), rows


def test_the_old_square_pattern_is_refused():
    """The holes once stood at the corners of a 16 mm square, 11.3 mm out: no 22xx motor bolts onto that."""
    rows = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert passed(rows)[:3] == [False, False, False], rows


def test_plugging_and_drilling_the_same_holes_again_changes_nothing():
    rows = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2))
    assert all(passed(rows)), rows


def test_a_circle_for_another_size_is_refused():
    assert not motors.pad_rows(motors.redrilled(9.5))[0][1]  # 19 mm: 28xx motors


def test_the_old_name_is_gone():
    assert not hasattr(P, "MOTOR_PATTERN")


def test_a_motor_class_without_a_drawing_is_an_error():
    with pytest.raises(AssertionError, match="2507"):
        motor_data.named(("2207", "2507"))


def test_screws_too_long_or_too_short_are_refused():
    joint = next(j for j in fastening.joints() if j.name == "motor")
    assert motors.thread_row(joint)[1]
    for wrong in (-2, 2):  # the stock sizes next to it
        assert not motors.thread_row(SimpleNamespace(length=joint.length + wrong, grip=joint.grip))[1]


@pytest.mark.parametrize(
    ("what", "at"), [(0, (0.0, 9.0, 2.0)), (1, (0.0, 14.0, 8.0)), (2, (-18.0, 0.0, 2.0))], ids=("foot", "bell", "leads")
)
def test_a_part_in_the_motors_room_is_found(what, at):
    x, y, z = at
    block = E.box(P.ARM_LEN + x - 0.5, y - 0.5, z - 0.5, P.ARM_LEN + x + 0.5, y + 0.5, z + 0.5)
    rows = motors.room_rows({"block": motors._placed(block, "rear_left")})
    assert passed(rows) == [k != what for k in range(3)], rows


def test_the_default_motors_are_named():
    assert design.MOTORS and all(motor_data.named((size,)) for size in design.MOTORS)
