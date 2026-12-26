"""The whole aircraft: canopy, lid, front stop, trays, tail pod and everything they carry. What aircraft.py
promises holds, and every check fails on the fault it is there for."""

import inspect
from dataclasses import replace
from math import cos, radians, sin

import numpy as np
import pytest
from build123d import Box, Pos, Rot

from hawk import aircraft as X
from hawk import arm_module as M
from hawk import bay as B
from hawk import body as BODY
from hawk import carbon as C
from hawk import gear as G
from hawk import layout as L
from hawk import params as P
from hawk import printcheck as PC
from hawk import shapes as SH
from hawk import tail as TAIL
from hawk.hardware import overlap
from hawk.service import LOOK_PIXEL, SCREW, _triangles, depth_map, rows


def bad(found) -> set[str]:
    return {name for name, ok, _detail in found if not ok}


def details(found) -> str:
    return "; ".join(f"{name}: {text}" for name, ok, text in found if not ok)


def only(solids: dict, *names) -> dict:
    return {n: p for n, p in solids.items() if n.startswith(names)}


def capture(name):
    return next(c for c in X.captures() if c.name == name)


def run(solids, name, screws=None, pack="standard"):
    bench = X.Bench(solids, screws or X.screws(), X.bonds(), aside=X.ASIDE)
    return rows([bench.run(t) for t in X.tasks(pack) if t.name == name])


@pytest.fixture(scope="module")
def world():
    return X.world()


# ---- what it promises ---------------------------------------------------------------------------------------------
def test_every_check_of_the_whole_aircraft_passes(report, world):
    rows = report["the whole aircraft"]
    assert not bad(rows), details(rows)
    names = [name for name, _ok, _detail in rows]
    assert len(set(names)) == len(names)
    assert not [n for n, p in world.items() if not p.is_valid]  # and the checks leave the parts as they were


def test_every_job_has_its_limit():
    assert {t.name for t in X.tasks()} == set(X.LIMITS)
    # the frame before this one took: USB 8 screws, stack 12, VTX 8, skin 8, a motor 15, an arm 20
    assert (X.LIMITS["usb"], X.LIMITS["lid"], X.LIMITS["vtx"], X.LIMITS["skin"]) == (0, 4, 2, 4)
    assert (M.LIMITS["motor"], M.LIMITS["arm"]) == (4, 2)


def test_the_shim_comes_off_with_the_pack():
    found = run(X.world("short"), "battery", pack="short")
    assert not bad(found), details(found)


# ---- the design ---------------------------------------------------------------------------------------------------
def test_the_frame_has_the_screws_the_shopping_list_says():
    fitted = [s for s in X.screws() if not s.alt]
    assert len({s.name for s in fitted}) == len(fitted) == 38
    count = lambda what: sum(s.name.startswith(what) for s in fitted)  # noqa: E731
    assert (count("stack/"), count("deck/"), count("pod/"), count("nose/"), count("camera/")) == (4, 4, 2, 2, 2)


def test_the_stack_bolts_end_below_the_straps():
    tip = max(X.body(s).bounding_box().max.Z for s in X.screws() if s.name.startswith("stack/"))
    straps = min(p.bounding_box().min.Z for p in G.straps("standard").values())
    assert tip <= L.STACK_BOLT + 1e-6 < straps


def test_a_stack_bolt_without_thread_past_its_nut_bites(world):
    """Boards and grommets are never as thick as drawn: half a millimetre more must still leave the nut its thread."""
    s = next(s for s in X.screws() if s.name == "stack/front_right")
    near = only(world, "floor", "core", "clamp", "esc", "fc", "tray")
    lengths = lambda screw: [t for k, t in X.check_screw(screw, near) if k == "length"]  # noqa: E731
    assert not lengths(s)
    assert lengths(replace(s, length=34.0))  # flush with the nut


def test_the_stops_lengths_suit_the_packs():
    for pack, at in X.STOPS.items():
        room = B.stop_length(*at) - (B.SHIM if pack in X.SHIMMED else 0.0)
        assert 0.0 <= room - G.PACKS[pack].length <= 1.0, (pack, room)


def test_the_shared_modules_know_no_frame():
    for module in (B, X, PC):
        source = inspect.getsource(module)
        assert "hawk" not in source.lower()


# ---- the checks bite ----------------------------------------------------------------------------------------------
def test_a_part_in_the_way_bites(world):
    solids = only(world, "canopy", "saddle", "deck", "tail_pod", "vtx_tray") | {"tray": Pos(0, 0, 41) * Box(20, 20, 4)}
    assert "nothing in the body runs into anything" in bad(X.clash_rows(solids))


def test_a_soft_part_that_presses_on_nothing_bites(world):
    solids = only(world, "canopy", "saddle", "tail_pod", "vtx_tray")
    assert not bad(X.clash_rows(solids))
    solids["vtx_tray"] = solids["vtx_tray"].translate((0.0, 0.0, -0.3))
    assert "the soft parts press where they should" in bad(X.clash_rows(solids))


def test_two_prints_too_close_bite(world):
    solids = only(world, "canopy", "tail_pod")
    assert X.gap_row(solids)[1]
    solids["tail_pod"] = solids["tail_pod"].translate((0.0, 0.0, -0.05))  # its cheeks come down on the canopy
    assert not X.gap_row(solids)[1]


def test_a_rib_on_the_carbon_bites(world, monkeypatch):
    """The canopy's crush ribs stop FIT short of the arms: drawn without that room they stood on their edges."""
    solids = only(world, "canopy", "floor", "clamp", "arm_")
    assert X.gap_row(solids)[1], X.gap_row(solids)
    side = C.W_CLAMP / 2
    rib = M.turned(SH.box(57.0, side, 4.0, 59.0, side + 1.0, 9.0), "front_right")
    solids["canopy"] = solids["canopy"] + rib
    _name, ok, text = X.gap_row(solids)
    assert not ok and "canopy to arm_front_right" in text


def test_a_slit_beside_an_arms_root_bites(world):
    """What the canopy had when its roots started at the flank: a gap a few tenths wide from the USB window's height up
    to the roof."""
    assert X.skin_row(world)[1], X.skin_row(world)
    slit = M.turned(SH.box(30.0, -15.4, 32.0, 44.0, -14.8, 41.0), "front_right")
    _name, ok, text = X.skin_row({**world, "canopy": world["canopy"] - slit})
    assert not ok, text


def test_a_seam_without_its_tongue_bites(world):
    """Between the canopy's root and the shroud nothing but the tongue closes the view."""
    tongue = M.turned(SH.box(M.U_SEAM + 0.05, -30.0, -2.0, M.U_SEAM + 8.0, 30.0, 60.0), "front_right")
    _name, ok, text = X.skin_row({**world, "canopy": world["canopy"] - tongue})
    assert not ok and "from (0, 0, 1)" in text, text


def test_a_seam_open_over_the_nut_alone_bites(world):
    """What the tongue used to leave open: the middle 13 mm, where the shroud carries the bolt's nut."""
    middle = M.turned(
        SH.box(M.U_SEAM + 0.05, -M.TONGUE_GAP, -2.0, M.U_SEAM + M.SEAM, M.TONGUE_GAP, 60.0), "front_right"
    )
    _name, ok, text = X.skin_row({**world, "canopy": world["canopy"] - middle})
    assert not ok and "from (0, 0, 1)" in text, text


def test_a_tail_wall_open_beside_the_antennas_nut_bites(world, monkeypatch):
    """The nut's seat and the flange's room both cut through the raked wall. Without the boss that runs on over the
    flange, one looks past the nut into the GPS's bay from above."""
    monkeypatch.setattr(TAIL, "SMA_OVER", 0.0)
    pod = TAIL.pod.__wrapped__()
    monkeypatch.undo()
    _name, ok, text = X.skin_row({**world, "tail_pod": pod})
    assert not ok and "from (0, -1, " in text, text


def test_a_hole_in_the_raked_tail_bites(world):
    """Between the outlets and the antenna's nut, beside both."""
    hole = G.along((8.4, TAIL.tail_y(27.0), 27.0), (0.0, -1.0, 0.0), -6.0, 6.0, 3.0)
    _name, ok, text = X.skin_row({**world, "tail_pod": world["tail_pod"] - hole})
    assert not ok and "from (0, -1, " in text, text


def test_a_hole_that_the_pod_does_not_declare_bites(world):
    hole = SH.box(-2.0, -110.0, 28.0, 2.0, -88.0, 30.0).translate((14.0, 0.0, 0.0))
    _name, ok, text = X.skin_row({**world, "tail_pod": world["tail_pod"] - hole})
    assert not ok and "from (0, -1, 0)" in text, text


def test_the_packs_stop_does_not_show_behind_the_camera(world):
    """Its barbs hold on under the roof, right behind and beside the camera's window: the screen and the skin on the
    cheeks hide them, and each of the two is needed."""
    under = L.Z_ROOF - BODY.ROOF
    stop = world["front_stop"] & SH.box(-60.0, 0.0, 0.0, 60.0, 60.0, under - 0.05)
    assert stop.volume > 10.0
    y, thick, low = BODY.SCREEN
    front = L.STOP_Y[1]
    canopies = {
        "ours": world["canopy"],
        "no screen": world["canopy"] - SH.box(-11.0, y - 0.5, low - 1.0, 11.0, y + thick + 0.5, under),
        "open cheeks": world["canopy"] - SH.box(-25.0, front - 5.0, under - 3.0, 25.0, front + 5.0, under),
    }
    seen = {name: 0.0 for name in canopies}
    for tilt in G.TILT:
        for d in ((0, 1, 0), (0, 1, -0.2), (0, 1, -0.5), (0.3, 1, 0), (0.6, 1, 0), (1, 1, 0), (0.3, 1, -0.3)):
            n = np.array(d, float) / np.linalg.norm(d)
            near = lambda part: depth_map(_triangles(part), n, (-90.0, -90.0, 900, 900))  # noqa: B023, E731
            behind, cam = near(stop), near(G.camera(tilt))
            for name, canopy in canopies.items():
                seen[name] += float((behind > np.maximum(near(canopy), cam)).sum()) * LOOK_PIXEL**2
    assert seen["ours"] == 0.0 and min(seen["no screen"], seen["open cheeks"]) > 1.0, seen


def test_the_canopy_comes_off_only_after_the_shrouds_over_its_tongues(world):
    task = next(t for t in X.tasks() if t.name == "skin")
    hasty = replace(task, steps=tuple(s for s in task.steps if s.what != "shroud pulled up"))
    assert len(hasty.steps) == len(task.steps) - 4
    text = X.service_rows([X.bench(world).run(hasty)])[0]
    assert not text[1] and "canopy runs into shroud_" in text[2]


def test_a_narrow_pocket_round_the_antennas_nut_bites(world):
    name = X.hand_rows(only(world, "tail_pod", "gps"))[1][0]
    assert "video antenna's nut" in name
    assert not bad(X.hand_rows(only(world, "tail_pod", "gps")))
    d, s1 = P.sma_dir(), L.SMA_WALL[1]
    ring = G.along(L.SMA_SEAT, d, s1, s1 + 5.0, TAIL.SMA_FACE) - G.along(L.SMA_SEAT, d, s1, s1 + 5.0, 10.2)
    tight = {"tail_pod": world["tail_pod"] + ring}
    assert bad(X.hand_rows(tight)) == {name}


def test_the_props_share_of_the_picture_is_measured_and_bites(monkeypatch):
    seen = X.props_seen()
    assert X.props_row()[1] and seen[20.0] > 5.0 and seen[45.0] < seen[20.0]
    monkeypatch.setattr(X, "PROPS_SEEN_MAX", 10.0)
    assert not X.props_row()[1]


def test_the_front_slots_are_closed_until_a_long_pack_needs_them(world):
    stop = X.world("long")["front_stop"]
    assert overlap(stop, X.world("long")["canopy"]) < 1e-3 < overlap(stop, world["canopy"])


def test_a_canopy_without_its_ribs_rattles(world):
    c = capture("canopy's rear edge")
    solids = only(world, "canopy", *c.by)
    assert X.check_rattle(c, solids, [], X.MATERIALS) == []
    solids["canopy"] = solids["canopy"] - _ear_ribs()
    assert X.check_rattle(c, solids, [], X.MATERIALS)


def _ear_ribs():
    """The room between the plates' edges and the canopy's lining, where the crush ribs are."""
    room = None
    side = BODY._root_side(0.0) - M.ROOT_SKIN
    edge = BODY.C.half_width(0.0) - L.WALL
    for q in P.QUADS:
        for s in (1, -1):
            a, b = sorted((s * (side - L.GAP - 0.4), s * (side - 0.02)))
            cut = M.turned(SH.box(52.0, a, -1.0, 68.0, b, L.Z_FLOOR), q)
            room = cut if room is None else room + cut
    for s in (1, -1):
        a, b = sorted((s * (edge - L.GAP), s * (edge - 0.02)))
        room = room + SH.box(a, -13.0, -1.0, b, 13.0, 4.0)
    return room


def test_a_loose_front_stop_rattles(world, monkeypatch):
    c = capture("front stop")
    solids = only(world, "canopy", "front_stop")
    assert X.check_rattle(c, solids, [], X.MATERIALS) == []
    B.stop_part.cache_clear()
    monkeypatch.setattr(B, "BLADE", (9.4, 1.4))
    solids["front_stop"] = B.stop()
    monkeypatch.undo()
    B.stop_part.cache_clear()
    assert X.check_rattle(c, solids, [], X.MATERIALS)


def test_a_tie_that_misses_the_trays_web_bites(world):
    c = capture("capacitor")
    solids = only(world, "capacitor", "tie_capacitor", "tray", "clamp")
    assert X.check_capture(c, solids, []) == []
    x, y, _z = L.CAP_POS
    solids["tray"] = solids["tray"] - SH.box(x - 1.65, y - 9, 0, x + 1.65, y + 9, 30)
    assert X.check_capture(c, solids, [])


def test_an_undeclared_part_has_no_way_to_the_carbon(world):
    joints = (X.screws(), tuple(c for c in X.captures() if c.name != "capacitor"), X.bonds())
    lost, _slack = X.load_rows(world, joints)
    assert not lost[1] and "capacitor" in lost[2]


def test_gear_on_one_fixing_bites(world):
    joints = (tuple(s for s in X.screws() if s.name != "nose/left"), X.captures(), X.bonds())
    assert X.load_rows(world, joints)[0][1]
    alone = tuple(s for s in X.screws() if not s.name.startswith("camera/right"))
    lost, slack = X.load_rows(world, (alone, X.captures(), X.bonds()))
    assert lost[1] and not slack[1] and "camera" in slack[2]


def test_gear_in_other_gear_in_a_prop_or_in_the_cameras_way_bites(world):
    names = [name for name, _ok, _detail in X.gear_rows(world)]
    solids = only(world, "canopy", "battery", "gps", "motor_front")
    assert not bad(X.gear_rows(solids))
    x, y = L.MOTORS["front_right"]
    solids["gps"] = Pos(x, y - 60.0, G.prop_plane()) * Box(10, 10, 4)
    assert bad(X.gear_rows(solids)) == {names[1]}
    solids["gps"] = Pos(*L.CAM_PIVOT) * Box(5, 5, 5)
    assert bad(X.gear_rows(solids)) == {names[0]}
    del solids["gps"]
    a, out, up = radians(G.TILT[1]), 15.0, 4.0  # a rib that only the steepest tilts reach
    _x, y, z = L.CAM_PIVOT
    solids["tray"] = Pos(0.0, y + out * cos(a) - up * sin(a), z + out * sin(a) + up * cos(a)) * Box(2, 1, 1)
    assert overlap(solids["tray"], G.camera(G.TILT[0])) == 0.0
    assert bad(X.gear_rows(solids)) == {names[2]}


def test_a_hole_nobody_uses_and_a_screw_without_a_hole_bite():
    assert X.hole_row()[1]
    without = [s for s in X.screws() if s.name != "nose/left"]
    _name, ok, text = X.hole_row(without)
    assert not ok and "floor has one" in text
    nose = next(s for s in X.screws() if s.name == "nose/left")
    moved = [*without, replace(nose, at=(nose.at[0] + 0.3, nose.at[1], nose.at[2]))]
    _name, ok, text = X.hole_row(moved)
    assert not ok and "nose/left finds none" in text


def test_a_print_that_no_job_takes_off_bites(world, monkeypatch):
    jobs = [t for t in X.tasks() if t.name in ("battery", "usb")]
    monkeypatch.setattr(X, "tasks", lambda pack="standard": jobs)
    name, ok, text = X.service_check(world)[-1]
    assert not ok and "canopy" in text, name


def test_a_glued_face_that_is_too_small_bites(world):
    b = next(b for b in X.bonds() if b.name == "saddle")
    assert X.check_bond(b, world)[0]
    assert not X.check_bond(replace(b, area_min=5000.0), world)[0]
    assert not X.check_bond(b, {**world, "saddle": world["saddle"].translate((0, 0, 0.5))})[0]


def test_a_canopy_screwed_down_twice_bites(world):
    extra = replace(next(s for s in X.screws() if s.name == "nose/left"), name="nose/third")
    assert "Skin off" in bad(run(world, "skin", screws=(*X.screws(), extra)))


def test_a_part_over_the_lid_bites(world):
    solids = {**world, "tray": Pos(0, 0, 60) * Box(60, 20, 2)}
    assert "Stack opened" in bad(run(solids, "lid"))


def test_a_blocked_port_bites(world):
    x, y, z = L.CAM_PIVOT
    plug = Pos(x + 25.0, y, z + 6.0) * Box(3.0, 10.0, 10.0)
    solids = only(world, "canopy", "camera") | {"tray": plug}
    _name, ok, text = X.hand_rows(solids)[0]
    assert not ok and "camera/right" in text


def test_a_bar_before_the_lens_bites():
    seen = {n: p for n, p in X.world().items() if n in ("canopy", "deck", "front_stop")}
    assert not bad(X.view_rows(X.check_fov(seen, L.CAM_PIVOT, X.FOV_REACH), 0.0))
    seen["bar"] = Pos(0.0, L.CAM_PIVOT[1] + 32.0, 30.0) * Box(40.0, 3.0, 3.0)
    assert bad(X.view_rows(X.check_fov(seen, L.CAM_PIVOT, X.FOV_REACH), 0.0))


def test_a_pack_before_the_gps_bites(world):
    near = world["battery"].translate((0.0, -12.0, 10.0))
    assert X.sky_hidden(world["gps"], world["battery"]) <= X.GPS_HIDDEN_MAX < X.sky_hidden(world["gps"], near)


def test_a_wide_arm_bites():
    assert X.prop_cover() <= X.PROP_COVER_MAX < X.prop_cover(lambda u: M.skin(u) + 4.0)


def test_a_pack_that_sits_wrong_bites(world, monkeypatch):
    moved = {**world, "battery": world["battery"].translate((0.0, -45.0, 0.0))}
    monkeypatch.setattr(X, "world", lambda pack="standard": moved)
    assert "balance within 10 mm with the standard pack" in bad(X.number_rows({"battery": moved["battery"]}))


def test_ten_grams_more_bite(monkeypatch):
    monkeypatch.setitem(M.RHO_PRINT, X.PETG, M.RHO_PRINT[X.PETG] * 1.25)
    assert f"the whole frame under {L.FRAME_LIMIT:g} g" in bad(X.number_rows({}))


# ---- layer by layer -----------------------------------------------------------------------------------------------
def test_the_layer_test_passes_a_slope_of_45_degrees():
    part = SH.prism(SH.rect(0, 0, 10, 10), 0, 4) + BODY._across(0, 10, [(0, 4), (10, 4), (16, 10), (0, 10)])
    found = PC.layers(part)
    assert found == {"floats": [], "bridges": [], "hanging": []}


def test_the_layer_test_bites_on_a_part_that_starts_in_mid_air():
    part = SH.box(0, 0, 0, 3, 10, 10) + SH.box(0, 0, 8, 12, 10, 10) + SH.box(9, 3, 4, 12, 6, 9)
    assert PC.layers(part)["floats"] and not PC.layer_row("x", part, X.PETG)[1]


def test_the_layer_test_bites_on_a_shelf_that_hangs_from_one_side():
    shelf = lambda reach: SH.box(0, 0, 0, 3, 10, 10) + SH.box(0, 0, 6, 3 + reach, 10, 10)  # noqa: E731
    assert PC.layer_row("x", shelf(1.0), X.PETG)[1]
    assert not PC.layer_row("x", shelf(2.0), X.PETG)[1]


def test_the_layer_test_measures_bridges():
    gate = lambda w: SH.box(0, 0, 0, w + 6, 5, 12) - SH.box(3, -1, -1, w + 3, 6, 9)  # noqa: E731
    assert PC.layer_row("x", gate(11.0), X.PETG)[1] and not PC.layer_row("x", gate(14.0), X.PETG)[1]
    assert PC.layer_row("x", gate(7.0), X.TPU)[1] and not PC.layer_row("x", gate(10.0), X.TPU)[1]
    assert PC.layers(gate(11.0))["bridges"][0][2] == pytest.approx(11.0, abs=0.6)


def test_the_thin_wall_share_is_the_share_of_the_surface():
    fin = SH.box(0, 0, 0, 20, 10, 5) + SH.box(9.6, 0, 5, 10.4, 10, 15)  # 0.8 mm thick
    share = 2 * 10 * 10 / sum(f.area for f in fin.faces())
    assert PC.thinnest(fin, 0.9) == pytest.approx(share, abs=0.02)
    assert PC.thinnest(fin, 0.7) == 0.0
    design = PC.Print("x", fin, X.PETG, 1, 5.0, 5.0, "flat")
    assert not PC.print_row(design)[1]  # far more than 6 % of it is thin


def test_a_pod_printed_upright_bites():
    pod = replace(next(p for p in X.prints() if p.name == "tail_pod"), turn=Rot())
    assert len(bad(PC.rows([pod]))) == 2


def test_the_print_row_bites_on_a_part_too_large_for_the_bed_and_on_two_solids():
    plate = PC.Print("x", SH.box(0, 0, 0, 230, 10, 5), X.PETG, 1, 5.0, 5.0, "flat")
    assert not PC.print_row(plate)[1]
    assert PC.print_row(replace(plate, solid=SH.box(0, 0, 0, 210, 10, 5)))[1]
    two = SH.box(0, 0, 0, 50, 10, 5) + SH.box(0, 20, 0, 50, 30, 5)
    assert not PC.print_row(replace(plate, solid=two))[1]


def test_screws_in_the_worlds_are_named_as_the_captures_name_them(world):
    assert {SCREW + s.name for s in X.screws() if not s.alt} <= set(X.fitted(world))
