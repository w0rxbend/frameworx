"""Raptor: the engine's geometric checks on this design, its payload and the sizing it is built on."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import design, dressed, fastening, motors, structure
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.accessories import gps_mast
from stinger.export import accessory_clashes, density

from raptor import analysis, fit, guard, payload, profiles, sizing
from raptor.__main__ import add_weave
from raptor.accessories import talon

STUDY = json.loads((Path(__file__).parents[1] / "studies" / "arm_fea.json").read_text(encoding="utf-8"))
ACCESSORIES = {acc.name: acc for acc in A.build_all()}


def test_the_engine_is_configured_for_this_design():
    assert (P.T_ARM, P.T_BOTTOM, P.T_MID) == (sizing.T_ARM, sizing.T_BOTTOM, sizing.T_CLAMP)
    assert not P.BRACES and not P.BAY_ON_DECK
    assert len(P.STANDOFFS) == 12
    lengths = {(z0, h) for (_x, _y, z0, h) in P.STANDOFFS.values()}
    assert lengths == {(P.Z_BAY, 35.0), (P.Z_DECK, 23.0)}  # on the floor, and on the clamp plate: both off the shelf
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "core"} == set(sizing.WEAVE)
    assert P.PROP_D == pytest.approx(7 * 25.4)


def test_the_makers_motors_go_on_and_not_on_the_old_square():
    """Makers print the diameter of the screws' circle. The holes once stood at the corners of a square of that side."""
    circle = {m.circle_d for m in motors.fitted()}
    assert circle == {P.MOTOR_CIRCLE_D} == {19.0}
    rows = motors.pad_rows()
    assert all(ok for _name, ok, _text in rows), rows
    square = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert not square[0][1] and not square[1][1] and not square[2][1], square


def test_the_carbon_weighs_15_percent_less_than_the_first_raptor():
    carbon = sum(v for k, v in C.mass().items() if not k.startswith("standoff"))
    assert carbon < design.MASS_LIMIT <= 0.85 * 318.3


def test_arm_is_widest_where_the_sandwich_lets_go():
    widths = {u: 2 * P.arm_half_width(u) for u in (sizing.ROOT_U, sizing.EDGE_U, 95.0, P.ARM_NECK_U)}
    assert widths[sizing.EDGE_U] == pytest.approx(sizing.EDGE_W) == max(widths.values())
    assert widths[P.ARM_NECK_U] == pytest.approx(sizing.NECK_W)


def test_the_bare_arm_is_not_what_breaks():
    """The engine's beam with a rigid root: only its strength is used, and the joint gives way long before."""
    edge = P.ARM_BOLT_U[1] + P.LEG_R
    arm = structure.Arm(
        "raptor",
        P.T_ARM,
        P.ARM_LEN - edge,
        lambda x: 2 * P.arm_half_width(x + edge),
        pad=P.ARM_NECK_BACK,
        tip_mass=design.TIP_MASS,
    )
    result = structure.analyse(arm)
    assert result.load_v > 1500 and result.load_h > 3500
    assert result.load_v > 2 * analysis.up_joint()[0] and result.load_h > analysis.side_joint()[0]


def test_no_arm_and_no_end_of_the_body_rings_in_a_hover():
    failed = [row for row in analysis.checks() if not row[1]]
    assert not failed, failed
    lo, hi = analysis.hover_band()
    assert 100.0 < lo < hi < 200.0
    assert not analysis.mode_row(0.5 * (lo + hi), "a mode in the band")[1]
    assert not analysis.mode_row(1.09 * hi, "a mode too close above it")[1]
    assert not analysis.mode_row(0.95 * lo, "one too close below it", below=True)[1]
    assert not analysis.mode_row(0.5 * lo, "an arm below it")[1]


def test_the_root_springs_come_from_the_study_of_this_frame():
    """The 3D study was made from the plates, bolts and loads of today, and the constants are fitted to it."""
    assert STUDY["frame"] == json.loads(json.dumps(analysis.study_inputs()))
    case = STUDY["cases"]["v2"]["results"]
    for key, root in analysis.ROOT.items():
        hz = case["/".join(key)]["arm_hz"]
        assert analysis.mode(root) == pytest.approx(hz, abs=0.2), key
    twist = min(r["twist_hz"] for r in case.values() if "twist_hz" in r)
    assert analysis.twist() == pytest.approx(twist, abs=0.2)
    # where the end of the floor moves more than any twisting arm, the study names no twist: none may lie lower there
    unnamed = [hz for r in case.values() if "twist_hz" not in r for hz in r["modes_hz"] if hz > r["arm_hz"]]
    assert all(hz > twist for hz in unnamed)
    coarse = STUDY["mesh_check"]["results"]
    assert all(coarse[k]["arm_hz"] == pytest.approx(case[k]["arm_hz"], rel=0.03) for k in coarse)


def test_no_mode_of_the_whole_frame_lies_in_or_near_the_hover_band():
    """The nose and the tail come from the study's half model, free in the air and loaded, not from the quarter's
    mirrors, which hold the middle still. Every mode it found is looked at, not only the three that are published."""
    lo, hi = analysis.hover_band()
    whole = STUDY["whole"]["results"]
    assert {k.split("/")[0] for k in whole} == set(analysis.PACKS) and len(whole) == 2 * len(analysis.PACKS)
    found = [(hz, place) for modes in whole.values() for hz, place in modes]
    assert all(hz <= lo * (1 - analysis.BLOCKED) or hz >= hi * (1 + analysis.BLOCKED) for hz, _p in found)
    middle = (lo + hi) / 2
    assert analysis.WHOLE == {
        "tail": max(hz for hz, _p in found if hz < middle),
        "nose": min(hz for hz, p in found if p == "nose"),
        "next": min(hz for hz, _p in found if hz > middle),
    }


def test_the_study_carries_the_whole_aircraft():
    """What the half model has on board weighs what the hover band is made from, and the nose's share is no guess."""
    pack = max(analysis.PACKS.values())
    carbon = sum(C.mass().values())
    model = carbon + sum(row[-1] for row in analysis.aboard(pack)) + 4 * (analysis.tip() + analysis.LINE_G)
    assert model == pytest.approx(max(analysis.all_up().values()), rel=0.02)

    def prints(*names):
        accs = [ACCESSORIES[n] for n in names]
        return sum(p.volume * density(a.material) for a in accs for p in (a.part, *a.instances))

    on = {row[0]: row[-1] for row in analysis.ABOARD}
    gear = analysis.CARRIED
    turret = prints("turret_bracket", "turret_cradle", "turret_spacer") + gear["servo"] + gear["vision camera"]
    for name, bare in (
        ("turret with its servo and camera", turret),
        ("front talons and the chin bar", prints("talon_front", "chin_bar")),
        ("FPV camera in its mount", prints("camera_mount_19") + gear["FPV camera"]),
        ("action-camera mount", prints("gopro_mount")),
        ("front side panels", prints("panel_front_right", "panel_front_left")),
    ):
        assert 0.0 <= on[name] - bare < 3.5, name  # the screws


def test_the_arm_itself_takes_the_side_load_too():
    """The former check counted the bolts alone and passed an arm whose slot gave way at half the load."""
    sums = analysis.side_arm()
    assert min(sums.values()) >= analysis.SIDE_MIN
    plane = STUDY["side_arm"]
    rails, walls = sums["the arm's rails beside a window"], sums["the arm's walls between two windows"]
    assert rails == pytest.approx(analysis.STRENGTH / plane["along_mpa_per_n"], rel=0.10)
    assert walls == pytest.approx(analysis.SHEAR / plane["shear_mpa_per_n"], rel=0.10)
    slotted = replace(analysis.joint(), windows=((29.0, 57.0, 8.5),))
    assert analysis.side_joint(held=slotted)[0] < 1100.0 < analysis.SIDE_MIN


def test_the_arms_are_held_better_than_in_the_first_raptor():
    """Same method, same loads, same mesh for both frames."""
    old, new = STUDY["cases"]["v1"]["results"], STUDY["mesh_check"]["results"]
    for key, row in new.items():
        assert row["arm_hz"] > 1.4 * old[key]["arm_hz"], key
    first = analysis.former_joint()
    assert analysis.up_joint()[0] > 1.5 * analysis.up_joint(held=first)[0]
    assert analysis.side_joint()[0] > 1.5 * analysis.side_joint(held=first)[0]


def test_an_arm_comes_out_without_touching_the_stack():
    """No arm reaches a stack bolt, so the four of them stay tight; the core they clamp is as thick as the arms."""
    arms = [p for n, p in F.parts().items() if n.startswith("arm_")]
    for x, y in P.quad(P.S):
        bolt = E.cylinder(x, y, P.Z_BOTTOM - 5, P.Z_TOP, 6.5)  # the shank, its head and its nut
        assert all(C.overlap(bolt, arm) < C.EPS for arm in arms)
    core = F.parts()["core"].bounding_box()
    assert (core.min.Z, core.max.Z) == pytest.approx((P.Z_ARM, P.Z_MID))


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


def test_the_gear_has_room_and_the_check_can_fail():
    solids = fit.scene()
    assert all(row[1] for row in fit.gear_rows(solids))
    back = {**solids, "capacitor": solids["capacitor"].translate((0, -2.0, 0))}
    assert not fit.gear_rows(back)[1][1]  # nearer to the clamp plate than 1 mm
    back = {**solids, "capacitor": solids["capacitor"].translate((0, -4.0, 0))}
    assert not fit.gear_rows(back)[0][1]
    assert fit.can_rows(solids)[0][1] and not fit.can_rows(back)[0][1]


def test_the_side_panels_come_off_and_the_check_can_fail():
    solids = fit.scene()
    assert all(row[1] for row in fit.panel_rows(solids))
    high = {**solids, "talon_rear": solids["talon_rear"].translate((0, 0, 3.0))}  # its lip in the panel's way
    assert not {r[0]: r for r in fit.panel_rows(high)}["panel_rear_right comes off by hand"][1]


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
    assert 2 * profiles.FLANK > w  # the floor is wider than the board
    assert payload.SBC_FRONT_Y - l > P.R[1] + P.STANDOFF_OD / 2  # and ends ahead of the tail standoffs
    assert P.Z_TOP - payload.SBC_TOP > 8.0
    y = payload.SBC_FRONT_Y - 3.5
    assert set(payload.sbc_holes()) == {(sx * 24.5, yy) for yy in (y, y - 58.0) for sx in (1, -1)}
    assert all(abs(x) == 22.0 for x, _y in profiles.TRAY_SCREWS)


def test_rigid_parts_are_not_tpu():
    assert {a.name for a in A.build_all() if a.material == "PETG"} == {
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
    # it leads the lens by 8.7 mm and 3 are wanted, so 6 mm further back is too far
    assert not guard.rows(bar.translate((0, -6.0, 0)))[0][1]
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


def test_the_front_panels_stay_off_the_neck_standoffs_and_the_camera_mount():
    solids = fastening.placed(A.assembly())
    for side in ("right", "left"):
        panel = solids[f"panel_front_{side}"]
        assert panel.distance_to(F.parts()[f"standoff_neck_{side}"]) > 0.3
        assert panel.distance_to(solids["camera_mount_19"]) > 0.15


def test_the_shop_is_told_how_the_weave_lies():
    rows = {"carbon": [{"part": name} for name in F.SHEETS]}
    add_weave(rows)
    assert {r["part"]: r["weave_deg"] for r in rows["carbon"]} == sizing.WEAVE
    assert abs(sizing.WEAVE["plate_mid"] - P.ARM_ANGLE) < 7.0  # along the arms, near enough
