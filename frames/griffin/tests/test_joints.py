"""The joint checks of hardware.py on a small bench of plates: the good joint passes, and every check catches
the fault it is there for. Nothing here depends on one frame's shape."""

from dataclasses import replace
from math import cos, radians, sin

import pytest
from build123d import Axis

from griffin import shapes as SH
from griffin.hardware import (
    CLOSED,
    KEYS,
    LOCKS,
    SIZES,
    Capture,
    Post,
    Screw,
    check_capture,
    check_clashes,
    check_joint,
    check_post,
    check_rattle,
    check_screw,
    fixings,
    gap_in_grip,
    hardware_list,
    hexagon,
    load_paths,
    mass,
    material_of,
    overlap,
    post_body,
    post_mass,
    tilt,
)

UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
A, B, C, D = (0.0, 0.0), (20.0, 0.0), (-20.0, 0.0), (0.0, 20.0)  # inner arm bolt, M4, stack bolt, pod screw
MATERIALS = {
    "floor": "carbon",
    "arm": "carbon",
    "clamp": "carbon",
    "deck": "carbon",
    "post": "aluminium",
    "tray": "PETG/ASA",
    "shroud": "PETG/ASA",
    "canopy": "PETG/ASA",
    "pod": "PETG/ASA",
    "boot": "TPU 95A",
    "motor": "bought",
}


def plate(z0, z1, holes, half=(32.0, 30.0)):
    out = SH.box(-half[0], -half[1], z0, half[0], half[1], z1)
    for (x, y), d in holes:
        out = out - SH.cyl(x, y, z0 - 1, z1 + 1, d)
    return out


def ring(xy, z0, z1, d, flats):
    return SH.cyl(*xy, z0, z1, d) - hexagon((*xy, z0), UP, -1.0, z1 - z0 + 1.0, flats)


POST = Post("post", "M3", (*A, 13.0), UP, 25.0)


def bench() -> dict:
    grip = [(A, 3.2), (B, 4.2), (C, 3.2)]
    pod = SH.box(-6, 14, 2.5, 6, 26, 13) - SH.cyl(*D, 2, 11.5, 4.0)
    return {
        "floor": plate(0.0, 2.5, [*grip, (D, 3.2)]),
        "arm": plate(2.5, 10.5, grip, (32.0, 10.0)),
        "clamp": plate(10.5, 13.0, grip, (32.0, 10.0)),
        "deck": plate(38.0, 40.5, [(A, 3.2), (C, 8.0)], (30.0, 10.0)) - SH.box(8, -11, 37, 40, 11, 42),
        "post": post_body(POST),
        "tray": ring(A, 13.0, 19.0, 9.4, 5.7) + ring(C, 13.0, 17.0, 8.4, 5.7) + SH.box(-16.5, -1, 13, -4, 1, 14.4),
        "shroud": ring(B, 13.0, 18.6, 12.0, 7.3),
        "esc": SH.cyl(*C, 17.0, 24.0, 8.0) - SH.cyl(*C, 16.0, 25.0, 3.4),
        "fc": SH.cyl(*C, 24.0, 31.0, 8.0) - SH.cyl(*C, 23.0, 32.0, 3.4),
        "pod": pod,
    }


SANDWICH = ("floor", "arm", "clamp")
SCREWS = {
    "arm_in": Screw("arm_in", "M3", "button", 20.0, (*A, 0.0), UP, 13.0, SANDWICH, "post", "tapped", lock="patch"),
    "arm_out": Screw("arm_out", "M4", "button", 20.0, (*B, 0.0), UP, 13.0, SANDWICH, "nut", "nut", lock="nyloc"),
    "stack": Screw(
        "stack", "M3", "button", 40.0, (*C, 0.0), UP, 13.0, SANDWICH, "nut", "nut",
        lock="nyloc", second_nut=31.0, carries=("esc", "fc"),
    ),
    "deck": Screw("deck", "M3", "button", 8.0, (*A, 40.5), DOWN, 2.5, ("deck",), "post", "tapped", lock="patch"),
    "pod": Screw(
        "pod", "M3", "button", 8.0, (*D, 0.0), UP, 2.5, ("floor",), "pod", "insert", insert="5.7", lock="patch"
    ),
}  # fmt: skip


@pytest.fixture(scope="module")
def world():
    return bench()


def kinds(s, world) -> set:
    return {k for k, _ in check_joint(s, world, MATERIALS)}


@pytest.mark.parametrize("name", SCREWS)
def test_the_good_joints_pass_every_check(name, world):
    s = SCREWS[name]
    assert check_screw(s, world) == []
    assert check_joint(s, world, MATERIALS) == []
    assert (s.size, s.head) in KEYS


def test_the_sizes_are_the_ones_the_carbon_is_cut_for():
    m4 = SIZES["M4"]
    assert m4.heads["button"][:2] == (7.6, 2.2) and m4.nut == (7.0, 5.0)
    assert m4.d < 4.2 < m4.clear
    assert SIZES["M3"].insert == (4.0, 4.0, 1.5) and SIZES["M3"].inserts["5.7"] == (4.0, 5.7, 1.5)
    assert SIZES["M3"].post == (5.5, 2.5)


def test_an_impossible_thread_bites(world):
    m4 = replace(SCREWS["arm_out"], into="tray", thread="insert")
    assert "no M4" in check_screw(m4, world)[0][1]
    assert "no M3 6.6" in check_screw(replace(SCREWS["pod"], insert="6.6"), world)[0][1]
    assert check_screw(replace(SCREWS["stack"], carries=()), world)[0][0] == "hole"
    assert "missing" in check_joint(replace(SCREWS["pod"], into="fin"), world, MATERIALS)[0][1]


def test_an_open_joint_bites(world):
    s = SCREWS["arm_in"]
    thin = {**world, "arm": world["arm"] - SH.box(-40, -40, 10.3, 40, 40, 11)}  # the arm is 0.2 mm short
    assert check_screw(s, thin) == []  # the older checks do not see it
    assert kinds(s, thin) == {"closed"}
    assert gap_in_grip(s, thin) == pytest.approx(0.2, abs=0.02)
    ok = {**world, "arm": world["arm"] - SH.box(-40, -40, 10.5 - CLOSED * 0.8, 40, 40, 11)}
    assert kinds(s, ok) == set()
    # the same for a boss that starts 0.35 mm above the plate its insert is pulled against
    high = {**world, "pod": world["pod"] - SH.box(-40, 0, 2.0, 40, 40, 2.85)}
    assert "closed" in kinds(SCREWS["pod"], high)
    # a gap that is declared as a span is not a fault
    assert "closed" not in kinds(replace(s, span=0.2), thin)


def test_plastic_in_the_grip_bites(world):
    s = SCREWS["deck"]
    tab = SH.box(-6, -6, 40.5, 6, 6, 42.3) - SH.cyl(*A, 40, 43, 3.4)
    under = replace(s, at=(*A, 42.3), grip=4.3, length=10.0, clamps=("canopy", "deck"))
    assert check_screw(under, {**world, "canopy": tab}) == []  # a perfectly good hole, seat and thread
    assert kinds(under, {**world, "canopy": tab}) == {"creep"}
    assert kinds(replace(under, clamps=("deck",)), {**world, "canopy": tab}) >= {"creep"}  # even undeclared
    assert "no material declared" in str(check_joint(under, {**world, "canopy": tab}, {"deck": "carbon"}))
    trim = replace(under, structural=False)  # a camera's own screws are not structural
    assert "creep" not in kinds(trim, {**world, "canopy": tab})


def test_an_insert_that_pulls_on_plastic_bites(world):
    wide = {**world, "floor": world["floor"] - SH.cyl(*D, -1, 3, 4.8)}  # the insert would pull through this hole
    assert "creep" in kinds(SCREWS["pod"], wide)


def test_a_missing_lock_bites(world):
    for name, s in SCREWS.items():
        assert kinds(replace(s, lock="none"), world) == {"lock"}, name
        assert kinds(replace(s, lock=""), world) == {"lock"}, name
    assert kinds(replace(SCREWS["deck"], lock="nyloc"), world) == {"lock"}  # there is no nut on it
    assert "threadlocker" not in LOCKS


def test_a_short_thread_bites(world):
    assert kinds(replace(SCREWS["deck"], length=6.0), world) == {"grip"}  # 3.5 mm
    assert kinds(replace(SCREWS["pod"], length=6.0), world) == {"grip"}


def test_a_nut_nobody_can_hold_bites(world):
    s = SCREWS["arm_out"]
    roof = SH.box(10, -10, 24, 30, 10, 26)
    bare = {n: p for n, p in world.items() if n != "shroud"}
    assert kinds(s, bare) == set()  # no pocket, but a socket comes straight at it
    assert kinds(s, {**bare, "canopy": roof}) == {"nut"}
    assert kinds(replace(s, covered_by=("canopy",)), {**bare, "canopy": roof}) == set()
    assert kinds(s, {**world, "canopy": roof}) == set()  # the shroud's pocket holds it
    loose = {**bare, "canopy": roof, "shroud": ring(B, 13.0, 18.6, 14.0, 8.2)}
    assert kinds(s, loose) == {"nut"}  # a pocket it can spin in
    tight = {**world, "shroud": ring(B, 13.0, 18.6, 12.0, 6.8)}
    assert "nut" in kinds(s, tight)  # and one it does not go into
    turned = {**world, "canopy": roof, "shroud": world["shroud"].rotate(Axis((*B, 0.0), UP), 30.0)}
    assert kinds(s, turned) == {"nut"} and kinds(replace(s, nut_turn=30.0), turned) == set()


def test_a_board_nut_under_the_deck_bites(world):
    s = SCREWS["stack"]
    closed_deck = {**world, "deck": world["deck"] + SH.cyl(*C, 38.0, 40.5, 8.0)}
    assert "nut" in kinds(s, closed_deck)
    assert "thread" in {k for k, _ in check_screw(replace(s, second_nut=30.0), world)}  # it would sit inside the FC
    assert "thread" in {k for k, _ in check_screw(replace(s, second_nut=32.0), world)}  # and here it holds nothing
    assert "length" in {k for k, _ in check_screw(replace(s, length=33.0), world)}


def test_a_post_that_is_not_held_bites(world):
    pair = [SCREWS["arm_in"], SCREWS["deck"]]
    assert check_post(POST, world, pair) == []
    no_tray = {n: p for n, p in world.items() if n != "tray"}
    assert check_post(POST, no_tray, pair) == ["nothing stops it turning"]
    short = replace(POST, length=24.8)
    assert any("second face" in t for t in check_post(short, {**world, "post": post_body(short)}, pair))
    assert any("meet inside" in t for t in check_post(POST, world, [replace(pair[0], length=32.0), pair[1]]))
    assert any("1 screws" in t for t in check_post(POST, world, pair[:1]))
    turned = replace(POST, turn=30.0)
    assert any("cuts into" in t for t in check_post(turned, world, pair))


def test_a_tilted_key_bites():
    def way(deg):
        return (cos(radians(deg)), 0.0, sin(radians(deg)))

    cheek = SH.box(-1.7, -10, -10, 0, 10, 10) - SH.box(-3, -10, -10, 1, -9.9, 10)
    s = Screw(
        "tilt", "M2", "socket", 6.0, (0.0, 0.0, 0.0), (-1.0, 0.0, 0.0), 1.7, ("canopy",), "motor", "device",
        lock="own", structural=False,
    )  # fmt: skip
    bore = SH.cyl(0, 0, -4, 4, 2.3).rotate(Axis.Y, 90)
    parts = {"canopy": cheek - bore, "motor": SH.box(-12, -8, -8, -1.7, 8, 8)}
    wall = SH.box(8, -20, -5, 10, 20, 30)
    port = SH.box(7, -3, 0, 11, 3, 6)
    assert "driver" in {k for k, _ in check_screw(s, {**parts, "shroud": wall - port})}  # straight on: no
    leaning = replace(s, approach=way(20.0))
    assert tilt(leaning) == pytest.approx(20.0)
    assert check_screw(leaning, {**parts, "shroud": wall - port}) == []
    assert {k for k, _ in check_screw(leaning, {**parts, "shroud": wall})} == {"driver"}  # the port is blocked
    steep = {k for k, _ in check_screw(replace(s, approach=way(30.0)), parts)}
    assert steep == {"driver"}  # more than a ball end can take, with nothing in the way


def sleeve(gap: float):
    """A sleeve on a square peg with shoulders at both ends, `gap` mm of air all round."""
    peg = SH.box(-5, -5, 0, 5, 5, 20) + SH.box(-8, -8, -4, 8, 8, 0) + SH.box(-8, -8, 20, 8, 8, 24)
    sock = SH.box(-8, -8, gap, 8, 8, 20 - gap) - SH.box(-5 - gap, -5 - gap, -1, 5 + gap, 5 + gap, 21)
    return {"arm": peg, "boot": sock}


def test_a_rattle_bites():
    c = Capture("boot", ("boot",), ("arm",))
    assert check_rattle(c, sleeve(0.1), [], MATERIALS) == []
    assert check_capture(c, sleeve(0.4), []) == []  # trapped, says the older check
    assert len(check_rattle(c, sleeve(0.4), [], MATERIALS)) == 6  # but it shakes in every direction
    assert len(check_rattle(c, sleeve(0.6), [], MATERIALS)) == 6


def test_a_kernel_error_is_not_taken_for_no_overlap():
    """A boolean that fails must fail the check that asked for it, not pass it."""

    class Broken:
        def bounding_box(self):
            return SH.box(0, 0, 0, 1, 1, 1).bounding_box()

        def __deepcopy__(self, _memo):
            return self

        def __and__(self, _other):
            raise RuntimeError("the kernel gave up")

    with pytest.raises(RuntimeError):
        overlap(Broken(), SH.box(0, 0, 0, 1, 1, 1))


def test_a_squeeze_that_is_only_declared_bites():
    c = Capture("boot", ("boot",), ("arm",), squeeze=("boot",))
    assert any("presses on nothing" in t for t in check_rattle(c, sleeve(0.4), [], MATERIALS))
    pressed = sleeve(0.4)
    pressed["boot"] = pressed["boot"] + SH.box(4.9, -2, 5, 6, 2, 15)  # a rib that is really squeezed
    assert check_rattle(c, pressed, [], MATERIALS) == []
    assert check_rattle(c, pressed, [], {**MATERIALS, "boot": "PETG/ASA"})  # hard plastic cannot be squeezed


def test_crossing_fasteners_bite():
    screws = list(SCREWS.values())
    assert check_clashes(screws, [POST]) == {}
    cross = Screw("cross", "M3", "button", 20.0, (-10.0, 0.0, 6.0), (1.0, 0.0, 0.0), 12.0, ("arm",), "nut", "nut")
    assert ("arm_in", "cross") in check_clashes([*screws, cross], [POST])
    near = replace(SCREWS["pod"], name="near", at=(4.4, 20.0, 0.0))  # the shanks clear, the inserts do not
    assert ("pod", "near") in check_clashes([*screws, near], [POST])


def test_the_shopping_list_has_both_nuts_the_long_insert_and_the_posts():
    rows = {r["item"]: r for r in hardware_list(list(SCREWS.values()), [], [POST])}
    assert rows["M3 nyloc nut"]["qty"] == 2 and rows["M4 nyloc nut"]["qty"] == 1
    assert rows["M3 heat-set insert, 5.7 mm long (4 mm bore)"]["qty"] == 1
    assert rows["M3 x 25 hex post, female-female, 5.5 mm flats, aluminium"]["qty"] == 1
    total = sum(mass(s) for s in SCREWS.values()) + post_mass(POST)
    assert sum(r["mass_g"] for r in rows.values()) == pytest.approx(total, abs=0.05 * len(rows))


def test_the_second_nut_holds_the_boards(world):
    screws = list(SCREWS.values())
    paths = load_paths(["floor"], screws, [], [], world)
    assert paths["esc"][-1][0] == paths["fc"][-1][0] == "stack"
    assert fixings("esc", screws, [], []) == 1
    bare = replace(SCREWS["stack"], second_nut=0.0, carries=())
    assert "esc" not in load_paths(["floor"], [bare], [], [], world)


def test_materials_go_by_the_longest_name():
    m = {"arm_": "carbon", "arm_fairing": "PETG/ASA"}
    assert material_of("arm_front_right", m) == "carbon"
    assert material_of("arm_fairing:front_right", m) == "PETG/ASA"
    assert material_of("esc", m) is None
