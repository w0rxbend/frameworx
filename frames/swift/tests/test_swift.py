"""Swift: its size, its skeleton as a whole, its body and what it carries. The carbon box is in test_box.py, the
joints in test_joints.py, the prints in test_prints.py, the files in test_files.py: five parts that do not need each
other."""

import pytest

from swift import analysis as AN
from swift import gear as G
from swift import geometry as GEO
from swift import params as P
from swift import shell as S
from swift.checks import overlap


def test_wheelbase_is_the_smallest_round_size_whose_props_clear_the_body():
    rows = AN.wheelbase_study()
    ok = [r for r in rows if r.body_clearance > 0 and r.tip_gap >= P.TIP_GAP_MIN]
    assert min(ok, key=lambda r: r.wheelbase).wheelbase == P.WHEELBASE


def test_shell_inner_profile_never_leans_in_faster_than_45_deg():
    for y in (-40.0, 0.0, 30.0):
        prof = S.TOP.outer(y)
        c = S.raw_ceiling(prof, P.T_SHELL, S.TOP.bridge_half)
        inner = S.inner_profile(prof, P.T_SHELL, c)[:-1]
        for (x0, z0), (x1, z1) in zip(inner, inner[1:], strict=False):
            assert x0 - x1 <= (z1 - z0) + 1e-6


def test_the_top_shell_is_faceted_and_flat_topped():
    prof = S.outer_profile(30.0, 34.8)
    xs = [x for x, z in prof if z == pytest.approx(34.8)]
    assert max(xs) == pytest.approx(P.FACET_FLAT * 30.0)  # a flat top, 72 % of the half width
    assert S.flat_half(0.0) > 20.0


def test_the_arms_covers_are_cut_to_the_same_facets():
    """Upright sides, a bevel at 45 degrees and a flat top, from the body to the motor."""
    from swift import covers as K

    for u in (30.0, 60.0, 90.0, 130.0):
        b, z = K.outside(u), K.crest(u)
        assert b - K.flat_top(u) == pytest.approx(z - K.Z_SHOULDER)
        assert K.flat_top(u) > 5.0


def test_the_shells_part_on_the_parting_line():
    from swift import covers as K

    top, hull = S.shell_top().bounding_box(), K.hull().bounding_box()
    assert top.min.Z == pytest.approx(P.Z_MID, abs=1e-3)
    assert hull.max.Z == pytest.approx(P.Z_MID, abs=1e-3)
    assert hull.min.Z == pytest.approx(P.Z_RIM, abs=1e-3) == K.cover().bounding_box().min.Z


def test_the_bodys_crest_never_overshoots_and_has_no_steps():
    """One hump from nose to tail: no wave in the silhouette, and no height that its points do not name."""
    ys = [P.CREST[0][0] + (P.CREST[-1][0] - P.CREST[0][0]) * i / 400 for i in range(401)]
    zs = [S.curve(P.CREST, y) for y in ys]
    top = max(z for _y, z in P.CREST)
    assert max(zs) == pytest.approx(top)
    i = zs.index(max(zs))
    assert all(a <= b + 1e-9 for a, b in zip(zs[:i], zs[1 : i + 1], strict=True))
    assert all(a >= b - 1e-9 for a, b in zip(zs[i + 60 :], zs[i + 61 :], strict=False))


def test_the_wall_keeps_its_thickness_at_nose_and_tail():
    """The cavity follows the carbon's true offset: measured straight back from the tips, the wall is a full one."""
    top = S.shell_top()
    ends = [p[1] for p in GEO.body_points()]
    for tip, inward in ((max(ends), -1), (min(ends), 1)):
        line = GEO.box(-0.01, tip - 6.0, P.Z_MID + 1.0, 0.01, tip + 6.0, P.Z_MID + 1.02)
        hits = sorted(
            ((s.bounding_box().min.Y, s.bounding_box().max.Y) for s in (top & line).solids()),
            key=lambda b: inward * b[0],
        )
        assert hits[0][1] - hits[0][0] >= P.T_SHELL - 0.15


def test_the_legs_stand_well_below_the_hull():
    from swift import covers as K

    low = K.boot().bounding_box().min.Z
    assert low == pytest.approx(P.Z_GROUND, abs=1e-3)
    assert P.Z_RIM - P.Z_GROUND >= 10.0
    assert min(p.bounding_box().min.Z for p in GEO.parts().values()) - low >= 12.0


def test_the_light_bar_sits_out_of_the_cameras_way():
    """In the hull: the top shell comes off over the lens without it, and the bar shines from below the window."""
    from swift import covers as K

    pipe, strip = K.light_pipe(), G.led_strip()
    assert pipe.is_valid and len(pipe.solids()) == 1
    assert pipe.bounding_box().max.Z < P.Z_MID < G.camera_sweep().bounding_box().min.Z
    assert overlap(pipe, strip) < 1e-3 and overlap(pipe, K.hull()) < 1e-3 and overlap(strip, K.hull()) < 1e-3
    assert pipe.distance_to(strip) < 0.5  # on its back
    way = GEO.prism(GEO.slot(*P.LED_WAY, P.LED_WAY_W), P.Z_UPPER, P.Z_PLATE)
    assert overlap(way, GEO.parts()["upper_skin"]) < 1e-3  # its plug goes down through the upper skin


def test_every_skeleton_check_passes():
    from swift.checks import frame_checks

    assert not [r for r in frame_checks() if not r[1]]


def test_the_one_lollipop_clears_every_prop_disc():
    lolly = G.lollipop()
    assert len(lolly.solids()) == 1
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


def test_both_packs_are_real_cells():
    """Every pack in the table holds its cells: a 21700 is 21.7 mm across (22 with its wrap) and 70 mm long."""
    w, length, h = G.PACKS["6S1P 21700 Li-ion, 3 x 2 cells"]
    assert w >= 3 * 21.7
    assert length >= 70.0
    assert h >= 2 * 21.7
    cell = 3.1416 / 4 * 21.7**2 * 70.0
    assert w * length * h > 6 * cell
    assert not any(w * length * h > 12 * cell for w, length, h in G.PACKS.values())  # no 6S2P claim
