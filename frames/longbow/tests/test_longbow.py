"""The frame and its printed parts, checked the same way `longbow check` does."""

import pytest

from longbow import accessories as ACC
from longbow import arm_fe as FE
from longbow import balance as BAL
from longbow import gear as G
from longbow import geometry as GEO
from longbow import params as P
from longbow.accessories import li_ion_tray as LIT
from longbow.checks import frame_checks, overlap, ways_out

FRAME = frame_checks()


@pytest.mark.parametrize("row", FRAME, ids=[r[0] for r in FRAME])
def test_frame(row):
    assert row[1], row[2]


@pytest.mark.parametrize("acc", ACC.build_all(), ids=lambda a: a.name)
def test_accessory(acc):
    failed = [r for r in ACC.check(acc) if not r[1]]
    assert not failed, failed


def test_no_accessory_clashes():
    assert ACC.clashes() == []


def test_the_study_takes_the_pad_as_it_is_cut():
    """Past the webs the upper skin is alone, with the bore and the screws' slots taken off it."""
    rs, widths = FE.pad_widths()
    assert rs[0] == P.WEB_R[1] and max(widths) <= 2 * P.PAD_R + 0.05
    assert widths[0] >= 2 * P.PAD_R - 0.5  # the shoulders reach the pad's full width where the webs end
    assert min(widths) < 2 * P.PAD_R - 6.0  # and the holes are taken off


def test_box_arm_beats_a_solid_arm():
    box, solid = FE.chosen(), FE.solid_arm(8.0)
    assert box.mass < 0.75 * solid.mass
    assert box.stiffness > 3 * solid.stiffness
    assert box.freq > 1.5 * solid.freq


def test_spacers_alone_do_not_make_a_box():
    assert FE.box_arm(12.0, "rigid").stiffness < FE.solid_arm(8.0).stiffness


def test_tail_has_vtx_and_two_rx_antennas():
    tail = next(a for a in ACC.build_all() if a.name == "tail_trident")
    rows = {r[0]: r[1] for r in tail.checks}
    assert rows["VTX antenna: SMA bulkhead, leaning back"]
    assert rows["two receiver antennas 90 deg apart"]
    assert rows["antennas above the props"]


def test_true_x_and_prop_size():
    xs = {(abs(x), abs(y)) for x, y in P.MOTORS.values()}
    assert len(xs) == 1
    x, y = xs.pop()
    assert abs(x - y) < 1e-6 and abs(2 * (x * x + y * y) ** 0.5 - P.WHEELBASE) < 0.01
    assert 7 * 25.4 <= P.PROP_D <= 8 * 25.4


def test_web_tabs_fit_their_slots():
    assert P.SLOT_W > P.T_WEB
    assert len(GEO.web_tabs(100.0)) == P.TABS


def test_an_esc_between_the_skins_could_never_come_out():
    """Where the ESC first sat: a 46 mm board in the cavity, 2.5 mm off the lower skin."""
    w, l, h = G.ESC
    z = P.Z_LOWER + P.T_SKIN + 2.5
    assert ways_out(G.box(-w / 2, -l / 2, z, w / 2, l / 2, z + h)) == []


def test_battery_claims_are_what_the_envelopes_hold():
    assert G.cells_in(G.LI_ION) == 6
    assert G.cells_in(G.BATTERY) == 4  # so the LiPo envelope never was a 6S1P, let alone a 6S2P
    assert G.lipo_mah(G.BATTERY) < 3000


def test_a_tray_without_lips_would_let_the_block_slide():
    bad = [r[0] for r in LIT.tray_checks(LIT.tray(lips=False)) if not r[1]]
    assert bad == ["lips and wings stop the block on all four sides"]


def test_the_li_ion_block_on_the_thin_pad_would_stand_on_two_screw_heads():
    """Why it needs its own tray: two roof screws are under it, and even a button head is taller than the pad."""
    x, y = LIT.posts()[0]
    head = G.cyl(x, y, P.Z_ROOF, P.Z_ROOF + LIT.HEAD[1], LIT.HEAD[0])
    on_pad = G.li_ion().translate((0, 0, G.PAD_T - G.TRAY_T))
    assert overlap(on_pad, head) > 1.0
    assert overlap(G.li_ion(), LIT.screws()) == 0


def test_parts_fitted_instead_of_another_are_checked_for_clashes_too(monkeypatch):
    tray = next(a for a in ACC.build_all() if a.name == "li_ion_tray")
    monkeypatch.setattr(tray, "replaces", ())
    assert [c[:2] for c in ACC.clashes()] == [["li_ion_tray", "battery_pad"]]


def test_the_web_joint_outlasts_the_carbon():
    assert FE.joint().load > 1.25 * FE.chosen().load
    assert FE.joint(3).load < FE.chosen().load  # three tabs an edge would not


def test_both_packs_balance_near_the_motors_centre(monkeypatch):
    """An estimate from assumed masses, so 10 mm is a bound on the design, not a tolerance on a build."""
    here = BAL.study()
    assert len(here) == 2
    for b in here:
        assert abs(b.x) < 1.0 and abs(b.y) < 10.0, b
    monkeypatch.setattr(BAL.G, "BATTERY_Y", BAL.G.BATTERY_Y - 30.0)  # a pack hung far back is seen
    assert abs(BAL.study()[0].y) > 10.0
