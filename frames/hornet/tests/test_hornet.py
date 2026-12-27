"""Hornet: the Stinger engine's checks, run on this design."""

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import dressed, fastening, motors
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.export import accessory_clashes, file_faults

import hornet  # noqa: F401 - registers the design

ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_design_is_registered():
    assert all(make.__module__ == "hornet.profiles" for make in F.SHEETS.values())
    assert {"head_19", "side_pod_right", "tail_fins", "claw", "stripe_pad"} <= set(ACCESSORIES)


def test_the_makers_motors_go_on_and_not_on_the_old_square():
    """Makers print the diameter of the screws' circle. The holes once stood at the corners of a square of that side."""
    circle = {m.circle_d for m in motors.fitted()}
    assert circle == {P.MOTOR_CIRCLE_D} == {16.0}
    rows = motors.pad_rows()
    assert all(ok for _name, ok, _text in rows), rows
    square = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert not square[0][1] and not square[1][1] and not square[2][1], square


def test_every_frame_check_passes():
    failed = [row for row in C.frame_checks() if not row[1]]
    assert not failed, failed


def test_profiles_are_arcs_and_lines():
    for make in F.SHEETS.values():
        kinds = {e.geom_type.name for e in make().face().edges()}
        assert kinds <= {"LINE", "CIRCLE"}, kinds


@pytest.mark.parametrize("name", sorted(ACCESSORIES))
def test_accessory_checks(name):
    failed = [row for row in A.check(ACCESSORIES[name]) if not row[1]]
    assert not failed, failed


def test_installed_accessories_do_not_overlap():
    assert accessory_clashes() == []


def test_every_check_of_the_dressed_quad_passes():
    """Joints, screws, drivers, arm removal, the front line and the power parts, with everything fitted."""
    failed = [row for row in dressed.checks() if not row[1]]
    assert not failed, failed


def test_a_driver_needs_the_ports_through_the_jaws():
    """The jaws used to wall the camera's own side screws in, and nothing measured those screws."""
    acc = ACCESSORIES["head_19"]
    joint = next(j for j in acc.joints if j.name == "head_19_right")
    world, plastic = fastening.world(A.assembly(), [joint]), fastening.polymers(A.assembly())
    assert fastening.joint_rows([joint], world, plastic)[0][1]
    _x, y, z = joint.at[0]
    lid = E.box(12.0, y - 4.0, z - 4.0, 30.0, y + 4.0, z + 4.0) - E.box(0.0, y - 5, z - 5, 14.5, y + 5, z + 5)
    assert not fastening.joint_rows([joint], {**world, "head_19": world["head_19"] + lid}, plastic)[0][1]


@pytest.mark.parametrize("name", list(ACCESSORIES))
def test_the_print_files_hold_the_whole_part(name, tmp_path):
    """The STEP opens as the same solid and the STL is closed."""
    assert not file_faults(ACCESSORIES[name].part, tmp_path)
