"""The bought parts in their places: none of them runs into another, for every pack, and the owner's
fingers, a USB plug and the straps have room."""

from itertools import combinations
from math import hypot

import pytest

from fastback import gear as G
from fastback import layout as L
from fastback import params as P
from fastback import shapes as SH
from fastback.hardware import overlap

EPS = 1e-3


def kit(pack="standard") -> dict:
    out = {n: p for n, (p, _c, _o) in G.build(pack).items()}
    out["camera"] = G.camera_sweep()
    return out


def clashes(solids: dict, others: dict | None = None) -> dict:
    pairs = (
        combinations(solids.items(), 2) if others is None else ((a, b) for a in solids.items() for b in others.items())
    )
    return {(a, b): round(v, 2) for (a, x), (b, y) in pairs if (v := overlap(x, y)) > EPS}


@pytest.fixture(scope="module")
def gear():
    return kit()


@pytest.fixture(scope="module")
def discs():
    return {q: G.keepout(xy) for q, xy in L.MOTORS.items()}


def test_every_piece_of_gear_is_one_valid_solid(gear):
    assert {"esc", "fc", "xt60", "xt60_plug", "power_lead_left", "rx_antenna_right"} <= set(gear)
    assert "gps" not in gear and not P.HAS_GPS
    assert sum(n.startswith("motor_wire_") for n in gear) == 4 * 6
    assert sum(n.startswith("motor_plug_") for n in gear) == 4
    bad = [n for n, p in gear.items() if not p.is_valid or (n != "camera" and len(p.solids()) != 1)]
    assert not bad


def test_no_gear_clashes_with_other_gear(gear):
    assert clashes(gear) == {}


@pytest.mark.parametrize("name", G.PACKS)
def test_no_gear_clashes_with_any_pack(gear, name):
    pack = {"battery": G.pack(name)}
    rest = {n: p for n, p in gear.items() if n != "battery"}
    assert clashes(pack, rest) == {}
    bb = pack["battery"].bounding_box()
    assert bb.min.Y == pytest.approx(L.PACK_REAR) and bb.min.Z == pytest.approx(L.Z_PACK)


def test_no_gear_reaches_into_a_prop_disc(gear, discs):
    assert clashes({n: p for n, p in gear.items() if n[:7] != "motor_f" and n[:7] != "motor_r"}, discs) == {}


def test_the_owner_has_room_for_fingers_plugs_and_straps(gear, discs):
    hands = G.hands()
    assert len(hands) == 2 + 2 * 2 + len(L.USB_SIDES)
    assert clashes(hands, gear) == {}
    assert clashes(hands, discs) == {}


def test_the_clash_test_bites(gear):
    lane = L.XT60_Y + 6.0
    lead = G.sweep([(0.0, lane, 40.0), (0.0, lane, 20.0), (0.0, -30.0, 20.0)], G.LEAD_D)  # into the socket's place
    assert clashes({"lead": lead}, gear)
    beside = (17.0, L.XT60_Y, L.Z_POD - 8.0)  # an antenna that leaves the roof beside the plug, not behind it
    antenna = G.along(beside, (0.42, -0.50, 0.7574), -9.0, 60.0, G.ANTENNA_D)
    assert ("antenna", "finger_right") in clashes({"antenna": antenna}, G.hands())


def test_the_boards_sit_on_the_stack_bolts_with_room_for_both_nuts(gear):
    h = L.STACK / 2
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * h, sy * h
            bolt = SH.cyl(x, y, 0.0, L.STACK_BOLT, 3.0)
            nuts = SH.cyl(x, y, L.Z_FLOOR, L.Z_FLOOR + 4.0, 6.35)  # on the clamp plate, across its corners
            socket = SH.cyl(x, y, L.FC_FEET[1], L.FC_FEET[1] + 40.0, 8.0)
            assert clashes({"bolt": bolt, "nut": nuts, "socket": socket}, {k: gear[k] for k in ("esc", "fc")}) == {}
            for board, z in (("esc", L.ESC_FEET[0]), ("fc", L.FC_FEET[0])):  # each stands on the one below
                foot = SH.cyl(x, y, z, z + 0.2, 7.5) - SH.cyl(x, y, z - 1, z + 1, 3.6)
                assert overlap(gear[board], foot) == pytest.approx(foot.volume, rel=1e-3)


def test_each_motor_wire_reaches_from_the_motor_to_the_plug_and_on_to_the_esc(gear):
    esc = G.box(-G.ESC[0] / 2, -G.ESC[1] / 2, L.ESC_Z, G.ESC[0] / 2, G.ESC[1] / 2, L.ESC_Z + G.ESC[2])
    for q, (x, y) in L.MOTORS.items():
        plug = gear[f"motor_plug_{q}"]
        for i in range(6):
            wire = gear[f"motor_wire_{q}_{i}"]
            assert wire.distance_to(plug) < 0.2, (q, i)
            assert wire.distance_to(gear[f"motor_{q}"] if i < 3 else esc) < 0.8, (q, i)
        assert hypot(x, y) == pytest.approx(L.U_MOTOR)


def test_a_prop_disc_is_the_prop_and_its_margin():
    for q, xy in L.MOTORS.items():
        room, blades = G.keepout(xy).bounding_box(), G.props()[f"prop_{q}"].bounding_box()
        assert room.size.X == pytest.approx(P.PROP_D + 2 * P.PROP_MARGIN, abs=0.01)
        assert blades.size.X == pytest.approx(P.PROP_D, abs=0.01)
        assert room.min.Z <= blades.min.Z and blades.max.Z <= room.max.Z


def test_the_layout_stacks_up():
    assert (L.Z_ARM, L.Z_CLAMP, L.Z_FLOOR, L.Z_DECK, L.Z_TOP) == (2.0, 10.0, 14.0, 39.0, 41.0)
    assert L.Z_PACK == pytest.approx(43.6)
    assert L.ESC_FEET[1] == L.FC_FEET[0] and L.FC_FEET[1] + 4.0 + 0.5 <= L.STACK_BOLT  # the second nut and a thread
