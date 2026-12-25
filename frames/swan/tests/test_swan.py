"""Swan's invariants. The geometry is slow to build, so it is built once per session."""

from math import hypot

import pytest

from swan import analysis as AN
from swan import geometry as GEO
from swan import landing as LAND
from swan import params as P
from swan.accessories import landing_leg as LEG
from swan.checks import PRINT, frame_checks, overlap


def test_wide_x_layout_keeps_nose_channel_and_tip_gap():
    assert P.X_M - P.PROP_KEEPOUT >= P.NOSE_HALF - 1e-9
    assert 2 * P.Y_M - P.PROP_D >= P.TIP_GAP_MIN
    assert P.X_M > P.Y_M  # wide, not stretched


def test_layout_study_picks_the_smallest_diagonal_with_the_channel():
    rows = AN.layout_study()
    ok = [r for r in rows if r.nose_channel >= P.NOSE_HALF - 1e-9 and r.tip_gap_side >= P.TIP_GAP_MIN]
    assert min(ok, key=lambda r: r.diagonal).name.endswith("(Swan)")


def test_fully_stressed_chords_reach_the_design_load():
    arm = AN.chosen()
    assert arm.f_vertical == pytest.approx(P.F_DESIGN, rel=0.03)


def test_swan_arm_beats_a_flat_plank_of_its_mass():
    rows = {r.name: r for r in AN.arm_study()}
    swan = AN.chosen()
    plank = rows["flat plank 8 mm, same outline"]
    assert swan.mass < plank.mass
    assert swan.k_vertical / swan.mass > plank.k_vertical / plank.mass


def test_chords_never_thinner_than_the_minimum():
    q = "front_right"
    u0, u1 = GEO.window_zone(q)
    assert all(GEO.chord_width(q, u0 + (u1 - u0) * k / 20) >= P.CHORD_MIN for k in range(21))


def test_arm_top_falls_from_root_to_collar():
    q = "front_right"
    hs = [GEO.arm_top(q, u) for u in range(0, 70, 2)]
    assert hs[0] == P.Z_ROOT and hs[-1] == P.Z_COLLAR
    assert all(a >= b - 1e-9 for a, b in zip(hs, hs[1:], strict=False))


def test_canopy_ceilings_are_terraces():
    levels = [z for z, _y0, _y1 in GEO.terraces()]
    assert all(a > b for a, b in zip(levels, levels[1:], strict=False))


def test_inner_profile_never_leans_in_faster_than_45_deg():
    for y in (-30.0, 0.0, 25.0):
        prof = GEO.inner_profile(y, GEO.ceiling_at(y))[:-1]
        for (x0, z0), (x1, z1) in zip(prof, prof[1:], strict=False):
            assert x0 - x1 <= (z1 - z0) + 1e-6


def test_motors_are_symmetric():
    xs = sorted(abs(x) for x, _ in P.MOTORS.values())
    ys = sorted(abs(y) for _, y in P.MOTORS.values())
    assert xs[0] == xs[-1] and ys[0] == ys[-1]
    assert P.DIAGONAL == pytest.approx(2 * hypot(P.X_M, P.Y_M))


@pytest.fixture(scope="session")
def rows():
    return frame_checks() + LAND.landing_checks()


def test_every_frame_check_passes(rows):
    failed = [r for r in rows if not r[1]]
    assert not failed, failed


def test_parts_do_not_overlap():
    parts = GEO.parts()
    assert overlap(parts["unibody"], parts["canopy"]) < 1e-3


def test_print_rules_cover_both_parts():
    assert set(PRINT) == set(GEO.parts())


def test_accessories_pass_their_checks():
    from swan import accessories as ACC

    bad = [(a.name, r[0], r[2]) for a in ACC.build_all() for r in ACC.check(a) if not r[1]]
    assert not bad, bad
    assert not ACC.clashes()


def failing(rows) -> list[str]:
    return [r[0] for r in rows if not r[1]]


def test_legs_too_short_put_the_battery_on_the_ground():
    short = [p.translate((0, 0, P.PACK_CLEAR)) for p in LEG.placed(LEG.leg_local())]
    assert any("battery stays" in n for n in failing(LAND.landing_checks(legs=short)))


def test_a_missing_leg_is_caught():
    three = LEG.placed(LEG.leg_local())[:3]
    assert any("four feet" in n for n in failing(LAND.landing_checks(legs=three)))


def test_wrong_motor_screws_are_caught():
    for screw in (P.MOTOR_SCREW - 2.0, P.MOTOR_SCREW + 2.0):
        assert any("mm of thread" in n for n in failing(LAND.landing_checks(screw=screw)))


def postless_clamp():
    return LEG.clamp_local() - GEO.box(-200, -200, -P.T_FLANGE, 200, 200, 1.0)


def test_a_clamp_without_posts_would_squeeze_tpu():
    bad = failing(LAND.landing_checks(clamps=LEG.placed(postless_clamp())))
    assert any("posts bear" in n for n in bad)


def test_a_clamp_that_lets_the_leg_slide_is_caught():
    slack = postless_clamp() - GEO.cyl(P.LEG_OUT, 0, -P.T_FLANGE - P.T_CLAMP - 1, 0.0, P.LEG_D[0] + 4.0)
    bad = failing(LAND.landing_checks(clamps=LEG.placed(slack)))
    assert any("holds the leg" in n for n in bad)
