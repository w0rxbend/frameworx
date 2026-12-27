"""The printed parts: can each be printed, does it fit where it goes, does the skin hide the carbon."""

from dataclasses import replace
from functools import lru_cache

import pytest

from droplet import accessories as ACC
from droplet import checks
from droplet import covers as K
from droplet import geometry as GEO
from droplet import params as P
from droplet import shell as S
from droplet.checks import blocks, overlap, skin_inside


@pytest.mark.parametrize("name", [a.name for a in ACC.build_all()])
def test_a_printed_part_passes(name):
    acc = next(a for a in ACC.build_all() if a.name == name)
    bad = [(r[0], r[2]) for r in ACC.check(acc) if not r[1]]
    assert not bad, bad


def test_nothing_clashes():
    assert not ACC.clashes()


@lru_cache
def skin_rows():
    return checks.skin_checks()


def test_the_skin_hides_the_box_and_stands_on_its_boots():
    assert not [r for r in skin_rows() if not r[1]]


def test_a_missing_cover_shows_the_carbon():
    share, _text = checks.hidden([p for n, p in ACC.placed().items() if n != "cover:front_left"])
    assert share < 0.9


def test_one_cover_and_one_boot_fit_all_four_arms():
    prints = {a.name: a for a in ACC.build_all()}
    for name in ("cover", "boot"):
        assert prints[name].qty == 4 and set(prints[name].placed()) == {f"{name}:{q}" for q in P.QUADS}
        assert ACC.base.one_print(prints[name])[0]


def test_a_cover_that_follows_the_body_would_not_fit_all_four():
    """Why the body's shells carry the roots: a cover that ran in to the flank of one arm hits the body on the next."""
    longer = (K.limb() & GEO.prism(K.strip(26.0, 60.0, 40.0), -40.0, 40.0)) - K.limb_room() - S.TOP.solid(P.GAP)
    longer = max(longer.solids(), key=lambda s: s.volume)
    turned = longer.moved(ACC.base.arm_turn("front_left"))
    assert checks.overlap(turned, S.TOP.solid()) > 10.0


def test_the_top_shells_walls_have_room_under_the_limit():
    """The limit was 6 % and the shell read 5.8; now it is 3 %, and the shell stays under two thirds of it."""
    from droplet.printcheck import thinnest

    top = next(a for a in ACC.build_all() if a.name == "shell_top")
    assert top.thin_share == 0.03
    assert thinnest(top.part, ACC.base.THIN) < 0.02


def test_every_print_has_a_place_for_each_copy():
    short = replace(next(a for a in ACC.build_all() if a.name == "cover"), qty=5)
    assert ACC.base.one_print(short) == (False, "5 to print, 4 places to put them")
    for a in ACC.build_all():  # what the parts list says to print is what the assembled aircraft holds
        assert not a.in_assembly or a.qty == len(a.placed())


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


def test_the_wall_check_measures_a_known_share():
    from build123d import Box, Pos

    from droplet.printcheck import thinnest

    assert thinnest(Box(20, 20, 1.0), 0.9) < 0.002  # only a ray through a corner's rounding could read thin
    slab = Box(20, 20, 0.8)
    assert thinnest(slab, 0.9) == pytest.approx(800 / slab.area, abs=0.005)
    both = slab + Pos(0, 0, 20) * Box(20, 20, 10)  # the slab's two faces are thin, all the rest is not
    assert thinnest(both, 0.9) == pytest.approx(800 / both.area, abs=0.005)
