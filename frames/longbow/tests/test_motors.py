"""The motors of motors.py on Longbow's pads. The old fault, screws on the corners of a square as wide as the makers'
circle, must be refused; so must a screw that is too long and anything standing in a motor's way."""

from dataclasses import replace
from math import hypot, sqrt

import pytest

from longbow import geometry as GEO
from longbow import motorfit as FIT
from longbow import motors as M
from longbow import params as P

Q = "front_right"
CIRCLES = P.MOTOR_CIRCLES_D
THROUGH, RING, LOBES, WALLS, BORE = range(5)  # the rows of pad_rows


def one() -> FIT.Mount:
    """The frame's mount with a single motor: the four pads are mirror images of each other."""
    mt = M.mount()
    return replace(mt, centres={Q: mt.centres[Q]})


@pytest.fixture(scope="module")
def pad():
    return FIT.near(M.pads()[Q], M.mount().centres[Q])


def test_every_motor_bolts_on_every_pad():
    bad = [r for r in M.motor_checks() if not r[1]]
    assert not bad, bad


def test_the_holes_stand_on_the_makers_circle():
    assert sorted({m.circle_d for m in M.MOTORS}) == sorted(CIRCLES)
    for q, c in P.MOTORS.items():
        slots = GEO.motor_holes(q, False)[1:]  # the first is the bore
        assert len(slots) == 4
        for s in slots:
            at = [hypot(v.X - c[0], v.Y - c[1]) for v in s.vertices()]
            assert min(at) == pytest.approx(min(CIRCLES) / 2, abs=0.2)
            assert max(at) == pytest.approx(max(CIRCLES) / 2, abs=0.2)


def test_the_figure_is_named_a_circles_diameter():
    names = [n for n in dir(P) if n.startswith("MOTOR_")]
    assert "MOTOR_CIRCLES_D" in names
    assert not [n for n in names if "HOLES" in n or "PATTERN" in n or "SQUARE" in n]


def test_the_old_square_is_refused(pad):
    mt = one()
    square = [d / 2 * sqrt(2) for d in CIRCLES]
    # as it was drilled: slots along the arm and across it, from 11.3 to 13.4 mm
    rows = FIT.pad_rows(mt, {Q: FIT.redrilled(pad, mt, Q, *square, angle=0.0)})
    assert not rows[THROUGH][1] and all(f"{d:g} mm circle" in rows[THROUGH][2] for d in CIRCLES)
    # turned to where the holes belong, they would take the carbon from under the heads as well
    rows = FIT.pad_rows(mt, {Q: FIT.redrilled(pad, mt, Q, *square)})
    assert not rows[THROUGH][1] and not rows[RING][1]


def test_the_same_drill_on_the_circle_passes(pad):
    mt = one()
    again = FIT.redrilled(pad, mt, Q, *(d / 2 for d in CIRCLES))
    rows = FIT.pad_rows(mt, {Q: again})
    assert all(r[1] for r in rows), rows


@pytest.mark.parametrize("ends", [(7.65, 11.5), (7.65, 12.5), (8.0, 10.0)])
def test_a_slot_longer_than_the_circles_ask_for_is_refused(pad, ends):
    """Every screw goes through, but the washer loses what it stands on."""
    mt = one()
    rows = FIT.pad_rows(mt, {Q: FIT.redrilled(pad, mt, Q, *ends)})
    assert rows[THROUGH][1]
    assert not rows[RING][1] and not rows[LOBES][1] and not rows[WALLS][1], rows


def test_the_seat_is_measured_round_a_plain_hole(pad):
    """The slot is carbon that is gone: a washer beside it has clearly less than the whole ring, and it must say so."""
    mt = one()
    share = float(FIT.pad_rows(mt, {Q: pad})[RING][2].split(" %")[0])
    assert 100 * FIT.SLOT_ON <= share < 90
    one_circle = replace(mt, motors=tuple(m for m in mt.motors if m.circle_d == max(CIRCLES)))
    assert not FIT.pad_rows(one_circle, {Q: pad})[RING][1]  # nor does a slot pass for a round hole


def test_a_motor_with_another_circle_is_refused(pad):
    mt = one()
    d = max(CIRCLES) + 4.0
    other = replace(M.MOTORS[0], name="another circle", circle_d=d, foot_r=d / 2 + 2.5)
    rows = FIT.pad_rows(replace(mt, motors=(other,)), {Q: pad})
    assert not rows[THROUGH][1]


def test_a_wider_bore_takes_the_walls_or_the_foot(pad):
    mt = one()
    wide = mt.bore_d + 4.0
    z0, z1 = mt.z_face - mt.t_pad, mt.z_face
    bored = FIT.cut(pad, FIT.cyl(*mt.centres[Q], z0 - 1, z1 + 1, wide))
    rows = FIT.pad_rows(replace(mt, bore_d=wide), {Q: bored})
    assert not rows[WALLS][1] and not rows[BORE][1]


@pytest.mark.parametrize("off", [-2.0, 2.0])
def test_a_screw_one_size_shorter_or_longer_is_refused(off):
    mt = M.mount()
    assert FIT.thread_row(mt)[1]
    assert not FIT.thread_row(replace(mt, screw=mt.screw + off))[1]


@pytest.mark.parametrize("what", ["foot", "bell", "leads", "heads"])
def test_something_in_the_way_is_found(what):
    mt = one()
    (x, y), (ux, uy), z = mt.centres[Q], mt.out[Q], mt.z_face
    foot, bell = max(m.foot_r for m in mt.motors), max(m.bell_d for m in mt.motors) / 2
    low = min(m.bell_z for m in mt.motors)
    r, z0 = {
        "foot": (foot, z + 0.2),
        "bell": (bell, z + low + 1.0),
        "leads": (-mt.leads_to + 1.0, z + 0.2),
        "heads": (0.0, mt.z_seat - mt.washer[1] - 1.0),
    }[what]
    if what == "heads":
        x, y = FIT.spots(mt, Q, min(CIRCLES) / 2)[0]
    pebble = FIT.cyl(x + r * ux, y + r * uy, z0, z0 + 0.8, 1.0)
    bad = [name for name, ok, _ in FIT.room_rows(mt, {"pebble": pebble}) if not ok]
    assert len(bad) == 1 and what in bad[0], bad
