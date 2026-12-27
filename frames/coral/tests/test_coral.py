"""Coral's invariants. The geometry is slow to build, so it is built once per session (geometry caches it)
and the full frame check runs once, in a session fixture."""

from math import hypot, radians, sin

import pytest

from coral import analysis as AN
from coral import geometry as GEO
from coral import params as P
from coral.checks import MASS_LIMIT, PRINT, frame_checks, leg_checks, mass, overlap


def test_true_x_tip_gap_in_the_preferred_range():
    assert P.X_M == P.Y_M
    assert 25.0 <= 2 * P.X_M - P.PROP_D <= 30.0
    assert P.DIAGONAL == pytest.approx(2 * hypot(P.X_M, P.Y_M))


def test_layout_study_has_coral_with_equal_arms_and_a_clear_battery():
    rows = {r.name: r for r in AN.layout_study()}
    coral = next(r for n, r in rows.items() if "(Coral)" in n)
    assert coral.same_arms and coral.battery_clear >= P.PROP_MARGIN
    tight = rows["true X, tip gap 20"]
    assert tight.battery_clear < coral.battery_clear


def test_coral_arm_is_stiffer_and_lighter_than_a_flat_plank():
    rows = AN.arm_study()
    plank, coral = rows[0], rows[-1]
    assert coral.mass < plank.mass
    assert coral.k_vertical > 10 * plank.k_vertical
    assert coral.f_vertical > 2 * plank.f_vertical


def test_equal_strength_rivals_are_heavier():
    rows = AN.arm_study()
    coral = rows[-1]
    for rival in rows[1:3]:  # the thick plank and the Swan-style truss, sized to Coral's vertical strength
        assert rival.f_vertical == pytest.approx(coral.f_vertical, rel=0.03)
        assert rival.mass > coral.mass


def test_flange_edge_strips_carry_the_side_load():
    for r in (45.0, 60.0, 80.0):
        sec = AN.coral_section(r)
        sigma = P.F_SIDE * (P.R_M - r) * sec.c_lat / sec.i_lat
        assert sigma <= P.STRENGTH * 1.02


def test_web_windows_are_droplets_that_print_upside_down():
    phi = radians(P.TIP_DROP)
    for w in GEO.web_windows():
        tip = min(w, key=lambda p: p[1])
        # the two sides that meet at the tip rise at 90 - TIP_DROP degrees: no bridge when printed inverted
        for p in (w[0], w[-2]):
            run, rise = abs(p[0] - tip[0]), p[1] - tip[1]
            assert rise / hypot(run, rise) >= sin(radians(90) - phi) - 1e-6


def test_chord_arches_up_between_keel_and_leg():
    zs = [GEO.chord_z(r) for r in range(40, 120, 5)]
    crest = max(zs)
    assert zs[0] < crest - 8 and zs[-1] < crest - 8


def test_shin_leans_out_and_tapers():
    assert GEO.shin_r(P.Z_FOOT) > GEO.shin_r(0.0)
    assert GEO.shin_half(P.Z_FOOT)[0] < GEO.shin_half(0.0)[0]


def test_layers_hold_more_than_the_flat_plank_breaks_at():
    lay = AN.layer_checks()
    plank = AN.arm_study()[0]
    assert lay.f_web_shear > plank.f_vertical
    assert lay.f_chord_cross > plank.f_vertical


def test_props_are_5_inch_on_a_222_mm_true_x():
    assert P.PROP_D / 25.4 == pytest.approx(5.1, abs=0.01)
    assert round(P.DIAGONAL, 1) == 222.0
    assert P.R_M == pytest.approx(P.DIAGONAL / 2)


def test_motors_are_mirror_symmetric_on_both_axes():
    for q, (x, y) in P.MOTORS.items():
        sx, sy = P.sign(q)
        assert (x, y) == (sx * P.X_M, sy * P.Y_M)
    xs = {round(x, 6) for x, _ in P.MOTORS.values()}
    ys = {round(y, 6) for _, y in P.MOTORS.values()}
    assert xs == {P.X_M, -P.X_M} and ys == {P.Y_M, -P.Y_M}


def test_arms_are_one_arm_mirrored_into_every_quadrant():
    for q in P.QUADS:
        sx, sy = P.sign(q)
        x, y = GEO.to_global(P.R_M, 0.0, q)
        assert (x, y) == pytest.approx(P.MOTORS[q])
        # a point off the arm's axis mirrors with it
        fx, fy = GEO.to_global(50.0, 5.0, "front_right")
        assert GEO.to_global(50.0, 5.0, q) == pytest.approx((sx * fx, sy * fy))
        holes = GEO.motor_holes(q)
        assert len(holes) == 4
        assert all(hypot(hx - P.MOTORS[q][0], hy - P.MOTORS[q][1]) == pytest.approx(P.MOTOR_CIRCLE_D / 2)
                   for hx, hy in holes)  # fmt: skip


def test_flange_tapers_like_the_moment_from_root_to_pad():
    r0, r1 = GEO.r_wall(), P.R_M - P.PAD_R
    ws = [GEO.flange_half_width(r0 + (r1 - r0) * i / 20) for i in range(21)]
    assert ws[0] == pytest.approx(P.W_ROOT) and ws[-1] == pytest.approx(P.W_TIP)
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))


def test_flange_windows_leave_the_web_strip_and_edge_strips_solid():
    for a0, a1 in GEO.flange_window_spans():
        for i in range(1, 20):
            r = a0 + (a1 - a0) * i / 20
            win = GEO.flange_window(r, 1)
            if win is None:
                continue
            inner, outer = win
            assert inner == pytest.approx(P.STRIP)
            assert outer <= GEO.flange_half_width(r) - GEO.edge_strip(r) + 1e-6


def test_keel_outline_is_mirror_symmetric():
    pts = P.KEEL
    assert pts[0][0] == 0.0 and pts[-1][0] == 0.0  # it starts and ends on the centre line, then mirrors
    for y in (-50.0, -20.0, 0.0, 20.0, 50.0):
        w = GEO.half_width(y)
        assert GEO.inside_keel(w - 0.5, y) and GEO.inside_keel(-(w - 0.5), y)
        assert not GEO.inside_keel(w + 0.5, y) and not GEO.inside_keel(-(w + 0.5), y)


def test_feet_stand_on_a_symmetric_square_wider_than_the_motors():
    from coral import accessories as ACC

    tips = next(a for a in ACC.build_all() if a.name == "leg_tip")
    boxes = [p.bounding_box() for p in (tips.part, *tips.instances)]
    assert len(boxes) == 4
    assert all(b.min.Z == pytest.approx(P.Z_GROUND, abs=1e-3) for b in boxes)
    xs = sorted(abs(b.center().X) for b in boxes)
    ys = sorted(abs(b.center().Y) for b in boxes)
    assert xs[-1] - xs[0] < 0.01 and ys[-1] - ys[0] < 0.01
    assert xs[0] > P.X_M and ys[0] > P.Y_M  # the shins splay out


@pytest.fixture(scope="session")
def rows():
    return frame_checks()


def test_every_frame_check_passes(rows):
    failed = [r for r in rows if not r[1]]
    assert not failed, failed


def test_the_key_clearances_are_all_still_checked(rows):
    names = {r[0] for r in rows}
    must = {
        "props clear each other",
        "unibody and belly do not overlap",
        "camera 20-45 deg fits",
        "battery on its pad fits",
        "XT60 in its pocket fits",
        "stack bolts fits",
        "stands level on its four feet",
        "nothing else touches the ground",
        "camera clears the ground",
        "props ride high",
        SIDEWAYS,
        STRAIGHT,
        "a broken foot slides out once its screw is out",
        "one M2x10 across the shin holds the foot",
        "motor screws: head and driver clear the legs",
    }
    must |= {f"prop {q}: frame {P.PROP_MARGIN} mm outside its disc" for q in P.QUADS}
    must |= {f"motor {q}: the bell spins free" for q in P.QUADS}
    assert must <= names, must - names
    assert len(rows) == 39


def test_unibody_is_mirror_symmetric_left_to_right():
    bb = GEO.parts()["unibody"].bounding_box()
    assert bb.min.X == pytest.approx(-bb.max.X, abs=0.05)
    assert bb.max.Z == pytest.approx(0.0, abs=1e-3)  # the flat top is the deck
    assert bb.min.Z == pytest.approx(min(P.Z_KEEL, P.Z_SPLIT), abs=1e-3)  # keel or shins: the feet are separate
    from coral import accessories as ACC

    foot = next(a for a in ACC.build_all() if a.name == "leg_foot").part.bounding_box()
    assert foot.min.Z == pytest.approx(P.Z_FOOT, abs=1e-3)  # and they still reach where the printed ones did


def test_unibody_prints_upside_down_on_its_flat_top():
    bedded = GEO.bedded("unibody", GEO.parts()["unibody"])
    bb = bedded.bounding_box()
    assert bb.min.Z == pytest.approx(0.0, abs=1e-6)
    assert bb.size.Z == pytest.approx(-min(P.Z_KEEL, P.Z_SPLIT), abs=1e-3)
    on_bed = sum(
        f.area
        for f in bedded.faces()
        if f.geom_type.name == "PLANE" and abs(f.center().Z) < 1e-3 and f.normal_at().Z < -0.999
    )
    assert on_bed > 10000.0  # deck, flanges and pads: one big first layer


def test_frame_mass_is_inside_the_budget():
    m = mass()
    assert set(m) == {"unibody", "belly"}
    assert sum(m.values()) < MASS_LIMIT


def test_parts_do_not_overlap():
    parts = GEO.parts()
    assert overlap(parts["unibody"], parts["belly"]) < 1e-3


def test_print_rules_cover_both_parts():
    assert set(PRINT) == set(GEO.parts())


def test_accessories_pass_their_checks():
    from coral import accessories as ACC

    bad = [(a.name, r[0], r[2]) for a in ACC.build_all() for r in ACC.check(a) if not r[1]]
    assert not bad, bad
    assert not ACC.clashes()


def test_the_foot_breaks_well_before_the_shin_and_its_socket():
    fuse, shin, mouth = AN.fuse_load(), AN.shin_capacity(), AN.socket_capacity()
    for f, holds, splits in zip(fuse, shin, mouth, strict=True):
        assert 60.0 <= f <= 80.0  # strong enough for a normal landing, weak enough to go first
        assert holds >= P.FUSE_MARGIN * f and splits >= P.FUSE_MARGIN * f


def test_a_straight_landing_breaks_the_foot_before_the_arm():
    """The leg leans, so an upward push bends the neck as well as pressing on it."""
    lay = AN.layer_checks()
    middle, edge = AN.landing_loads()
    x = GEO.shin_r(P.Z_GROUND) - GEO.shin_r(P.Z_SPLIT) + P.NECK_IN  # the sole's middle, outboard of the neck
    a, b = P.NECK
    combined = middle / (a * b) + middle * x / (b * a * a / 6)
    assert combined == pytest.approx(P.STRENGTH)
    assert middle < 0.3 * P.STRENGTH * a * b  # pressure alone would say more than three times as much
    assert P.LANDING_MARGIN * middle <= lay.f_foot_up
    assert edge < middle / 2


def test_a_slanting_blow_breaks_the_square_neck_sooner():
    lay = AN.layer_checks()
    assert lay.f_fuse_diagonal == pytest.approx(lay.f_fuse_side / 2**0.5)


def test_the_spigots_grip_balances_the_blow():
    push, top, reach = AN.spigot_grip()
    assert push - top == pytest.approx(1.0)
    # both pressures are triangles: the first ends at reach, the second grows from there to the spigot's top
    arm = (P.SPIGOT_L - (P.SPIGOT_L - reach) / 3) * top - reach / 3 * push
    assert arm == pytest.approx(P.Z_SPLIT - P.Z_GROUND)
    assert P.Z_PIN == pytest.approx(P.Z_SPLIT + reach, abs=0.2)  # the screw's hole sits where neither wall is pushed


SIDEWAYS = "a sideways landing breaks the foot, not the leg (2 times over)"
STRAIGHT = "a straight landing breaks the foot, not the arm (1.3 times over)"


def test_a_neck_too_thick_to_be_a_fuse_is_caught():
    bad = [r[0] for r in leg_checks(neck=(6.0, 6.0)) if not r[1]]
    assert bad == [SIDEWAYS, STRAIGHT]


def test_a_neck_right_above_the_sole_would_let_the_arm_go_first(monkeypatch):
    """Where the neck first stood, on the leg's axis, with the sole centred under the foot's end."""
    monkeypatch.setattr(P, "NECK_IN", GEO.shin_r(P.Z_FOOT) - GEO.shin_r(P.Z_GROUND))
    bad = [r[0] for r in leg_checks() if not r[1]]
    assert bad == [STRAIGHT]


def test_the_old_narrow_shin_is_caught(monkeypatch):
    monkeypatch.setattr(P, "SHIN_TOP", (15.0, 9.0))
    monkeypatch.setattr(P, "SHIN_FOOT", (10.0, 7.0))
    assert min(AN.shin_capacity()) < P.FUSE_MARGIN * min(AN.fuse_load())


def test_a_thin_walled_socket_is_caught(monkeypatch):
    """The first socket: short, in a shin that narrowed towards it. The shin held; the mouth would have split."""
    monkeypatch.setattr(P, "SHIN_TOP", (15.0, 12.0))
    monkeypatch.setattr(P, "SHIN_FOOT", (10.0, 9.5))
    monkeypatch.setattr(P, "SPIGOT", (6.5, 6.0, 1.6))
    monkeypatch.setattr(P, "SPIGOT_L", 7.8)
    monkeypatch.setattr(P, "Z_PIN", -26.5)
    assert min(AN.shin_capacity()) >= P.FUSE_MARGIN * max(AN.fuse_load())
    assert AN.socket_capacity() == pytest.approx((33.0, 33.0), abs=0.6)  # against 71 N for the neck
    assert SIDEWAYS in [r[0] for r in leg_checks() if not r[1]]


def test_a_foot_without_its_screw_hole_is_caught():
    from coral.accessories import leg_foot

    one = leg_foot.local()
    plug = GEO.Pos(GEO.shin_r(P.Z_PIN), 0, P.Z_PIN) * GEO.Cylinder(1.0, P.SPIGOT[1], rotation=(90, 0, 0))
    bad = [r[0] for r in leg_checks(foot=GEO.place(one + plug, "front_right")) if not r[1]]
    assert "one M2x10 across the shin holds the foot" in bad


def test_the_unibody_keeps_tight_tolerances():
    """OCCT's clean step once joined a motor pad's rim to its flange 4 mm off; every later cut there came back wrong."""
    from OCP.BRep import BRep_Tool

    part = GEO.parts()["unibody"]
    assert max(BRep_Tool.Tolerance_s(v.wrapped) for v in part.vertices()) < 0.01
