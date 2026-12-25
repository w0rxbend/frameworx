"""Orb: the engine's geometric checks on this design, its cargo and the figures it is built on."""

from math import hypot

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import dressed, fastening, structure
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.export import accessory_clashes

from orb import aero, payload, profiles, sizing
from orb.accessories import cargo, perch

ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_engine_is_configured_for_this_design():
    assert (P.T_ARM, P.T_BOTTOM, P.T_MID) == (sizing.T_ARM, sizing.T_BOTTOM, sizing.T_DECK)
    assert not P.BRACES and P.BAY_ON_DECK
    assert len(P.STANDOFFS) == 14
    assert {z0 for (_x, _y, z0, _h) in P.STANDOFFS.values()} == {P.Z_DECK}
    assert {h for (_x, _y, _z0, h) in P.STANDOFFS.values()} == {sizing.STANDOFF_H}
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "puck"}


def test_layout_is_a_true_x_about_the_load():
    assert P.MOTOR_X == pytest.approx(P.MOTOR_Y)
    assert P.ARM_ANGLE == pytest.approx(45.0)
    assert {round(hypot(*xy), 6) for xy in P.MOTORS.values()} == {sizing.MOTOR_R}
    rim = [
        (x, y, z, h)
        for n, (x, y, z, h) in P.STANDOFFS.items()
        if not n.startswith(("standoff_stack", "standoff_front"))
    ]
    assert len(rim) == 8 and {round(hypot(x, y), 6) for x, y, _z, _h in rim} == {sizing.RING_R}


def test_arm_is_the_one_that_was_sized():
    edge = P.ARM_BOLT_U[1] + P.LEG_R
    assert P.ARM_LEN - edge == pytest.approx(68.4, abs=0.1)  # the free length the arm was analysed at
    arm = structure.Arm(
        "orb",
        P.T_ARM,
        P.ARM_LEN - edge,
        lambda x: 2 * P.arm_half_width(x + edge),
        pad=P.ARM_NECK_BACK,
        tip_mass=sizing.TIP_MASS,
    )
    result = structure.analyse(arm)
    assert result.freq_v > 330  # the beam model reads about 15 % high: see the README for the finite-element figure
    assert result.load_v > 1500 and result.load_h > 3500


def test_every_frame_check_passes():
    failed = [row for row in C.frame_checks() if not row[1]]
    assert not failed, failed


def test_profiles_are_arcs_and_lines():
    for make in F.SHEETS.values():
        kinds = {e.geom_type.name for e in make().face().edges()}
        assert kinds <= {"LINE", "CIRCLE"}, kinds


def test_no_propeller_is_over_the_body_or_the_load():
    for xy in P.MOTORS.values():
        disc = E.cylinder(*xy, -80.0, 80.0, P.PROP_D)
        for name in ("plate_top", "plate_mid"):
            assert C.overlap(F.parts()[name], E.cylinder(0, 0, -80, 80, 2 * sizing.BODY_R) & disc) < C.EPS, name
        assert C.overlap(payload.crate(), disc) < C.EPS
    assert hypot(payload.CRATE[0], payload.CRATE[1]) / 2 < payload.SHADOW_R


def test_aerodynamic_figures():
    report = aero.report()
    assert report["blockage_percent"] < 6.0  # arms and fingers under a propeller
    assert report["hull_clearance_mm"] >= P.PROP_MARGIN
    ideal, real = aero.hover_power(2.5)
    assert 150 < ideal < real < 800


def test_cargo_plate_grid():
    nuts = cargo.grid()
    assert len(nuts) == len(set(nuts)) >= 20
    assert {(sx * 15.25, sy * 15.25) for sx in (1, -1) for sy in (1, -1)} <= set(nuts)  # a 30.5 mm square
    assert all(m in nuts for m in cargo.MOUNTS)
    assert payload.FEET_Z < payload.CARGO_Z - payload.CRATE[2] - 5.0


def test_companion_computer_bay():
    gear = E.build()
    assert {"sbc", "cargo"} <= set(gear)
    hits = {n: v for n, p in F.parts().items() if (v := C.overlap(gear["sbc"][0], p)) > C.EPS}
    assert not hits, hits
    assert set(payload.sbc_holes()) == {(sx * 29.0, sizing.SBC_Y + sy * 11.5) for sx in (1, -1) for sy in (1, -1)}


def test_deck_has_the_common_hole_patterns():
    names = {h.name for h in profiles.deck().holes}
    assert {"vtx_20", "bay_30p5", "bay_20", "tray"} <= names
    assert sum(1 for h in profiles.deck().holes if h.name == "bay_30p5") == 8  # one square in each side bay


def test_rigid_parts_are_not_tpu():
    assert {a.name for a in A.build_all() if a.material == "PETG"} == {"cargo_plate", "cargo_hook", "nut_keeper"}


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


def test_no_printed_part_is_in_the_clamp_of_an_arm_bolt():
    """The legs and the cargo plate hang on arm bolts: take their metal sleeves away and the check must fail."""
    fitted = A.assembly()
    for name, sleeve in (("leg", "leg_sleeve"), ("cargo_plate", "cargo_plate_sleeve")):
        joint = next(j for j in fastening.joints() if j.name == name)
        joint = joint.under(joint.at[0])
        world, plastic = fastening.world(fitted, [joint]), fastening.polymers(fitted)
        _j, screw = fastening.fit([joint], world)[0]
        assert not fastening.arm_clamp_faults(joint, screw, world, plastic), name
        bare = {n: p for n, p in world.items() if not n.startswith(sleeve)}
        assert fastening.arm_clamp_faults(joint, screw, bare, plastic), name


def test_every_leg_bolt_is_reached_with_the_hull_on():
    """The first pair of leg bolts used to stand 4 mm further in, under the hull."""
    joint = next(j for j in fastening.joints() if j.name == "leg")
    fitted = A.assembly()
    world, plastic = fastening.world(fitted, [joint]), fastening.polymers(fitted)
    x, y, z = joint.at[0]
    k = 1.0 - 4.0 / hypot(x, y)
    for at, blocked in ((joint.at[0], False), ((x * k, y * k, z), True)):
        one = joint.under(at)
        kinds = {kind for j, s in fastening.fit([one], world) for kind, _t in fastening.faults(j, s, world, plastic)}
        assert ("driver" in kinds) == blocked, kinds


def test_the_gps_stands_out_of_the_packs_shadow():
    y, z = dressed.gps()
    assert dressed.sky_mask((y, z)) <= 15.0 < dressed.sky_mask((y, z - 10.0))
    assert dressed.sky_mask((y, z - perch.RISE)) > 50.0  # where the tray used to be


def test_the_perchs_own_checks_can_fail(monkeypatch):
    acc = ACCESSORIES["perch"]
    y, top = acc.gps
    assert perch.module_row(acc.part, y, top, perch.GPS)[1]
    assert not perch.module_row(acc.part, y, top, (25.0, 25.0, 8.0))[1]  # this module does not fit the pocket
    assert perch.tie_row(acc.part)[1]
    plug = E.box(-20.0, E.XT60_SEAT[0] - perch.TIE_Y - 2, P.Z_ROOF + 12.0, 20.0, E.XT60_SEAT[0] - perch.TIE_Y + 2, 65.0)
    assert not perch.tie_row(acc.part + plug)[1]  # the two holes closed again
    outer = (26.0, 24.0)
    assert perch.sway(outer, perch.RISER_WALL) > 2.0 > perch.sway((6.0, 6.0), 1.0)
    assert perch.lead_row()[1]
    monkeypatch.setattr(E, "XT60_SEAT", (E.XT60_SEAT[0] + 12.0, E.XT60_SEAT[1] - 6.0))  # down into the plate
    assert not perch.lead_row()[1]


def test_a_battery_pad_closed_over_a_screw_is_a_fault():
    """The pack comes off by hand before a driver goes in; its pad stays on, and used to be let through with it."""
    joint = next(j for j in fastening.joints() if j.name == "top_front")
    joint = joint.under(joint.at[0])
    world, plastic = fastening.world(A.assembly(), [joint]), fastening.polymers(A.assembly())
    assert fastening.joint_rows([joint], world, plastic)[0][1]
    x, y, z = joint.at[0]
    roof = E.cylinder(x, y, z + 1.85, z + 2.8, 10.0)
    assert not fastening.joint_rows([joint], {**world, "battery_pad": world["battery_pad"] + roof}, plastic)[0][1]
