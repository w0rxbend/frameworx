"""The motors of motors.py on Apex's pads. The old fault, screws on the corners of a square as wide as the makers'
circle, must be refused; so must a screw that is too long and anything standing in a motor's way."""

from dataclasses import replace
from math import hypot, sqrt

import pytest

from apex import geometry as GEO
from apex import motorfit as FIT
from apex import motors as M
from apex import params as P

Q = "front_right"
CIRCLES = (P.MOTOR_CIRCLE_D,)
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
        xy = [tuple(f.center())[:2] for f in GEO.motor_holes(q)[1:]]  # the first is the bore
        assert len(xy) == 4
        for x, y in xy:
            assert hypot(x - c[0], y - c[1]) == pytest.approx(P.MOTOR_CIRCLE_D / 2)
            assert min(hypot(x + a - 2 * c[0], y + b - 2 * c[1]) for a, b in xy) == pytest.approx(0, abs=1e-6)
            # the leads leave along the arm, midway between two of them
            ux, uy = M.mount().out[q]
            along, across = (x - c[0]) * ux + (y - c[1]) * uy, (y - c[1]) * ux - (x - c[0]) * uy
            assert abs(along) == pytest.approx(abs(across))


def test_the_figure_is_named_a_circles_diameter():
    names = [n for n in dir(P) if n.startswith("MOTOR_")]
    assert "MOTOR_CIRCLE_D" in names
    assert not [n for n in names if "HOLES" in n or "PATTERN" in n or "SQUARE" in n]


def test_the_old_square_is_refused(pad):
    mt = one()
    old = FIT.redrilled(pad, mt, Q, P.MOTOR_CIRCLE_D / 2 * sqrt(2))
    rows = FIT.pad_rows(mt, {Q: old}, {Q: M.skids()[Q]})
    assert not rows[THROUGH][1]
    # nor may the part the heads bear on be drilled that way
    z = mt.z_face - mt.t_pad
    below = replace(mt, z_face=z, t_pad=z - mt.z_seat)
    seat = FIT.redrilled(M.skids()[Q], below, Q, P.MOTOR_CIRCLE_D / 2 * sqrt(2))
    rows = FIT.pad_rows(mt, {Q: pad}, {Q: seat})
    assert not rows[THROUGH][1] and not rows[RING][1]


def test_the_same_drill_on_the_circle_passes(pad):
    mt = one()
    again = FIT.redrilled(pad, mt, Q, P.MOTOR_CIRCLE_D / 2)
    rows = FIT.pad_rows(mt, {Q: again}, {Q: M.skids()[Q]})
    assert all(r[1] for r in rows), rows


def test_a_motor_with_another_circle_is_refused(pad):
    mt = one()
    d = max(CIRCLES) + 4.0
    other = replace(M.MOTORS[0], name="another circle", circle_d=d, foot_r=d / 2 + 2.5)
    rows = FIT.pad_rows(replace(mt, motors=(other,)), {Q: pad}, {Q: M.skids()[Q]})
    assert not rows[THROUGH][1]


def test_a_wider_bore_takes_the_walls_or_the_foot(pad):
    mt = one()
    wide = mt.bore_d + 4.0
    z0, z1 = mt.z_face - mt.t_pad, mt.z_face
    bored = FIT.cut(pad, FIT.cyl(*mt.centres[Q], z0 - 1, z1 + 1, wide))
    rows = FIT.pad_rows(replace(mt, bore_d=wide), {Q: bored}, {Q: M.skids()[Q]})
    assert not rows[WALLS][1] and not rows[BORE][1]


@pytest.mark.parametrize("off", [-2.0, 2.0])
def test_a_screw_one_size_shorter_or_longer_is_refused(off):
    mt = M.mount()
    assert FIT.thread_row(mt)[1]
    assert not FIT.thread_row(replace(mt, screw=mt.screw + off))[1]


def leads_row(changed: dict) -> FIT.Row:
    return M.lane_row({**M.world(), **M.gear(), **changed})


def test_the_leads_reach_the_body():
    row = leads_row({})
    assert row[1], row


def test_a_cover_as_low_as_the_leads_is_refused(monkeypatch):
    """The step up to the press plate was forgotten: 4.1 mm of channel over the arm left 2.1 mm over the plate."""
    from apex.accessories import arm_cover as AC

    monkeypatch.setattr(AC, "CHANNEL", FIT.M3.sleeve[1] + 0.2)
    ok, text = leads_row({"arm_cover 0": AC._one(Q)})[1:]
    assert not ok and "arm_cover 0" in text and "body_shell" not in text


def test_a_port_no_wider_than_a_circle_across_the_wall_is_refused():
    from apex import accessories as ACC
    from apex.accessories import body_shell as BS
    from apex.accessories.base import cyl, prism

    shell = next(a.part for a in ACC.assembly() if a.name == "body_shell")
    roof = BS.PORT[3]
    port = prism(BS.port(Q), BS.Z0, roof)
    wall = prism(BS.offset(GEO.clamp_outline(), -0.2) - BS.offset(GEO.clamp_outline(), -0.2 - BS.WALL), BS.Z0, roof)
    old = shell + ((wall & port) - cyl(*P.on_arm(Q, 26.0), BS.Z0 - 1, BS.Z0 + 4.0, 13.0))
    ok, text = leads_row({"body_shell 0": old})[1:]
    assert not ok and "body_shell 0" in text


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
