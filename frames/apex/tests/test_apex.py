"""The frame and its printed parts, checked the same way `apex check` does, plus the design claims."""

from math import sqrt

import pytest

from apex import accessories as ACC
from apex import analysis as AN
from apex import gear as G
from apex import geometry as GEO
from apex import landing as LAND
from apex import params as P
from apex.accessories import motor_skid as SK
from apex.checks import frame_checks

FRAME = frame_checks() + LAND.landing_checks()


@pytest.mark.parametrize("row", FRAME, ids=[r[0] for r in FRAME])
def test_frame(row):
    assert row[1], row[2]


@pytest.mark.parametrize("acc", ACC.build_all(), ids=lambda a: a.name)
def test_accessory(acc):
    failed = [r for r in ACC.check(acc) if not r[1]]
    assert not failed, failed


def test_no_accessory_clashes():
    assert ACC.clashes() == []


def test_true_x_five_inch():
    for x, y in P.MOTORS.values():
        assert abs(abs(x) - abs(y)) < 1e-9
        assert abs(2 * sqrt(x * x + y * y) - P.WHEELBASE) < 1e-6
    assert 5 * 25.4 <= P.PROP_D <= 5.2 * 25.4


def test_wheelbase_is_near_the_smallest_safe_one():
    assert AN.smallest_wheelbase() <= P.WHEELBASE <= AN.smallest_wheelbase() + 5.0


def test_taper_beats_a_uniform_arm_of_the_same_mass():
    taper = AN.chosen()
    uniform = AN.beam("uniform 14", lambda u: 14.0)
    assert taper.mass <= uniform.mass
    assert taper.f_vertical > 1.3 * uniform.f_vertical
    assert taper.f_side > uniform.f_side
    assert taper.k_vertical > uniform.k_vertical


def test_taper_is_as_strong_as_the_full_width_arm():
    full = AN.beam("uniform 20", lambda u: P.W_CLAMP)
    taper = AN.chosen()
    assert taper.f_vertical >= 0.99 * full.f_vertical
    assert taper.mass < 0.75 * full.mass


def test_arms_are_two_shapes_mirrored():
    fr, fl = GEO.arm("front_right").face, GEO.arm("front_left").face
    rr, rl = GEO.arm("rear_right").face, GEO.arm("rear_left").face
    assert abs(fr.area - fl.area) < 1e-6 and abs(rr.area - rl.area) < 1e-6


def failing(rows) -> list[str]:
    return [r[0] for r in rows if not r[1]]


def test_a_motor_screw_3_mm_longer_is_caught():
    bad = failing(LAND.landing_checks(screw=P.MOTOR_SCREW_BARE + 6.0))
    assert len(bad) == 1 and "mm of thread" in bad[0]
    # what the old puck asked for: heads on the carbon and a screw 3 mm longer
    assert LAND.thread_depth(P.MOTOR_SCREW_BARE + 3.0, skid=False) > P.MOTOR_THREAD[1]


def test_a_skid_with_wells_right_through_is_caught():
    """The old puck: 5.6 mm wells through the whole plate, so the heads pass and nothing clamps it."""
    plate = SK.plate(P.QUADS[0])
    for xy in SK.screw_xy(P.QUADS[0]):
        plate -= G.cyl(*xy, -10, 10, 5.6)
    assert "motor screws clamp the skid plate to the arm" in failing(LAND.landing_checks(plate=plate))


def test_a_tread_without_its_flare_is_caught():
    q = P.QUADS[0]
    plain = SK.tread(q) - (G.cyl(*P.MOTORS[q], SK.Z_PLATE, P.Z_ARM, 30) - G.cyl(*P.MOTORS[q], -10, 10, SK.HUB))
    assert any("cannot leave" in n for n in failing(LAND.landing_checks(tread=plain)))


def test_a_flare_that_cannot_fold_is_caught(monkeypatch):
    """A closed ring of 59 mm2 for a hole of 44 mm2, as it was; and slits too narrow for the fingers to close up."""
    row = "the tread's flare folds small enough for the plate's hole"
    assert row not in failing(LAND.landing_checks())
    q = P.QUADS[0]
    mx, my = P.MOTORS[q]
    core = G.cyl(mx, my, SK.Z_PLATE - 3, P.Z_ARM, SK.HUB) + SK._flare(mx, my, 0.0)
    ring = SK.tread(q) + (core - G.cyl(mx, my, -10, 10, 3.0))
    assert len(LAND.fingers(ring)) == 1 and LAND.gives(ring, SK.plate(q)) is None
    assert row in failing(LAND.landing_checks(tread=ring))
    monkeypatch.setattr(SK, "SLIT", (1.0, SK.SLIT[1]))
    narrow = SK.tread(q)
    assert len(LAND.fingers(narrow)) == 4 and row in failing(LAND.landing_checks(tread=narrow))


def test_a_3_mm_skid_does_not_reach_the_ground():
    bad = failing(LAND.landing_checks(ground=P.Z_ARM - 3.0))
    assert "the quad stands on its four skids" in bad


def test_skid_weight_costs_little_stiffness_in_time():
    assert LAND.skid_mass() < 0.12 * AN.TIP_MASS
    assert AN.with_skid().freq > 0.93 * AN.chosen().freq
