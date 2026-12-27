"""The jobs carried out on the solids: every path is clear, and a change that blocks each of them is caught."""

import json
from pathlib import Path

import pytest

from droplet import covers as K
from droplet import fastening as FS
from droplet import gear as G
from droplet import geometry as GEO
from droplet import params as P
from droplet import service as V
from droplet import shell as S

FIRST = P.QUADS[0]


def test_every_job_can_be_done():
    assert not [r for r in V.service_checks() if not r[1]]


def test_a_square_lip_neither_leads_in_nor_lets_go():
    lip = GEO.prism(K.strip(80.0, 90.0, K.half(85.0), K.half(85.0) - 1.8), K.Z_LIP - 1.0, K.Z_LIP)
    [slopes, _force] = V.snap_rows(K.cover() + lip)
    assert not slopes[1]
    assert not V.snap_rows(K.cover(hooked=False))[0][1]


def test_the_hooks_do_hold_the_carbon_on_a_covers_way_up():
    hits = V.met(K.cover(), ((0.0, 0.0, 2.0),), {"lower_skin": FS.world()["lower_skin"]})
    assert "lower_skin" in hits


def test_the_snap_is_what_the_study_found_for_these_prints():
    study = json.loads((Path(__file__).parents[1] / "studies" / "snap_fea.json").read_text(encoding="utf-8"))
    assert study["snap"] == P.SNAP
    mine = study["belongs_to"]
    assert mine["hooks"] == json.loads(json.dumps(P.HOOKS)) and mine["side"] == P.SIDE
    assert mine["cover_mm3"] == pytest.approx(K.cover().volume, rel=0.003)
    assert mine["hull_mm3"] == pytest.approx(K.hull().volume, rel=0.003)


def test_a_boot_needs_its_cover_off():
    """Why the boots go on first: with the cup round it, the rim has less room than it must open by."""
    boot = K.boot().bounding_box()
    room = P.CUP["r_in"] - (boot.max.X - boot.min.X) / 2
    assert 0.0 < room < 1.0


def test_the_top_shell_does_not_come_straight_up():
    """The lens reaches out over the window's sill: that is why its path has a step forward."""
    hits = V.met(FS.world()["shell_top"], ((0.0, 0.0, 24.0),), {"camera": G.camera(30.0)})
    assert "camera" in hits


def test_a_cover_that_stands_proud_at_the_seam_is_caught():
    raised = {f"cover:{q}": FS.world()[f"cover:{q}"].translate((0, 0, 0.3)) for q in P.QUADS}
    [(_name, ok, detail)] = V.seam_rows(covers=raised)
    assert not ok and "+0.3" in detail


def test_a_recess_that_breaks_out_is_caught():
    x, y = P.HULL_SCREWS[0]
    cut = GEO.box(x + 2.0, y - 5.0, P.Z_RIM - 1.0, x + 12.0, y + 5.0, P.Z_RIM + 5.0)
    assert not V.recess_rows(K.hull() - cut)[0][1]


def test_a_vent_in_an_arms_root_is_caught(monkeypatch):
    monkeypatch.setattr(S, "VENTS", (-5.1, -1.7, 1.7, 5.1))
    monkeypatch.setattr(S, "VENT_Z", 11.0)
    assert not V.vent_rows()[0][1]
