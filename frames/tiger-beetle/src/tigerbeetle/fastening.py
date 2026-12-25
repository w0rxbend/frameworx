"""The screws the printed kit takes over, checked with the engine's rules on the assembled reconstruction.

The one that matters: nothing printed may lie in the clamp of a bolt that holds an arm.
"""

from functools import lru_cache

from stinger import fastening as T
from stinger.joints import Joint

from tigerbeetle import accessories as A
from tigerbeetle import equipment as E
from tigerbeetle import frame as F

T.CARBON = tuple(F.parts())
Row = tuple[str, bool, str]
OFF = ("prop_", "battery")  # off while anyone holds a driver


@lru_cache(maxsize=1)
def joints() -> tuple[Joint, ...]:
    return tuple(j for a in A.assembly() for j in a.joints)


def world(js) -> dict:
    gear = {n: p for n, (p, _c, _o) in E.build().items() if not n.startswith(OFF)}
    return {**F.parts(), **T.placed(A.assembly()), **T.bush_solids(js), **gear}


def checks() -> list[Row]:
    js = joints()
    wd = world(js)
    return [*T.joint_rows(js, wd, T.polymers(A.assembly())), T.collision_row(js, wd)]
