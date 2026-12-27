"""The screws the printed kit takes over, checked with the engine's rules on the assembled reconstruction.

The one that matters: nothing printed may lie in the clamp of a bolt that holds an arm.
"""

from functools import lru_cache

from stinger import fastening as T
from stinger import hardware as H
from stinger.joints import Joint

from tigerbeetle import accessories as A
from tigerbeetle import equipment as E
from tigerbeetle import frame as F
from tigerbeetle.measure import overlap

T.CARBON = tuple(F.parts())
Row = tuple[str, bool, str]
OFF = ("prop_", "battery")  # off while anyone holds a driver


@lru_cache(maxsize=1)
def joints() -> tuple[Joint, ...]:
    return tuple(j for a in A.assembly() for j in a.joints)


def world(js, kit=None) -> dict:
    kit = A.assembly() if kit is None else kit
    gear = {n: p for n, (p, _c, _o) in E.build().items() if not n.startswith(OFF)}
    return {**F.parts(), **T.placed(kit), **T.bush_solids(js), **gear}


def checks() -> list[Row]:
    js = joints()
    wd = world(js)
    return [*T.joint_rows(js, wd, T.polymers(A.assembly())), T.collision_row(js, wd)]


def _xy(p) -> tuple[float, float]:
    return round(p[0], 3), round(p[1], 3)


def kit_checks(kit) -> list[Row]:
    """The same for a kit with protection parts in it. Where a nose panel hangs on a bolt of the action-camera
    mount, that bolt is the panel's: longer, with a smaller washer, and checked in full. The stock kit's other
    screws are proven by `checks()`; here they, and the way in to them, only have to be clear of the added parts."""
    added = [a for a in kit if not a.in_assembly]
    own = [j for a in added for j in a.joints]
    taken = {_xy(p) for j in own for p in j.at}
    rest = []
    for j in joints():
        left = [p for p in j.at if j.name != "gopro_mount" or _xy(p) not in taken]
        if left:
            rest.append(j.under(*left))
    rows = T.joint_rows(own, world(own, kit), T.polymers(kit))
    parts = T.placed(added)
    hits = []
    for j, s in T.fit(rest, {}):  # where a screw lies does not depend on what is round it
        solids = [H.head(s, 0.2), H.shank(s)] + ([H.nut(s)] if s.thread == "nut" else [])
        tool = [] if j.bench else [H.driver(s)]
        for n, p in parts.items():
            v = sum(overlap(p, x) for x in (*solids, *tool))
            if v > 1e-3:
                hits.append((s.name, n, round(v, 2)))
    name = f"the kit's other {sum(j.qty for j in rest)} screws stay clear and in reach"
    rows.append((name, not hits, str(hits or "clear")))
    return [*rows, T.collision_row([*own, *rest], {})]


def set_checks(name: str) -> list[Row]:
    return kit_checks(A.fitted(name))
