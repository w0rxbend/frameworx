"""Orb: the engine's geometric checks on this design, its cargo, its arms on their real roots and the jobs on it."""

import json
from dataclasses import replace
from math import hypot
from pathlib import Path

import pytest
from stinger import accessories as A
from stinger import checks as C
from stinger import design, dressed, fastening, motors, structure
from stinger import equipment as E
from stinger import frame as F
from stinger import params as P
from stinger.export import accessory_clashes, density

from orb import aero, analysis, fit, payload, profiles, sizing
from orb.__main__ import add_weave
from orb.accessories import cargo, leg, perch, shell

STUDY = json.loads((Path(__file__).parents[1] / "studies" / "arm_fea.json").read_text(encoding="utf-8"))
ACCESSORIES = {acc.name: acc for acc in A.build_all()}
FORMER_CARBON = 302.2  # g, the frame before this one


def test_the_engine_is_configured_for_this_design():
    assert (P.T_ARM, P.T_BOTTOM, P.T_MID) == (sizing.T_ARM, sizing.T_BOTTOM, sizing.T_DECK)
    assert not P.BRACES and P.BAY_ON_DECK
    assert len(P.STANDOFFS) == 10
    assert {(z0, h) for (_x, _y, z0, h) in P.STANDOFFS.values()} == {(P.Z_DECK, sizing.STANDOFF_H)}
    assert set(F.SHEETS) == {"plate_bottom", "plate_mid", "plate_top", "arm", "puck"} == set(sizing.WEAVE)


def test_the_makers_motors_go_on_and_not_on_the_old_square():
    """Makers print the diameter of the screws' circle. The holes once stood at the corners of a square of that side."""
    circle = {m.circle_d for m in motors.fitted()}
    assert circle == {P.MOTOR_CIRCLE_D} == {19.0}
    rows = motors.pad_rows()
    assert all(ok for _name, ok, _text in rows), rows
    square = motors.pad_rows(motors.redrilled(P.MOTOR_CIRCLE_D / 2**0.5))
    assert not square[0][1] and not square[1][1] and not square[2][1], square


def test_the_carbon_weighs_15_percent_less_and_the_frame_is_lower():
    carbon = sum(v for k, v in C.mass().items() if not k.startswith("standoff"))
    assert carbon < design.MASS_LIMIT <= 0.85 * FORMER_CARBON
    assert P.Z_ROOF < 48.5


def test_layout_is_a_true_x_about_the_load():
    assert P.MOTOR_X == pytest.approx(P.MOTOR_Y)
    assert P.ARM_ANGLE == pytest.approx(45.0)
    assert {round(hypot(*xy), 6) for xy in P.MOTORS.values()} == {sizing.MOTOR_R}
    assert {round(hypot(x, y), 6) for x, y in profiles.CARGO_BOLTS} == {round(hypot(*P.S) + sizing.CARGO_U, 6)}


def test_the_bare_arm_is_not_what_breaks():
    """The engine's beam with a rigid root: only its strength is used, and the joint gives way long before."""
    edge = P.ARM_BOLT_U[1] + P.LEG_R
    arm = structure.Arm(
        "orb",
        P.T_ARM,
        P.ARM_LEN - edge,
        lambda x: 2 * P.arm_half_width(x + edge),
        pad=P.ARM_NECK_BACK,
        tip_mass=design.TIP_MASS,
    )
    result = structure.analyse(arm)
    assert result.freq_v > 330  # the figure this frame used to be sized by: of an arm in a vice, so it proves little
    assert result.load_v > 1500 and result.load_h > 3500
    assert result.load_v > 2 * analysis.up_joint()[0] and result.load_h > analysis.side_joint()[0]


def test_no_arm_rings_in_a_hover_with_or_without_the_load():
    failed = [row for row in analysis.checks() if not row[1]]
    assert not failed, failed
    lo, hi = analysis.hover_band()
    assert 100.0 < lo < hi < 220.0
    assert not analysis.mode_row(0.5 * (lo + hi), "a mode in the band")[1]
    assert not analysis.mode_row(1.09 * hi, "a mode too close above it")[1]
    assert not analysis.mode_row(0.5 * lo, "an arm below it")[1]


def test_the_rated_load_is_what_the_modes_allow():
    lowest = analysis.lowest_mode()
    spare = analysis.clear_load(lowest)
    assert analysis.RATED_LOAD <= spare
    _lo, hi = analysis.hover_band(spare)
    assert hi * (1 + analysis.BLOCKED) == pytest.approx(lowest)
    assert analysis.LOADS[max(analysis.LOADS, key=analysis.LOADS.get)] == analysis.RATED_LOAD


def test_the_root_springs_come_from_the_study_of_this_frame():
    """The 3D study was made from the plates, bolts and loads of today, and the constants are fitted to it."""
    assert STUDY["frame"] == json.loads(json.dumps(analysis.study_inputs()))
    case = STUDY["cases"]["v2"]["results"]
    for key, root in analysis.ROOT.items():
        hz = case["/".join(key)]["arm_hz"]
        assert analysis.mode(root) == pytest.approx(hz, abs=0.2), key
    assert analysis.twist() == pytest.approx(min(r["twist_hz"] for r in case.values()), abs=0.2)
    assert pytest.approx(max(r["pull"] for r in case.values())) == analysis.PULL
    lowest = min(case, key=lambda k: case[k]["arm_hz"])
    assert lowest.endswith("/parted")  # the checks go by the arms' lowest mode, and this is where it comes from
    coarse = STUDY["mesh_check"]["results"]
    assert {k.split("/")[2] for k in coarse} == {"parted", "slip"}
    assert all(coarse[k]["arm_hz"] == pytest.approx(case[k]["arm_hz"], rel=0.03) for k in coarse)


def test_no_mode_of_the_whole_frame_lies_in_or_near_the_hover_band():
    """From the study's half model, free in the air, its layers free to part, with a pack and every load. Every mode it
    found is looked at."""
    lo, hi = analysis.hover_band()
    whole = STUDY["whole"]["parted"]["results"]
    assert {k.split("/")[0] for k in whole} == set(analysis.LOADS) and len(whole) == 2 * len(analysis.LOADS)
    found = [hz for modes in whole.values() for hz, _place in modes]
    assert all(hz <= lo * (1 - analysis.BLOCKED) or hz >= hi * (1 + analysis.BLOCKED) for hz in found)
    assert analysis.WHOLE["next"] == min(hz for hz in found if hz > (lo + hi) / 2)
    assert not [hz for hz in found if hz < (lo + hi) / 2]
    slip = STUDY["whole"]["slip"]["results"]
    assert all(slip[k][0][0] > whole[k][0][0] for k in whole)  # layers that stay in touch only make it stiffer


def test_the_study_says_what_its_tie_radius_is_worth():
    """How far round a bolt the layers hold is assumed. The figure used lies between those of the other radii."""
    tied = {float(k.split()[0]): hz for k, hz in STUDY["tie_check"]["results"].items()}
    assert sorted(tied) == [3.5, 4.5, 6.0]
    assert tied[4.5] == STUDY["mesh_check"]["results"]["front/opposed/parted"]["arm_hz"]
    assert tied[3.5] < tied[4.5] < tied[6.0]


def test_the_study_carries_the_whole_aircraft():
    """What the half model has on board weighs what the hover band is made from."""
    carbon = sum(C.mass().values())
    aboard = sum(row[-1] for row in analysis.aboard(analysis.PACK_G))
    model = carbon + aboard + 4 * (analysis.tip() + analysis.LINE_G)
    assert model == pytest.approx(analysis.empty(), rel=0.02)

    def prints(*names):
        accs = [ACCESSORIES[n] for n in names]
        return sum(p.volume * density(a.material) for a in accs for p in (a.part, *a.instances))

    assert analysis.PAD_EXTRA - analysis.MOTOR_SCREWS_G == pytest.approx(prints("arm_guard") / 4, abs=0.2)
    on = {row[0]: row[-1] for row in analysis.ABOARD}
    assert on["shell"] == pytest.approx(prints("shell_a", "shell_b"), abs=1.5)
    assert 20.0 < on["legs and the arm bolts"] - prints("leg") < 32.0
    assert prints("battery_pad") == pytest.approx(analysis.PAD_G, abs=1.0)


def test_the_arm_itself_takes_the_side_load_too():
    sums = analysis.side_arm()
    assert min(sums.values()) >= analysis.SIDE_MIN
    plane = STUDY["side_arm"]
    rails, walls = sums["the arm's rails beside a window"], sums["the arm's walls between two windows"]
    assert rails <= 1.10 * analysis.STRENGTH / plane["along_mpa_per_n"]
    assert walls <= 1.10 * analysis.SHEAR / plane["shear_mpa_per_n"]
    slotted = replace(analysis.joint(), windows=((47.0, 69.0, 8.5),))
    assert analysis.side_joint(held=slotted)[0] < analysis.SIDE_MIN


def test_the_arms_are_held_better_than_in_the_frame_before():
    """Same method, same loads, same mesh for both frames."""
    old, new = STUDY["cases"]["v1"]["results"], STUDY["mesh_check"]["results"]
    for key, row in old.items():
        assert new[key]["arm_hz"] > 1.5 * row["arm_hz"], key
    first = analysis.former_joint()
    assert analysis.up_joint()[0] > 1.5 * analysis.up_joint(held=first)[0]
    assert analysis.side_joint()[0] > 1.5 * analysis.side_joint(held=first)[0]


def test_every_frame_check_passes():
    failed = [row for row in C.frame_checks() if not row[1]]
    assert not failed, failed


def test_profiles_are_arcs_and_lines():
    for make in F.SHEETS.values():
        kinds = {e.geom_type.name for e in make().face().edges()}
        assert kinds <= {"LINE", "CIRCLE"}, kinds


def test_no_propeller_is_over_the_body_or_the_load():
    disc_of = {name: E.cylinder(*xy, -80.0, 80.0, P.PROP_D) for name, xy in P.MOTORS.items()}
    body = {"top plate": F.parts()["plate_top"], "load": payload.crate()}
    body |= {n: p for n, p in fastening.placed(A.assembly()).items() if n.startswith(("shell", "cargo", "perch"))}
    for disc in disc_of.values():
        assert not {n for n, p in body.items() if C.overlap(p, disc) > C.EPS}
        assert C.overlap(F.parts()["plate_mid"], E.cylinder(0, 0, -80, 80, 2 * sizing.BODY_R) & disc) < C.EPS
    assert hypot(payload.CRATE[0], payload.CRATE[1]) / 2 < payload.SHADOW_R


def test_aerodynamic_figures():
    report = aero.report()
    assert report["blockage_percent"] < 6.0  # arms and fingers under a propeller
    assert report["hull_clearance_mm"] >= P.PROP_MARGIN
    area = report["frontal_area_cm2"]
    assert area["with load"] == pytest.approx(area["total"] + area["load"], abs=0.1) and area["load"] > 40.0
    ideal, real = aero.hover_power(2.5)
    assert 150 < ideal < real < 800


def test_cargo_plate_grid():
    nuts = cargo.grid()
    assert len(nuts) == len(set(nuts)) == analysis.CARGO_NUTS
    assert {(sx * 15.25, sy * 15.25) for sx in (1, -1) for sy in (1, -1)} <= set(nuts)  # a 30.5 mm square
    assert all(m in nuts for m in cargo.MOUNTS)
    assert payload.FEET_Z < payload.CARGO_Z - payload.CRATE[2] - 5.0


def test_every_nut_of_the_grid_is_held_by_the_plate_alone():
    plate = ACCESSORIES["cargo_plate"].part
    assert cargo.loose_nuts(plate) == []
    open_pockets = plate
    for xy in cargo.grid():
        open_pockets -= cargo.hex_pocket(xy, payload.CARGO_Z + cargo.NUT_FLOOR, cargo.Z_TOP + 1, cargo.M3_NUT_AF)
    assert cargo.loose_nuts(open_pockets) == cargo.grid()  # without the tabs a screw from below pushes them all out
    assert cargo.TAB[1] > cargo.FIT_NUT


def test_the_keeper_holds_the_cargo_bolts_nuts_with_the_frame_on_its_back():
    keeper = ACCESSORIES["cargo_keeper"].part
    assert all(row[1] for row in cargo.held_rows(keeper))
    low = keeper & E.box(-60, -60, P.Z_ARM, 60, 60, P.Z_ARM + 2.8)  # a ring as low as this lets both go
    assert [row[1] for row in cargo.held_rows(low)] == [False, False]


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
    rigid = {a.name for a in A.build_all() if a.material == "PETG"}
    assert rigid == {"cargo_plate", "cargo_keeper", "cargo_hook", "nut_keeper"}


@pytest.mark.parametrize("name", sorted(ACCESSORIES))
def test_accessory_checks(name):
    failed = [row for row in A.check(ACCESSORIES[name]) if not row[1]]
    assert not failed, failed


def test_installed_accessories_do_not_overlap():
    assert accessory_clashes() == []


def test_every_check_of_the_dressed_quad_passes():
    """Joints, screws, drivers, jobs, modes, the front line and the power parts, with everything fitted."""
    failed = [row for row in dressed.checks() if not row[1]]
    assert not failed, failed


def test_the_shell_comes_off_and_the_check_can_fail():
    solids = fit.scene()
    assert all(row[1] for row in fit.shell_rows(solids))
    low = {**solids, "plate_top": solids["plate_top"].translate((0, 0, -1.0))}  # the dome's edge would scrape along it
    assert not fit.shell_rows(low)[0][1]
    flat = {**solids, "shell_a": solids["shell_a"].translate((0, 0, -1.6))}  # nothing left of the latches' bite
    assert not fit.shell_rows(flat)[0][1]


def test_a_blade_that_points_at_the_body_is_in_the_shells_way():
    solids = fit.scene()
    assert fit.blade_rows(solids)[0][1]
    assert not fit.blade_rows(solids, turned=60.0)[0][1]
    assert 20.0 < fit.blocked_sector(solids["shell_a"], "front_right") < 45.0


def test_the_rim_has_one_section_all_the_way_round():
    """The bow at the nose used to be a plain prism that ended in steps under the rim's chamfer."""
    part = ACCESSORIES["shell_a"].part
    y, r = shell.BOW
    foot = E.cylinder(0.0, y, P.Z_MID - 3.0, shell.FOOT + 1.0, 2 * (r - 1.0))
    ahead = E.box(1.0, y + r - 5.0, shell.FOOT, 8.0, y + r + 1.0, shell.FOOT + 0.9)
    assert C.overlap(part, ahead - foot) < C.EPS  # the chamfer runs on under the bow
    assert part.bounding_box().max.Y == pytest.approx(y + r, abs=0.01)


def test_the_shells_latches_and_groove_hold_it():
    solids = fit.scene()
    assert fit.hold_rows(solids)[0][1]
    assert len(shell.LATCHES) == 2
    smooth = {**solids, "plate_mid": solids["plate_mid"] & E.cylinder(0, 0, P.Z_MID, P.Z_DECK, 2 * 73.0)}  # no edge
    assert not fit.hold_rows(smooth)[0][1]


def test_an_arm_comes_out_past_the_cargo_plate_and_the_stack():
    solids = fit.scene()
    assert all(row[1] for row in fit.arm_rows(solids))
    assert fastening.arm_bolts_to_undo(fastening.joints()) == 2
    arms = [p for n, p in F.parts().items() if n.startswith("arm_")]
    for x, y in (*P.quad(P.S), *profiles.CARGO_BOLTS):
        bolt = E.cylinder(x, y, P.Z_BOTTOM - 5, P.Z_TOP, 6.5)  # the shank, its head and its nut
        assert all(C.overlap(bolt, arm) < C.EPS for arm in arms)
    puck = solids["puck_front_right"].translate((10.0, 10.0, 0.0))  # out where an arm's root would meet it
    assert fit.arm_rows({**solids, "puck_front_right": puck})[0][1]  # behind the arm: it does not hinder
    ahead = solids["puck_front_right"].translate((52.0, 52.0, 0.0))
    assert not fit.arm_rows({**solids, "puck_front_right": ahead})[0][1]


def test_the_cargo_plate_comes_off_on_its_own_screws():
    solids = fit.scene()
    assert fit.cargo_rows(solids)[0][1]
    names = {j.name: j for j in fastening.joints()}
    assert not names["cargo_plate"].arm and names["cargo_plate"].qty == 4


def test_the_gear_has_room_and_the_check_can_fail():
    solids = fit.scene()
    assert all(row[1] for row in fit.gear_rows(solids))
    out = {**solids, "capacitor": solids["capacitor"].translate((0, 6.0, 0))}  # up into the dome
    assert not fit.gear_rows(out)[0][1]


def test_a_tilted_camera_uses_the_window_and_the_fork():
    """The bay is 25 mm high and a 22 mm camera at 30 degrees is not: without its two openings it would not fit."""
    sweep = E.camera_sweep(E.CAM_MINI).bounding_box()
    assert sweep.min.Z < P.Z_DECK and sweep.max.Z > P.Z_TOP
    for name in ("camera_mount_19", "camera_mount_22"):
        assert all(row[1] for row in ACCESSORIES[name].checks)


def test_no_printed_part_is_in_the_clamp_of_an_arm_bolt():
    """The legs hang on arm bolts: take their metal sleeves away and the check must fail."""
    fitted = A.assembly()
    joint = next(j for j in fastening.joints() if j.name == "leg")
    joint = joint.under(joint.at[0])
    world, plastic = fastening.world(fitted, [joint]), fastening.polymers(fitted)
    _j, screw = fastening.fit([joint], world)[0]
    assert not fastening.arm_clamp_faults(joint, screw, world, plastic)
    bare = {n: p for n, p in world.items() if not n.startswith("leg_sleeve")}
    assert fastening.arm_clamp_faults(joint, screw, bare, plastic)


def test_every_leg_bolt_is_reached_with_the_shell_on():
    joint = next(j for j in fastening.joints() if j.name == "leg")
    fitted = A.assembly()
    world, plastic = fastening.world(fitted, [joint]), fastening.polymers(fitted)
    one = joint.under(joint.at[0])
    out = 28.0 / 2**0.5  # a dome this much wider would stand over the bolt
    wide = {**world, "shell_a": world["shell_a"].translate((out, out, 0.0))}
    for solids, blocked in ((world, False), (wide, True)):
        kinds = {k for j, s in fastening.fit([one], solids) for k, _t in fastening.faults(j, s, solids, plastic)}
        assert ("driver" in kinds) == blocked, kinds


def test_a_leg_cannot_turn_on_its_one_bolt():
    part, belly = ACCESSORIES["leg"].part, F.parts()["plate_bottom"]
    x, y = P.C
    turned = part.translate((-x, -y, 0.0)).rotate(E.Axis.Z, 5.0).translate((x, y, 0.0))
    assert C.overlap(part, belly) < C.EPS < 0.5 < C.overlap(turned, belly)
    assert leg.PEG_H < P.T_BOTTOM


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


def test_the_shop_is_told_how_the_weave_lies():
    rows = {"carbon": [{"part": name} for name in F.SHEETS]}
    add_weave(rows)
    assert {r["part"]: r["weave_deg"] for r in rows["carbon"]} == sizing.WEAVE
    assert sizing.WEAVE["plate_mid"] == sizing.WEAVE["plate_bottom"] == pytest.approx(P.ARM_ANGLE)
