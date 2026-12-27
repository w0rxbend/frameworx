"""How Droplet is held together: every joint, and a change that breaks each kind of it."""

from dataclasses import replace

import pytest

from droplet import covers as K
from droplet import fastening as FS
from droplet import gear as G
from droplet import geometry as GEO
from droplet import hardware as HW
from droplet import params as P
from droplet import shell as S
from droplet.checks import overlap


def test_every_joint_is_real():
    assert not [r for r in FS.fastening_checks() if not r[1]]


def _screw(name: str) -> HW.Screw:
    return next(s for s in FS.screws() if s.name == name)


def _kinds(screw, world=None) -> set:
    return {kind for kind, _text in HW.check_screw(screw, world or FS.world())}


def _loose(capture: HW.Capture, **world) -> list:
    return HW.check_capture(capture, {**FS.world(), **world}, list(FS.screws()))


@pytest.mark.parametrize(
    ("name", "change", "kind"),
    [
        ("stack/bolt_0", {"length": 35.0}, "length"),  # stops short of the standoff's thread
        ("stack/bolt_0", {"length": 45.0}, "thread"),  # runs out of the standoff, into the deck's own screw
        ("motor/front_right_0", {"length": 3.0}, "length"),  # 1 mm into the motor
        ("motor/front_right_0", {"length": 8.0}, "length"),  # 6 mm: into the windings
        ("motor/front_right_0", {"at": (110.0, 110.0, P.Z_UPPER)}, "hole"),  # no hole there
        ("cap/base_0", {"length": 4.0}, "length"),  # 2 mm of thread in the cradle
        ("hull/0", {"at": (10.0, 20.0, P.HULL_SEAT)}, "hole"),  # no hole, no seat there
        ("hull/0", {"length": 8.0}, "length"),  # stops inside its nut
    ],
)
def test_a_wrong_screw_is_caught(name, change, kind):
    assert not _kinds(_screw(name))
    assert kind in _kinds(replace(_screw(name), **change))


def test_a_washer_takes_its_thickness_off_a_screws_reach():
    bolt = _screw("stack/bolt_0")
    assert bolt.washer and bolt.reach == pytest.approx(bolt.length - 0.5)
    assert bolt.at[2] + bolt.reach == pytest.approx(28.0)  # 3 mm into the standoff, 1 mm short of the deck's screw
    assert HW.body(bolt).bounding_box().max.Z == pytest.approx(28.0)
    assert replace(bolt, washer=False).reach == bolt.length


def test_a_screw_whose_way_in_is_covered_is_caught():
    screw = _screw("camera/base_0")
    assert screw.covered_by == ("hull",)
    assert "driver" in _kinds(replace(screw, covered_by=()))


def test_the_stack_and_the_motors_are_in_reach_with_everything_fitted():
    for s in FS.screws():
        if s.name.startswith(("stack/bolt", "motor/", "hull/")):
            assert not s.covered_by


def test_a_solid_boot_keeps_the_motors_screws_out_of_reach():
    q = "front_right"
    solid = GEO.cyl(*P.MOTORS[q], P.Z_GROUND, P.Z_BOX, 34.0)
    assert "driver" in _kinds(_screw(f"motor/{q}_0"), {**FS.world(), f"boot:{q}": solid})


def test_a_cover_without_its_hooks_comes_off_upward():
    q = "front_right"
    cover = next(c for c in FS.captures() if c.name == f"cover {q}")
    assert not _loose(cover)
    [free] = _loose(cover, **{f"cover:{q}": K.cover(hooked=False)})
    assert free.startswith("+third")


def test_a_boot_without_its_rim_falls_off():
    q = "front_right"
    boot = next(c for c in FS.captures() if c.name == f"boot {q}")
    assert not _loose(boot)
    [free] = _loose(boot, **{f"boot:{q}": K.boot(rim=0.0)})
    assert free.startswith("-third")


def test_a_cover_lifts_straight_off_its_arm_once_the_hooks_let_go():
    """The seam with the body's root is upright: nothing of the top shell or the hull is over or under the cover."""
    plain = K.cover(hooked=False)
    for lift in (2.0, 8.0, 24.0):
        up = plain.translate((0, 0, lift))
        for name in ("shell_top", "hull", "upper_skin", "wires_front_right"):
            assert overlap(up, FS.world()[name]) < 1e-2, (name, lift)


def test_a_grommet_without_its_lip_falls_out():
    grommet = next(c for c in FS.captures() if c.parts == ("lead_grommet",))
    assert not _loose(grommet)
    plain = FS.world()["lead_grommet"] & GEO.box(-60, -90, P.Z_DECK, 60, 90, 60)
    assert _loose(grommet, lead_grommet=plain)


def test_a_deck_without_its_tail_slot_traps_the_battery_lead():
    slot = GEO.prism(GEO.lead_slot(0.0), P.Z_DECK, P.Z_FLAT)
    rows = FS.access_rows({**FS.world(), "deck": FS.world()["deck"] + slot})
    assert [r[1] for r in rows] == [False, True]


def test_a_shell_without_its_window_keeps_the_usb_plug_out():
    rows = FS.access_rows({**FS.world(), "shell_top": S.shell_top() + S.usb_prism(1, 0.0, -P.T_SHELL, 0.0)})
    assert [r[1] for r in rows] == [True, False]


def test_the_boards_are_clamped_and_the_bolts_do_not_lean_on_the_deck():
    """Under each board corner sits a nut or a washer wider than the board's hole, the boards overlap nothing on
    the bolt, and every face from the bolts' washers to the deck touches the next one."""
    gear = G.build()
    esc, fc = gear["esc"][0], gear["fc"][0]
    assert P.LOCK_NUT[0] > P.BOARD_HOLE
    assert P.STANDOFF_AF > P.BOARD_HOLE
    for i in range(4):
        for name in (f"standoff_{i}", f"stack_nut_{i}", f"stack_washer_{i}", f"stack_shim_{i}"):
            assert overlap(GEO.parts()[name], esc) < 1e-3
            assert overlap(GEO.parts()[name], fc) < 1e-3
    assert FS.stack_rows(FS.world())[0][1]


@pytest.mark.parametrize(("board", "short"), [("esc", 0.5), ("fc", 0.5), ("fc", 0.1), ("fc", -0.5)])
def test_a_board_of_another_height_opens_the_stack(board, short):
    """Half a millimetre less (or more) at the holes than the shims were picked for, and the check says where."""
    size, z, hole = {"esc": (G.ESC, G.ESC_Z, P.ESC_HOLE), "fc": (G.FC, G.FC_Z, P.FC_HOLE)}[board]
    [(_name, ok, detail)] = FS.stack_rows({**FS.world(), board: G.stacked(size, z, hole - short)})
    assert not ok
    assert detail.count(f"{board} / stack_") == 4 and f"{short:+.2f} mm" in detail


def test_a_short_spacer_opens_the_box():
    short = GEO.cyl(*P.STANDOFFS[0], P.Z_WEB, P.Z_UPPER - 0.2, 6.0) - GEO.cyl(
        *P.STANDOFFS[0], P.Z_WEB - 1, P.Z_UPPER, P.D_M3
    )
    [(_name, ok, detail)] = FS.stack_rows({**FS.world(), "spacer_0": short})
    assert not ok and "spacer_0 / upper_skin: +0.20 mm" in detail


def test_a_pack_that_is_too_long_or_too_low_is_caught(monkeypatch):
    assert all(r[1] for r in FS.pack_rows(FS.world()))
    [(_name, ok, detail)] = FS.pack_rows(FS.world(), {"long": (35.0, 110.0, 35.0)})
    assert not ok and "xt60" in detail
    # the packs ride above the props: at the props' own height a wide one is in all four discs
    monkeypatch.setattr(G, "battery", lambda size: GEO.box(-60, -36, P.PROP_Z[0], 60, 36, P.PROP_Z[0] + 5))
    [(_name, ok, detail)] = FS.pack_rows(FS.world(), {"low": (120.0, 72.0, 5.0)})
    assert not ok and all(f"disc_{q}" in detail for q in P.QUADS)
