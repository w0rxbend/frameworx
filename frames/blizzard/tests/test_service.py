"""The service engine and the camera's field of view: that they tell a job that can be done from one that cannot
(on a toy box with a lid). The frame's own jobs are in test_arm_module.py and test_aircraft.py."""

import inspect
from dataclasses import replace
from math import radians

import pytest
from build123d import Axis

from blizzard import hardware as H
from blizzard import service as V
from blizzard import shapes as SH
from blizzard.hardware import Bond, Screw, hexagon

UP, DOWN = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
OUT = ((0.0, 0.0, 40.0),)


def toy() -> tuple[dict, list]:
    """A tub with a board in it under a lid: the lid drops into the tub's rim and hangs on two screws, the board
    sits on one bolt with a nut."""
    tub = SH.box(-30, -20, 0, 30, 20, 22) - SH.box(-20, -17, 3, 20, 17, 23) - SH.cyl(0, 0, -1, 4, 3.4)
    lid = SH.box(-30, -20, 22, 30, 20, 25) + SH.box(-16, -14, 20, -10, 14, 22)
    for x in (-25, 25):
        tub, lid = tub - SH.cyl(x, 0, 14, 23, 2.5), lid - SH.cyl(x, 0, 21, 26, 3.4)
    board = SH.box(-9, -9, 3, 9, 9, 6) - SH.cyl(0, 0, 2, 7, 3.4)
    world = {"tub": tub, "lid": lid, "lid_seal": SH.box(-8, -14, 21, 8, 14, 22), "board": board}
    screws = [
        Screw(f"lid/{i}", "M3", "button", 8.0, (x, 0.0, 25.0), DOWN, 3.0, ("lid",), "tub", "tapped")
        for i, x in enumerate((-25.0, 25.0))
    ]
    screws.append(Screw("board/0", "M3", "button", 10.0, (0.0, 0.0, 0.0), UP, 6.0, ("tub", "board"), "nut", "nut"))
    return world, screws


LID = V.Step("lid off", undo=("lid/",), off=("lid",), path=OUT)
SEAL = V.Step("seal off", off=("lid_seal",), path=OUT)
BOARD = V.Step("board out", undo=("board/0",), off=("board",), path=OUT)


@pytest.fixture(scope="module")
def shop():
    return V.Bench(*toy())


def found(result) -> set:
    return {kind for _step, kind, _text in result.problems}


def run(shop, *steps, limit=None):
    return shop.run(V.Task("job", "A job", steps, limit))


def test_service_counts_a_job_that_can_be_done(shop):
    r = run(shop, LID, SEAL, BOARD, limit=3)
    assert r.problems == [] and r.ok
    assert (r.count, r.loose_nuts, sorted(r.pieces)) == (3, 1, ["board", "lid", "lid_seal"])
    assert r.tools == {"2.0 mm hex key", "5.5 mm socket"}
    ((title, ok, detail),) = V.rows([r])
    assert (title, ok) == ("A job", True) and detail.startswith("3 screws, 1 loose nuts") and "(limit 3)" in detail
    assert V.table([r])[0]["screws"] == 3


def test_service_bites_when_the_lid_is_screwed_down(shop):
    r = run(shop, replace(LID, undo=("lid/0",)))
    assert "held" in found(r) and "path" in found(r)  # one screw still in it, and in its way
    glued = V.Bench(*toy(), bonds=[Bond("glue", "lid_seal", "lid", UP)])
    assert found(glued.run(V.Task("t", "t", (LID,)))) == {"held"}


def test_service_bites_when_a_part_cannot_leave(shop):
    assert found(run(shop, LID, SEAL, replace(LID, what="x", undo=(), off=("board",)))) == {"held", "path"}
    assert found(run(shop, replace(LID, path=((-10.0, 0.0, 0.0),)))) == {"path"}  # the lid's rib is in the tub
    rib = replace(LID, path=((-10.0, 0.0, 0.0),), snaps=(("tub", 50.0),))
    assert found(run(shop, rib)) == set()  # allowed only where it is declared to give
    assert found(run(shop, replace(rib, snaps=(("tub", 2.0),)))) == {"path"}
    assert found(run(shop, replace(LID, path=()))) == {"declared"}


def test_service_bites_when_a_tool_cannot_reach(shop):
    r = run(shop, BOARD)  # with the lid still on
    assert {"nut", "path"} <= found(r)
    table = V.Bench({**toy()[0], "table": SH.box(-50, -50, -6, 50, 50, -4)}, toy()[1])
    assert "driver" in found(table.run(V.Task("t", "t", (LID, SEAL, BOARD))))
    # a pocket round the nut makes the socket unnecessary
    world, screws = toy()
    world["board"] = world["board"] + SH.cyl(0, 0, 6, 9, 9.0) - hexagon((0, 0, 6), UP, 0.0, 4.0, 5.7)
    kept = V.Bench(world, screws).run(V.Task("t", "t", (replace(BOARD, off=(), path=()),)))
    assert kept.loose_nuts == 0 and "nut" not in found(kept)


def test_service_bites_on_the_limit_the_room_and_a_wrong_name(shop):
    assert not run(shop, LID, limit=1).ok
    plug = SH.box(-5, -5, 3.5, 5, 5, 40)
    assert found(run(shop, replace(LID, clear=(("a plug", plug),)))) == {"room"}
    assert found(run(shop, LID, SEAL, replace(BOARD, clear=(("a plug", plug),)))) == set()
    assert found(run(shop, V.Step("typo", undo=("lif/",), off=("lib",), path=OUT))) == {"declared"}


def test_service_does_not_carry_a_proof_over_to_a_worse_state(shop):
    # the seal comes out freely once the lid is gone; the same step before that must be tried again, and fail,
    # even though the 1 mm seal could jump the 3 mm lid if the path were tried in long strides
    assert run(shop, LID, SEAL).ok
    assert "path" in found(run(shop, SEAL))


def test_service_paths_are_filled_in_between_their_ends():
    way = V._positions(((0.0, 0.0, 20.0), V.Move((0.0, 0.0, 20.0), 30.0)), [(5.0, 0.0, 0.0), (5.0, 60.0, 80.0)])
    assert way[-1][0] == pytest.approx(20.0 + radians(30.0) * 100.0) and way[-1][1].turn == 30.0
    gone = [0.0, *(mm for mm, _ in way)]
    assert max(b - a for a, b in zip(gone, gone[1:], strict=False)) <= V.PITCH + 1e-9


def test_service_skins_agree_with_the_exact_intersection():
    # a hook round a bar, moved and turned: the quick answer may never miss an overlap the exact one finds
    hook = SH.box(0, 0, 0, 20, 6, 3) + SH.box(17, 0, 0, 20, 6, 12) - SH.cyl(8, 3, -1, 4, 4.0)
    peg = SH.cyl(8, 3, -10, 10, 3.6) + SH.box(4, -1, -12, 12, 7, -10)
    a, b = V.Skin.of(hook), V.Skin.of(peg)
    seen = set()
    for x in (0.0, 0.1, 0.4, 3.0, 7.0, 30.0):
        for turn in (0.0, 3.0, 25.0):
            m = V.Move((x, 0.0, 0.0), turn, ((8.0, 3.0, 0.0), (0.0, 1.0, 1.0)))
            exact = H.overlap(V._moved(hook, m), peg) > V.TOUCH
            assert a.moved(m).meets(b) or not exact, (x, turn)
            seen.add(exact)
    assert seen == {True, False}
    assert not a.moved(V.Move((30.0, 0.0, 0.0))).meets(b)
    tub, ball = V.Skin.of(SH.box(-9, -9, -9, 9, 9, 9)), V.Skin.of(SH.box(-1, -1, -1, 1, 1, 1))
    assert tub.meets(ball) and ball.meets(tub)  # swallowed whole: no surface crosses
    room = V.Skin.of(SH.box(-9, -9, -9, 9, 9, 9) - SH.box(-8, -8, -8, 8, 8, 8))
    assert not room.meets(ball)  # in a hollow: clear
    assert not V.Skin.of(SH.box(1, -1, -1, 3, 1, 1)).meets(ball)  # face to face: touching is not cutting


# ---- the camera's view -----------------------------------------------------------------------------------------


def test_fov_sees_a_wall_and_bites_on_a_bar_in_front_of_the_lens():
    pivot, reach = (0.0, 0.0, 0.0), 10.0
    behind = SH.box(-50, -60, -50, 50, -50, 50)
    assert all(r["blocked"] == 0.0 and not r["by"] for r in V.check_fov({"tail": behind}, pivot, reach).values())
    wall = V.check_fov({"wall": SH.box(-900, 200, -900, 900, 210, 1200)}, pivot, reach, tilts=(0.0,))[0.0]
    assert wall["blocked"] == 100.0 and wall["centre"]
    half = V.check_fov({"half": SH.box(0.001, 200, -900, 900, 210, 1200)}, pivot, reach, tilts=(0.0,))[0.0]
    assert half["blocked"] == pytest.approx(50.0, abs=2.0)
    bar = {"bar": SH.box(-17, 23, 11, 17, 31, 15), "tail": behind}
    view = V.check_fov(bar, pivot, reach)
    assert view[30.0]["centre"] and view[30.0]["by"].keys() == {"bar"}
    gate = V.fov_rows(view, limit=0.0)
    assert not gate[1][1] and "the lens axis is blocked" in gate[1][2]
    assert all(ok for _t, ok, _d in V.fov_rows(view))  # without a limit it only reports
    assert all(ok for _t, ok, _d in V.fov_rows(V.check_fov({"tail": behind}, pivot, reach), limit=0.0))
    # turned out of the lens' way sideways, the same bar is out of the picture
    aside = bar["bar"].rotate(Axis.Z, 100.0)
    assert V.check_fov({"bar": aside}, pivot, reach, tilts=(30.0,))[30.0]["blocked"] == 0.0


def test_service_is_shared_code():
    for module in (V, H):
        assert "blizzard" not in inspect.getsource(module).lower(), module.__name__
