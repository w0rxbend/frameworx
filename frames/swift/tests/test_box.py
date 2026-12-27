"""The carbon box and its arms: every check that holds them, and a change to the design that makes each one bite."""

import json
from functools import lru_cache
from pathlib import Path

import pytest

from swift import arm as A
from swift import carbon as C
from swift import checks as K
from swift import geometry as GEO
from swift import params as P

STUDY = json.loads((Path(__file__).parents[1] / "studies" / "arm_fea.json").read_text(encoding="utf-8"))
CACHED = [f for m in (A, C, GEO) for f in vars(m).values() if hasattr(f, "cache_clear")]


@pytest.fixture
def redrawn(monkeypatch):
    """Lets a test change a number of the design; every cached shape is drawn afresh before and after."""

    def clear():
        for f in CACHED:
            f.cache_clear()

    def change(**numbers):
        for name, value in numbers.items():
            monkeypatch.setattr(P, name, value)
        clear()

    yield change
    monkeypatch.undo()
    clear()


def _row(rows, words: str):
    found = [r for r in rows if words in r[0]]
    assert len(found) == 1, words
    return found[0]


# ---- the box ---------------------------------------------------------------------------------------------------------
@lru_cache
def box_rows():
    return K.box_checks()


def test_every_check_of_the_box_passes():
    assert not [r for r in box_rows() if not r[1]]


def test_the_skeleton_stays_under_its_mass_limit_with_its_glue():
    row = _row(K.frame_checks(), "skeleton mass")
    assert row[1], row[2]
    assert K.MASS_LIMIT == 140.0
    assert "glue" in row[2] and sum(C.glue().values()) > 4.0


def test_a_web_without_its_half_rounds_cannot_be_cut_square():
    face = C.web_face(relief=0.0)
    assert C.left_standing(C.web_face()) < 0.01
    assert C.left_standing(face) > 2.0  # an R1 in the root of all 15 tabs


def test_a_web_with_round_roots_stands_off_its_skins():
    from build123d import extrude

    skin = GEO.parts()["lower_skin"]
    for relief, sits in ((P.RELIEF, True), (0.0, False)):
        web = extrude(C.as_cut(C.web_face(relief)), amount=P.T_WEB / 2, both=True).moved(C.web_place("front_right", 1))
        assert (K.overlap(web, skin) < 1e-3) is sits


def test_a_tab_without_its_slot_is_caught(redrawn, monkeypatch):
    whole = C.slots
    monkeypatch.setattr(
        C, "slots", lambda side, quad, skip=None: whole(side, quad, skip=2 if quad == "front_right" else None)
    )
    redrawn()
    row = _row(K.box_checks(), "every tab sits in its slot")
    assert not row[1] and "front_right" in row[2] and "rear_left" not in row[2]


def test_a_motors_holes_on_a_square_are_caught(redrawn):
    """The corners of a 19 mm square lie on a circle of 26.9 mm: no 2807 has its holes there."""
    redrawn(MOTOR_CIRCLE=19.0 * 2**0.5)
    assert max(r for r, _a in K.motor_circle(C.upper_skin().face)) == pytest.approx(13.4, abs=0.1)
    redrawn(MOTOR_CIRCLE=19.0)
    found = K.motor_circle(C.upper_skin().face)
    assert len(found) == 4 and all(r == pytest.approx(9.5, abs=0.01) for r, _a in found)


def test_a_pad_with_its_holes_on_the_arms_axes_is_caught(redrawn, monkeypatch):
    """Turned by 45 degrees, the motor's leads would leave across the arm, into the cover."""
    from swift import covers

    straight = C.motor_screws
    monkeypatch.setattr(C, "motor_screws", lambda quad=None, turn=0.0: straight(quad, turn=0.0))
    redrawn()
    found = K.motor_circle(C.upper_skin().face)
    assert all(min(a, 90.0 - a) == pytest.approx(0.0, abs=0.1) for _r, a in found)
    monkeypatch.undo()
    assert K.overlap(covers.lead_sleeve(turn=45.0), covers.cover()) > 10.0
    assert K.overlap(covers.lead_sleeve(), covers.cover()) < 1e-3


def test_skins_laid_square_on_the_sheet_are_caught(monkeypatch):
    from dataclasses import replace

    square = replace(C.upper_skin(), weave=0.0)
    monkeypatch.setitem(GEO.PLATES, "upper_skin", lambda: square)
    assert not _row(K.box_checks(), "fibres")[1]


def test_the_cut_files_lay_the_arms_and_the_webs_as_the_name_says():
    """The skins are turned so the arms lie along the drawing's X and Y, the web so that it lies at 45 degrees."""
    skin = C.lower_skin()
    b, flat = skin.face.bounding_box(), skin.cut_face.bounding_box()
    assert b.size.X == pytest.approx(2 * (max(P.MOTORS.values())[0] + P.PAD_D / 2), abs=0.1)
    assert flat.size.X == pytest.approx(2 * (P.U_MOTOR + P.PAD_D / 2), abs=0.1)
    web = C.web().cut_face.bounding_box()
    assert web.size.X == pytest.approx(web.size.Y, abs=1.0)
    assert skin.cut_face.area == pytest.approx(skin.face.area, rel=1e-6)


def test_webs_that_stop_short_in_the_hub_are_caught(redrawn, monkeypatch):
    line = C.web_line

    def short():
        u0, u1, v0, v1 = line()
        return u0 + 1.5, u1, v0 + 1.5 * (v1 - v0) / (u1 - u0), v1

    monkeypatch.setattr(C, "web_line", short)
    redrawn()
    assert not _row(K.box_checks(), "close the box round the hub")[1]


def test_a_screw_between_the_webs_is_caught(redrawn):
    assert not any(K.between_webs(xy) for xy in C.small_holes())
    redrawn(VTX_TRAY_HOLES=[(15.0, -25.0), (-15.0, -25.0), *P.VTX_TRAY_HOLES[2:]])  # where the old tray had them
    assert not _row(K.box_checks(), "nothing opens into the closed box")[1]


# ---- the 3D study --------------------------------------------------------------------------------------------
def test_the_study_used_this_box():
    """Same skins, webs, bolts and loads as today: whoever changes one of them has to run the study again."""
    assert STUDY["inputs"] == json.loads(json.dumps(A.study_inputs()))


def test_the_studys_inputs_notice_a_changed_skin(redrawn):
    redrawn(WINDOWS={**P.WINDOWS, "w": 9.8})
    changed = json.loads(json.dumps(A.study_inputs()))
    assert changed["upper_skin"] != STUDY["inputs"]["upper_skin"] and changed["web"] == STUDY["inputs"]["web"]


def test_params_say_what_the_study_found():
    cases = STUDY["cases"]
    assert {k: cases[k]["lowest_hz"] for k in ("usual", "heavy", "soft", "empty")} == {
        k: P.ARM_3D[k] for k in ("usual", "heavy", "soft", "empty")
    }
    assert P.ARM_3D["together"] == cases["heavy"]["together_hz"]
    assert P.ARM_3D["old"] == cases["old plate"]["lowest_hz"]


def test_the_study_loaded_the_body_as_it_weighs_now():
    for name, load in (("usual", A.USUAL), ("heavy", A.HEAVY)):
        assert STUDY["cases"][name]["body_g_gmm2"] == pytest.approx(A.body(load.pack), rel=0.03)


def test_the_study_hung_the_leg_where_it_is():
    """The boot reaches down to the ground, so its middle lies far under the pad: it swings with the motor."""
    from swift.covers import boot

    leg = boot()
    assert leg.center().Z == pytest.approx(P.Z_PLATE - A.BOOT_LOW, abs=0.3)
    inertia = leg.matrix_of_inertia[0][0] / leg.volume  # about a level axis through its middle
    assert inertia == pytest.approx(A.BOOT_TURN, rel=0.05)


def test_the_beam_on_its_springs_repeats_the_study():
    """The springs are fitted to the usual load; the heaviest one, never shown to them, comes out within 1 %."""
    for name, load in (("usual", A.USUAL), ("heavy", A.HEAVY)):
        found = STUDY["cases"][name]["modes"]
        opposed = next(m["hz"] for m in found if m["kind"] == "bend" and m["left_and_right"] == "opposed")
        swing = min(m["hz"] for m in found if m["kind"] != "bend" and m["left_and_right"] == "alike")
        assert list(A.modes(load).values()) == pytest.approx([opposed, swing], rel=0.01)
    assert A.Beam().bending(1e15, A.lumps()) > 1.2 * min(A.modes(A.USUAL).values())  # what a rigid root would promise


# ---- the gate ------------------------------------------------------------------------------------------------
FRAME_G = 287.0  # near enough for the hover band; swift check takes the real one


def test_the_arms_meet_their_gate_with_the_heaviest_load():
    """The gate is 250 Hz and 27 % above the hover, whichever is more; a miss fails the check."""
    lowest = min(A.lowest_modes().values())
    assert A.gate(FRAME_G) >= 250.0 and A.gate(FRAME_G) >= 1.27 * A.hover_band(FRAME_G)[1]
    assert A.mode_ok(lowest, FRAME_G)[0]
    assert not A.mode_ok(249.0, FRAME_G)[0]
    assert A.gate(1500.0) > 250.0  # a heavier aircraft hovers faster: its gate rises


def test_twenty_grams_more_on_a_pad_miss_the_gate():
    heavier = A.modes(A.HEAVY, extra=20.0)
    assert not A.mode_ok(min(heavier.values()), FRAME_G)[0]


def test_an_arm_that_misses_fails_the_check(monkeypatch):
    monkeypatch.setitem(P.ARM_3D, "heavy", 240.0)
    rows = A.checks(FRAME_G)
    assert not _row(rows, "lowest mode")[1]


def test_every_check_of_the_arms_passes():
    assert not [r for r in A.checks(FRAME_G) if not r[1]]


def test_a_soft_laminate_is_reported_and_not_hidden(monkeypatch):
    first = A.notes(FRAME_G)[0]
    assert first.startswith("OPEN" if P.ARM_3D["soft"] < A.gate(FRAME_G) else "NOTE") and "50 GPa" in first
    monkeypatch.setitem(P.ARM_3D, "soft", 200.0)
    assert A.notes(FRAME_G)[0].startswith("OPEN")


# ---- strength ------------------------------------------------------------------------------------------------
OLD_UP, OLD_SIDE = 571.0, 1602.0  # N, what the 5 mm plate held


def test_the_box_is_stronger_than_the_plate_it_replaced_by_its_worst_bare_tab():
    assert A.weakest("up")[0] > 1.7 * OLD_UP
    assert A.weakest("side")[0] > OLD_SIDE


def test_the_skins_hold_more_than_the_tabs():
    s = A.strength()
    tabs = min(s["up: lower tabs, bare"], s["up: upper tabs, bare"])
    assert min(s["up: upper skin"], s["up: lower skin"], s["up: webs in shear"]) > tabs


def test_the_worst_tab_carries_more_than_an_equal_share():
    loads = [q for _u, q, _n in A.tab_loads()["lower"]]
    assert max(loads) == loads[-1] > 1.2 * sum(loads) / len(loads)
    soft = A.tab_loads(tie=A.TIE / 10)
    assert min(n for *_x, n in soft["lower"]) == pytest.approx(min(n for *_x, n in A.tab_loads()["lower"]), rel=0.05)


def test_a_cut_across_the_arm_measures_a_known_skin():
    [cut] = A.across(C.lower_skin().face, [87.0 + 1e-3])  # through a window, and clear of every slot
    assert sum(b - a for a, b in cut) == pytest.approx(P.arm_width(87.0) - 10.0, abs=0.6)
    assert len(cut) == 2


def test_webs_that_end_before_the_motors_screws_are_caught(redrawn):
    """The box has to reach the motor whole: with its webs cut short, the pad hangs on two loose skins."""
    assert K.past_the_screws() >= 1.0
    redrawn(WEB_PAST=-14.0)
    assert K.past_the_screws() < 0.0
