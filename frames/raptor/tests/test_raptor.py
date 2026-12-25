"""Raptor: the engine's geometric checks on this design, its payload and the sizing it is built on."""

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import dressed, fastening, structure
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.accessories import gps_mast
from stinger.export import accessory_clashes

from raptor import guard, payload, profiles, sizing
from raptor.accessories import talon

ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_engine_is_configured_for_this_design():
    assert (P.T_ARM, P.T_BOTTOM, P.T_MID, P.T_BRACE) == (sizing.T_ARM, sizing.T_BOTTOM, sizing.T_DECK, sizing.T_BRACE)
    assert P.BRACES and P.BAY_ON_DECK
    assert len(P.STANDOFFS) == 14
    assert {z0 for (_x, _y, z0, _h) in P.STANDOFFS.values()} == {P.Z_DECK}  # all on the deck
    assert {h for (_x, _y, _z0, h) in P.STANDOFFS.values()} == {sizing.STANDOFF_H}  # and all the same length
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "brace", "core_nose", "core_tail", "puck"}
    assert P.PROP_D == pytest.approx(7 * 25.4)


def test_arm_is_widest_where_the_sandwich_lets_go():
    widths = {u: 2 * P.arm_half_width(u) for u in (0.0, sizing.EDGE_U, 95.0, P.ARM_NECK_U)}
    assert widths[sizing.EDGE_U] == pytest.approx(sizing.EDGE_W) == max(widths.values())
    assert widths[P.ARM_NECK_U] == pytest.approx(sizing.NECK_W)


def test_beam_model_first_mode_is_above_the_cruise_revs():
    edge = P.ARM_BOLT_U[1] + P.LEG_R
    arm = structure.Arm(
        "raptor",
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


def test_top_plate_stays_outside_the_prop_discs_in_plan():
    """The top plate is above the blades, so the engine's check does not look at it; it still keeps out of their way."""
    plate = F.parts()["plate_top"]
    for xy in P.MOTORS.values():
        disc = E.cylinder(*xy, P.Z_TOP - 1, P.Z_ROOF + 1, 2 * P.PROP_KEEPOUT_R)
        assert C.overlap(plate, disc) < C.EPS


def test_payload_is_part_of_the_equipment():
    gear = E.build()
    assert {"sbc", "servo", "cv_camera"} <= set(gear)
    parts = F.parts()
    for name in ("sbc", "servo"):
        hits = {n: v for n, p in parts.items() if (v := C.overlap(gear[name][0], p)) > C.EPS}
        assert not hits, (name, hits)


def test_camera_clears_the_frame_through_its_whole_travel():
    lo, hi = payload.TILT_RANGE
    assert lo == -90.0 and hi > 0.0
    parts = F.parts()
    for k in range(8):
        cam = payload.cv_camera(lo + (hi - lo) * k / 7)
        hits = {n: v for n, p in parts.items() if (v := C.overlap(cam, p)) > C.EPS}
        assert not hits, hits


def test_turret_stays_above_the_feet():
    low = min(payload.cv_camera(t).bounding_box().min.Z for t in (-90.0, -60.0, -30.0, 0.0, 15.0))
    feet = min(
        p.bounding_box().min.Z for a in A.build_all() if a.name.startswith("talon") for p in (a.part, *a.instances)
    )
    assert feet < low - 5.0


def test_companion_computer_bay():
    w, l, _t = payload.SBC_BOARD
    assert 2 * (sizing.MID[0] - P.STANDOFF_OD / 2) > w  # the board passes between the mid standoffs
    assert payload.SBC_FRONT_Y - l > P.R[1] + P.STANDOFF_OD / 2  # and ends ahead of the tail standoffs
    assert P.Z_TOP - payload.SBC_TOP > 8.0
    assert {xy for xy in payload.sbc_holes()} == {(sx * 24.5, y) for y in (-35.5, -93.5) for sx in (1, -1)}
    assert all(abs(x) == 22.0 for x, _y in profiles.TRAY_SCREWS)


def test_rigid_parts_are_not_tpu():
    assert {a.name for a in A.build_all() if a.material == "PETG"} == {
        "nut_keeper",
        "turret_bracket",
        "turret_cradle",
        "turret_spacer",
    }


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


def test_the_chin_bar_shields_the_vision_camera():
    bar = ACCESSORIES["chin_bar"].part
    assert all(row[1] for row in guard.rows(bar))
    assert not guard.rows(bar.translate((0, -4.0, 0)))[0][1]  # a bar further back lets the lens hit first
    assert not guard.rows(bar.translate((0, 0, -20.0)))[1][1]  # and one hung lower is in the picture


def test_the_gps_sees_over_the_pack():
    y, z = dressed.gps()
    assert dressed.sky_mask((y, z)) <= 15.0 < dressed.sky_mask((y, z - 32.0))  # the old tray lay on the top plate


def test_the_turrets_lowest_point_is_found_on_the_way_down():
    """Looking straight down the camera ends at Z -37.5; it hangs lower before it gets there."""
    low, tilt = talon.turret_reach()
    assert payload.TILT_RANGE[0] < tilt < 0
    assert low < payload.TILT_Z - 15.0
    assert -talon.HEIGHT <= low - 5.0


def test_the_crown_leaves_room_for_the_hand_on_the_plug():
    """The mast's flare took 638 mm3 of this room, and the check looked at the battery alone and passed."""
    solids = fastening.placed(A.assembly())
    assert dressed.hand_rows(solids)[0][1]
    back = {**solids, "crown": solids["crown"].translate((0, -gps_mast.FORWARD, 0))}
    assert not dressed.hand_rows(back)[0][1]


def test_the_crowns_pocket_and_mast_checks_can_fail():
    part, (y, z) = ACCESSORIES["crown"].part, ACCESSORIES["crown"].gps
    assert gps_mast.module_row(part, y, z, gps_mast.GPS)[1]
    assert not gps_mast.module_row(part, y, z, (28.0, 28.0, 8.0))[1]
    rear = E.BATTERY_Y - E.BATTERY_SIZE[1] / 2
    assert not {r[0]: r for r in gps_mast.mast_checks(part, rear - 2.0)}["a pack strapped 5 mm aft still clears it"][1]
