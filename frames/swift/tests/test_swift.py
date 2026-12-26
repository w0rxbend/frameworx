"""Swift's invariants. The skin is slow to build, so the heavy checks share one session."""

from dataclasses import replace

import pytest

from swift import accessories as ACC
from swift import analysis as AN
from swift import fastening as FS
from swift import gear as G
from swift import geometry as GEO
from swift import hardware as HW
from swift import params as P
from swift import shell as S
from swift.checks import blocks, overlap, skin_inside


def test_wheelbase_is_the_smallest_round_size_whose_props_clear_the_body():
    rows = AN.wheelbase_study()
    ok = [r for r in rows if r.body_clearance > 0 and r.tip_gap >= P.TIP_GAP_MIN]
    assert min(ok, key=lambda r: r.wheelbase).wheelbase == P.WHEELBASE


def test_taper_is_as_strong_up_as_a_full_width_arm_and_lighter():
    rows = {r.name: r for r in AN.arm_study()}
    full = rows[f"uniform {P.W_CLAMP:g} mm"]
    swift = AN.chosen()
    assert swift.f_vertical == pytest.approx(full.f_vertical, rel=0.02)
    assert swift.mass < full.mass


def test_arm_width_follows_the_moment():
    assert P.arm_width(P.U_CLAMP) == P.W_CLAMP
    assert P.arm_width(P.U_MOTOR) == P.W_MIN
    ws = [P.arm_width(u) for u in range(0, int(P.U_MOTOR), 4)]
    assert all(a >= b for a, b in zip(ws, ws[1:], strict=False))


def test_shell_inner_profile_never_leans_in_faster_than_45_deg():
    for y in (-40.0, 0.0, 30.0):
        prof = S.TOP.outer(y)
        c = S.raw_ceiling(prof, P.T_SHELL, S.TOP.bridge_half)
        inner = S.inner_profile(prof, P.T_SHELL, c)[:-1]
        for (x0, z0), (x1, z1) in zip(inner, inner[1:], strict=False):
            assert x0 - x1 <= (z1 - z0) + 1e-6


def test_shells_part_on_the_plates_mid_plane():
    top, belly = S.shell_top().bounding_box(), S.shell_belly().bounding_box()
    assert top.min.Z == pytest.approx(P.Z_MID, abs=1e-3)
    assert belly.max.Z == pytest.approx(P.Z_MID, abs=1e-3)


def test_feet_and_belly_pad_share_one_plane_and_the_legs_stand_below():
    names = ("pod_foot", "belly_pad", "leg")
    lows = {a.name: a.part.bounding_box().min.Z for a in ACC.build_all() if a.name in names}
    assert lows["pod_foot"] == pytest.approx(P.Z_FOOT, abs=1e-3)
    assert lows["belly_pad"] == pytest.approx(P.Z_FOOT, abs=1e-3)
    assert lows["leg"] == pytest.approx(P.Z_LEG, abs=1e-3)
    assert P.Z_FOOT - P.Z_LEG >= 10.0


def test_the_top_shell_is_faceted_and_flat_topped():
    prof = S.facet_profile(30.0, 34.8)
    xs = [x for x, z in prof if z == pytest.approx(34.8)]
    assert max(xs) == pytest.approx(P.FACET_FLAT * 30.0)  # a flat top, 72 % of the half width
    assert S.flat_half(0.0) > 20.0


@pytest.fixture(scope="session")
def frame_rows():
    from swift.checks import frame_checks

    return frame_checks()


def test_every_skeleton_check_passes(frame_rows):
    assert not [r for r in frame_rows if not r[1]]


def test_every_printed_part_passes_and_nothing_clashes():
    from swift.checks import skin_checks

    bad = [(a.name, r[0], r[2]) for a in ACC.build_all() for r in ACC.check(a) if not r[1]]
    assert not bad, bad
    assert not ACC.clashes()
    assert not [r for r in skin_checks() if not r[1]]


def test_the_one_lollipop_clears_every_prop_disc():
    lolly = G.lollipop()
    assert len(lolly.solids()) == 1
    assert all(overlap(lolly, G.keepout(xy)) < 1e-3 for xy in P.MOTORS.values())


def test_every_joint_is_real():
    assert not [r for r in FS.fastening_checks() if not r[1]]


def _screw(name: str) -> HW.Screw:
    return next(s for s in FS.screws() if s.name == name)


def _kinds(screw, world=None) -> set:
    return {kind for kind, _text in HW.check_screw(screw, world or FS.world())}


@pytest.mark.parametrize(
    ("name", "change", "kind"),
    [
        ("stack/bolt_0", {"length": 22.0}, "length"),  # stops short of the standoff's thread
        ("stack/bolt_0", {"length": 35.0}, "thread"),  # runs out of the standoff, into the deck's own screw
        ("motor/front_right_19_0", {"length": 6.0}, "thread"),  # never reaches the motor
        ("cup/front_right_0", {"length": 4.0}, "length"),  # 1.8 mm of thread in the foot
        ("leg/rear_left_0", {"length": 5.0}, "length"),
        ("belly/0", {"at": (10.0, 20.0, P.BELLY_SEAT)}, "hole"),  # no hole, no seat there
        ("belly/0", {"length": 8.0}, "length"),  # stops inside its nut
    ],
)
def test_a_wrong_screw_is_caught(name, change, kind):
    assert not _kinds(_screw(name))
    assert kind in _kinds(replace(_screw(name), **change))


def test_a_screw_whose_way_in_is_covered_is_caught():
    assert "driver" in _kinds(replace(_screw("stack/bolt_0"), covered_by=()))  # the belly pad is over it


def _loose(capture: HW.Capture, **world) -> list:
    return HW.check_capture(capture, {**FS.world(), **world}, list(FS.screws()))


def test_one_sleeve_does_not_fit_all_four_arms():
    """A left arm needs the mirror image: the right arms' print cuts into the plate there."""
    prints = {a.name: a for a in ACC.build_all()}
    for kind in ("top", "bottom"):
        for hand in ("a", "b"):
            assert ACC.base.one_print(prints[f"sleeve_{kind}_{hand}"])[0]
        lone = replace(prints[f"sleeve_{kind}_a"], qty=4, moves=ACC.base.ARM_TURNS, places=())
        ok, detail = ACC.base.one_print(lone, others={})
        assert not ok
        assert f"sleeve_{kind}_a:front_left / plate" in detail and f"sleeve_{kind}_a:rear_right / plate" in detail
        assert "rear_left / plate" not in detail


def test_every_print_has_a_place_for_each_copy():
    short = replace(next(a for a in ACC.build_all() if a.name == "pod_top"), qty=5)
    assert ACC.base.one_print(short) == (False, "5 to print, 4 places to put them")
    for a in ACC.build_all():  # what the parts list says to print is what the assembled aircraft holds
        assert not a.in_assembly or a.qty == len(a.placed())


def test_a_sleeve_without_the_cups_wedge_or_the_foots_shelf_falls_off():
    for name, wedge in (("top sleeve front_right", "pod_top"), ("bottom sleeve front_right", "pod_foot")):
        sleeve = next(c for c in FS.captures() if c.name == name)
        assert not _loose(sleeve)
        assert _loose(replace(sleeve, by=tuple(b for b in sleeve.by if not b.startswith(wedge))))


def test_a_pad_and_a_grommet_without_their_lips_fall_out():
    pad = next(c for c in FS.captures() if c.parts == ("belly_pad",))
    plain = FS.world()["belly_pad"] & GEO.box(-60, -90, P.Z_FOOT - 1, 60, 90, P.Z_FOOT + P.T_SHELL)
    assert _loose(pad, belly_pad=plain)
    grommet = next(c for c in FS.captures() if c.parts == ("lead_grommet",))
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
    the bolt, and every face from the plate to the deck touches the next one."""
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


def test_a_pack_that_is_too_long_or_too_low_is_caught(monkeypatch):
    assert all(r[1] for r in FS.pack_rows(FS.world()))
    [(_name, ok, detail)] = FS.pack_rows(FS.world(), {"long": (35.0, 110.0, 35.0)})
    assert not ok and "xt60" in detail
    # the packs ride above the props: at the props' own height a wide one is in all four discs
    monkeypatch.setattr(G, "battery", lambda size: GEO.box(-60, -36, P.PROP_Z[0], 60, 36, P.PROP_Z[0] + 5))
    [(_name, ok, detail)] = FS.pack_rows(FS.world(), {"low": (120.0, 72.0, 5.0)})
    assert not ok and all(f"disc_{q}" in detail for q in P.QUADS)


def test_a_part_wholly_inside_another_is_believed_only_if_its_skin_is_there():
    """The kernel sometimes reports a part far away as swallowed whole; a real one must still count, even when its
    ends, and so all its corners, poke out."""
    box = GEO.box(-10, -10, 0, 10, 10, 20)
    pin, poking = GEO.cyl(0, 0, 5, 15, 4), GEO.cyl(0, 0, -0.05, 20.05, 4)
    assert overlap(box, pin) == pytest.approx(pin.volume, rel=1e-3)
    assert poking.volume * 0.99 < overlap(box, poking) < poking.volume
    assert skin_inside(pin, box) == 1.0
    assert skin_inside(GEO.cyl(30, 0, 5, 15, 4), box) == 0.0
    for i in range(4):  # the standoffs stand free in the top shell, whatever a single corner says
        assert overlap(S.shell_top(), GEO.parts()[f"standoff_{i}"]) < 1e-3


def test_blocks_add_up_to_the_whole_part():
    top = S.shell_top()
    probe = GEO.cyl(22.0, -10.0, 5.0, 40.0, 14.0)
    assert len(blocks(top)) > 10
    assert overlap(top, probe) == pytest.approx((top & probe).volume, rel=1e-3)
    assert sum(b.volume for b in blocks(top)) == pytest.approx(top.volume, rel=5e-3)


def test_both_packs_are_real_cells():
    """Every pack in the table holds its cells: a 21700 is 21.7 mm across (22 with its wrap) and 70 mm long."""
    w, length, h = G.PACKS["6S1P 21700 Li-ion, 3 x 2 cells"]
    assert w >= 3 * 21.7
    assert length >= 70.0
    assert h >= 2 * 21.7
    cell = 3.1416 / 4 * 21.7**2 * 70.0
    assert w * length * h > 6 * cell
    assert not any(w * length * h > 12 * cell for w, length, h in G.PACKS.values())  # no 6S2P claim


def test_the_arms_resonance_counts_what_the_arm_carries():
    c = AN.carried()
    assert c.tip > AN.TIP_GEAR + 10.0
    assert AN.resonance() < AN.chosen().freq
    assert "MISSES" in AN.tables() or AN.resonance() >= AN.F_TARGET


def test_the_arms_miss_is_an_open_defect_and_not_a_pass():
    from swift.checks import arm_mode, report_arm

    f, target = AN.resonance(), AN.F_TARGET
    assert f < target
    assert arm_mode()[0] == "OPEN"
    assert "missed" in arm_mode()[1]
    assert report_arm()
    assert arm_mode(accepted=None)[0] == "FAIL"  # a miss nobody wrote down
    assert arm_mode(f - 2.0)[0] == "FAIL"  # worse than what was accepted
    assert arm_mode(target)[0] == "FAIL"  # fixed, but still on record as open
    assert arm_mode(target, accepted=None)[0] == "MET"


def test_the_assembly_file_keeps_every_part_where_it_sits():
    from swift.export import together

    whole, parts = together(GEO.parts()).bounding_box(), [p.bounding_box() for p in GEO.parts().values()]
    assert whole.max.Z == pytest.approx(P.Z_FLAT)
    assert whole.min.X == pytest.approx(min(b.min.X for b in parts))
    assert [round(c.bounding_box().min.Z, 3) for c in together(GEO.parts()).children] == [
        round(b.min.Z, 3) for b in parts
    ]


def test_a_cracked_mesh_is_welded_shut_and_a_real_hole_is_not():
    from swift.export import closed, welded

    corners = [(0.0, 0.0, 0.0), (9.0, 0.0, 0.0), (0.0, 9.0, 0.0), (0.0, 0.0, 9.0), (0.0, 0.0, 9.001)]
    cracked = [[0, 2, 1], [0, 1, 3], [1, 2, 4], [0, 3, 2]]  # the third face misses its corner by a micron
    assert not closed(cracked)
    assert closed(welded(corners, cracked, 0.002)[1])
    assert not closed(welded(corners, cracked[:3], 0.002)[1])


def test_flat_triangles_and_shared_edges_are_mended():
    from swift.export import FLAT, _height, closed, mended, mesh_volume, parted, welded

    # a corner cube whose floor has a corner on its own edge: 0-4-1 is a triangle without area
    points = [(0.0, 0.0, 0.0), (8.0, 0.0, 0.0), (0.0, 8.0, 0.0), (0.0, 0.0, 8.0), (3.0, 0.0, 0.0)]
    tris = [[0, 2, 1], [0, 1, 4], [0, 4, 3], [4, 1, 3], [1, 2, 3], [0, 3, 2]]
    assert closed(tris)
    assert min(_height(*(points[p] for p in t))[0] for t in tris) <= FLAT
    out = mended(points, tris)
    assert closed(out)
    assert min(_height(*(points[p] for p in t))[0] for t in out) > 1.0
    assert mesh_volume(points, out) == pytest.approx(8**3 / 6)

    # two wedges that touch along one edge, 0-1: four triangles meet there
    points = [(0, 0, 0), (0, 0, 9), (5, -2, 4), (5, 2, 4), (-5, -2, 4), (-5, 2, 4)]
    wedge = [[0, 2, 1], [0, 3, 2], [1, 2, 3], [0, 1, 3]]
    other = [[0, 1, 4], [0, 4, 5], [1, 5, 4], [0, 5, 1]]
    assert closed(wedge) and closed(other)
    assert not closed(wedge + other)
    assert parted(points, wedge + other) == [list(t) for t in wedge + other]  # parting them would move the surface

    # three points in one row of cells: the second must be found by the third
    assert len(welded([(0.0, 0.0, 0.0), (0.9, 0.9, 0.0), (0.95, 0.95, 0.0)], [], 1.0)[0]) == 2


def test_the_top_shell_makes_small_sound_files(tmp_path):
    import struct

    from swift import shell as S
    from swift.export import FLAT, _height, _solid_files, closed, exact_volume, mesh_volume

    top = S.shell_top()
    _solid_files(top, tmp_path / "top", tmp_path / "top.3mf")
    assert (tmp_path / "top.step").stat().st_size < 25e6  # it was a hundred: every patch wrote out the whole surface
    data = (tmp_path / "top.stl").read_bytes()
    rows = [r[3:12] for r in struct.iter_unpack("<12fH", data[84:])]
    corners = [tuple(r[k : k + 3]) for r in rows for k in (0, 3, 6)]
    index = {p: i for i, p in enumerate(dict.fromkeys(corners))}
    points, triangles = list(index), [[index[p] for p in corners[k : k + 3]] for k in range(0, len(corners), 3)]
    assert len(rows) == struct.unpack_from("<I", data, 80)[0]
    assert closed(triangles)
    assert min(_height(*(points[p] for p in t))[0] for t in triangles) > FLAT
    assert mesh_volume(points, triangles) == pytest.approx(exact_volume(top), rel=0.01)
    assert top.volume == pytest.approx(exact_volume(top), rel=0.005)  # the masses are worked out from this one


def test_the_loft_drops_knots_and_keeps_its_shape(monkeypatch):
    from OCP.BRep import BRep_Tool

    from swift import shell as S

    def crest(solid):
        surfaces = [BRep_Tool.Surface_s(f.wrapped) for f in solid.faces()]
        return max((s for s in surfaces if hasattr(s, "NbUPoles")), key=lambda s: s.NbUPoles())

    lean = crest(S.TOP.solid())
    monkeypatch.setattr(S, "lofted", S.Solid.make_loft)
    full = crest(S.TOP.solid())
    assert lean.NbUPoles() < full.NbUPoles() / 4
    u0, u1, v0, v1 = full.Bounds()
    at = [(u0 + (u1 - u0) * i / 400, v0 + (v1 - v0) * j / 40) for i in range(401) for j in range(41)]
    assert max(full.Value(u, v).Distance(lean.Value(u, v)) for u, v in at) < 0.002


def test_the_patches_are_the_same_solid():
    from OCP.BRep import BRep_Tool

    from swift import shell as S
    from swift.export import exact_volume

    whole = S.TOP.solid()
    patched = S.patched(whole)
    assert patched.is_valid and len(patched.faces()) > 50
    assert exact_volume(patched) == pytest.approx(exact_volume(whole), rel=1e-4)

    def poles(solid):
        surfaces = [BRep_Tool.Surface_s(f.wrapped) for f in solid.faces()]
        return sum(s.NbUPoles() * s.NbVPoles() for s in surfaces if hasattr(s, "NbUPoles"))

    assert poles(patched) < 3 * poles(whole)  # each patch has only its own piece of the surface


def test_the_wall_check_measures_a_known_share():
    from build123d import Box, Pos

    from swift.printcheck import thinnest

    assert thinnest(Box(20, 20, 1.0), 0.9) < 0.002  # only a ray through a corner's rounding could read thin
    slab = Box(20, 20, 0.8)
    assert thinnest(slab, 0.9) == pytest.approx(800 / slab.area, abs=0.005)
    both = slab + Pos(0, 0, 20) * Box(20, 20, 10)  # the slab's two faces are thin, all the rest is not
    assert thinnest(both, 0.9) == pytest.approx(800 / both.area, abs=0.005)


def test_a_fold_goes_and_the_rest_stays():
    from swift.export import closed, unfolded

    solid = [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]]
    assert unfolded(solid) == solid
    folded = [*solid, [0, 1, 2], [1, 0, 2]]
    assert not closed(folded)
    left = unfolded(folded)
    assert closed(left)
    assert len(left) == 4
